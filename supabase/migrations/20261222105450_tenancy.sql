-- Tenancy: who the businesses, stores and people are, and who may see what.
--
-- Every later table hangs off `stores`. A signed-in user can only reach a
-- store through a row in `memberships`, and the database itself enforces that
-- with Row Level Security (RLS), so a mistake in the app cannot leak one
-- store's data to another.
--
-- Order of this file: the role list, the tables, the triggers, the two access
-- helpers, the RLS policies, and last the table privileges.


-- ---------------------------------------------------------------------------
-- Roles
-- ---------------------------------------------------------------------------

-- What a person can be in a store. The same list is in
-- src/lib/domain/roles.ts, and a unit test there fails if the two differ.
create type public.store_role as enum ('owner', 'manager', 'staff');


-- ---------------------------------------------------------------------------
-- Tables
-- ---------------------------------------------------------------------------

-- A business. It owns one or more stores.
create table public.organizations (
  id uuid primary key default gen_random_uuid(),
  name text not null check (trim(name) <> ''),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- One physical store, with the settings Jambo needs to plan for it.
-- An organization that still has stores cannot be deleted.
create table public.stores (
  id uuid primary key default gen_random_uuid(),
  organization_id uuid not null references public.organizations (id),
  name text not null check (trim(name) <> ''),
  -- The short name shown in the app, for example "Store 1".
  label text not null,
  -- An IANA name such as "America/Chicago". App code checks that it is real.
  timezone text not null check (trim(timezone) <> ''),
  currency text not null default 'USD' check (currency ~ '^[A-Z]{3}$'),
  -- 0 is Sunday, 6 is Saturday.
  week_starts_on smallint not null default 1 check (week_starts_on between 0 and 6),
  latitude double precision check (latitude between -90 and 90),
  longitude double precision check (longitude between -180 and 180),
  -- Percentages are stored as 14 for 14%, not 0.14.
  labor_target_pct numeric(5, 2) not null check (labor_target_pct between 0 and 100),
  gross_margin_target_pct numeric(5, 2) not null check (gross_margin_target_pct between 0 and 100),
  min_staff_on_floor integer not null default 1 check (min_staff_on_floor >= 0),
  -- How many sales one person can handle in an hour.
  transactions_per_staff_hour numeric(6, 2) not null check (transactions_per_staff_hour > 0),
  overtime_weekly_hours numeric(5, 2) not null default 40 check (overtime_weekly_hours > 0),
  -- The shortest allowed gap between two shifts of the same person.
  min_rest_hours numeric(4, 2) not null default 10 check (min_rest_hours >= 0),
  -- Empty means calibration has not started.
  calibration_started_on date,
  -- True for made-up stores, so the app can label their data as demo data.
  is_demo boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index stores_organization_id_idx on public.stores (organization_id);

-- The public details of a person who can sign in. Supabase keeps the login
-- itself in auth.users; this row has the same id and is added by a trigger.
create table public.profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  full_name text,
  avatar_url text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

-- Who belongs to which store, and as what. Every access rule reads this table.
create table public.memberships (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references auth.users (id) on delete cascade,
  store_id uuid not null references public.stores (id) on delete cascade,
  role public.store_role not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- One role per person per store. This also creates the index that makes
  -- looking up a user's stores fast.
  unique (user_id, store_id)
);

create index memberships_store_id_idx on public.memberships (store_id);

-- Opening hours, one row per weekday, in the store's own time zone.
create table public.store_hours (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  -- 0 is Sunday, 6 is Saturday.
  weekday smallint not null check (weekday between 0 and 6),
  opens_at time,
  closes_at time,
  is_closed boolean not null default false,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- The index behind this rule starts with store_id, so it is also the
  -- store_id index. A separate one would be a duplicate.
  unique (store_id, weekday),
  -- A day is either closed, or it has an opening time and a later closing time.
  constraint store_hours_open_or_closed check (
    is_closed
    or (opens_at is not null and closes_at is not null and closes_at > opens_at)
  )
);


-- ---------------------------------------------------------------------------
-- Triggers
-- ---------------------------------------------------------------------------

-- Keeps updated_at correct on every edit, so app code never has to set it.
create function public.set_updated_at()
returns trigger
language plpgsql set search_path = ''
as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

create trigger set_updated_at before update on public.organizations
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.stores
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.profiles
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.memberships
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.store_hours
  for each row execute function public.set_updated_at();

-- Gives every new login a profile. It runs with its creator's rights
-- (security definer) because the auth service cannot write to public tables.
create function public.handle_new_user()
returns trigger
language plpgsql security definer set search_path = ''
as $$
begin
  insert into public.profiles (id, full_name)
  values (new.id, nullif(trim(new.raw_user_meta_data ->> 'full_name'), ''))
  on conflict (id) do nothing;
  return new;
end;
$$;

create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

-- Only triggers use these two. Nobody should be able to call them directly.
revoke execute on function public.set_updated_at() from public, anon, authenticated;
revoke execute on function public.handle_new_user() from public, anon, authenticated;


-- ---------------------------------------------------------------------------
-- Access helpers
-- ---------------------------------------------------------------------------

-- "Does the person making this request belong to this store?"
-- security definer lets it read memberships without going through that table's
-- own policies. It is safe because it only ever answers about the caller.
create function public.is_store_member(target_store uuid)
returns boolean
language sql stable security definer set search_path = ''
as $$
  select exists (
    select 1 from public.memberships m
    where m.store_id = target_store and m.user_id = (select auth.uid())
  );
$$;

-- "Does the person making this request have one of these roles in this store?"
create function public.has_store_role(target_store uuid, allowed_roles public.store_role[])
returns boolean
language sql stable security definer set search_path = ''
as $$
  select exists (
    select 1 from public.memberships m
    where m.store_id = target_store
      and m.user_id = (select auth.uid())
      and m.role = any(allowed_roles)
  );
$$;

-- Signed-in users need these because the policies below call them. Visitors
-- who are not signed in do not.
revoke execute on function public.is_store_member(uuid) from public, anon;
revoke execute on function public.has_store_role(uuid, public.store_role[]) from public, anon;
grant execute on function public.is_store_member(uuid) to authenticated, service_role;
grant execute on function public.has_store_role(uuid, public.store_role[]) to authenticated, service_role;


-- ---------------------------------------------------------------------------
-- Row Level Security
-- ---------------------------------------------------------------------------

-- With RLS on, a row is hidden and locked unless a policy allows it. So where
-- a table has no write policy below, no signed-in user can write to it.
alter table public.organizations enable row level security;
alter table public.stores enable row level security;
alter table public.profiles enable row level security;
alter table public.memberships enable row level security;
alter table public.store_hours enable row level security;

-- Organizations: you can see a business if you belong to one of its stores.
create policy "Members can view their organization"
  on public.organizations for select to authenticated
  using (
    exists (
      select 1 from public.stores s
      where s.organization_id = organizations.id and public.is_store_member(s.id)
    )
  );

-- Stores: members can look. There is deliberately no update policy yet,
-- because it would let an owner switch is_demo off. A settings page will bring
-- one that is limited to the columns an owner may change.
create policy "Members can view their stores"
  on public.stores for select to authenticated
  using (public.is_store_member(id));

-- Profiles: you can see your own.
create policy "Users can view their own profile"
  on public.profiles for select to authenticated
  using (id = (select auth.uid()));

-- Memberships: you can see your own. There is no write policy, so nobody can
-- add themselves to a store or make themselves an owner.
create policy "Users can view their own memberships"
  on public.memberships for select to authenticated
  using (user_id = (select auth.uid()));

-- Store hours: every member can look, only owners and managers can change them.
create policy "Members can view store hours"
  on public.store_hours for select to authenticated
  using (public.is_store_member(store_id));

create policy "Owners and managers can add store hours"
  on public.store_hours for insert to authenticated
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can change store hours"
  on public.store_hours for update to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]))
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can delete store hours"
  on public.store_hours for delete to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));


-- ---------------------------------------------------------------------------
-- Table privileges
-- ---------------------------------------------------------------------------

-- A second lock on top of RLS. Supabase gives anon (not signed in) and
-- authenticated (signed in) every privilege on new tables by default. Take all
-- of that away, then hand back only what the policies above are meant to allow.
revoke all on table public.organizations from anon, authenticated;
revoke all on table public.stores from anon, authenticated;
revoke all on table public.profiles from anon, authenticated;
revoke all on table public.memberships from anon, authenticated;
revoke all on table public.store_hours from anon, authenticated;

grant select on table public.organizations to authenticated;
grant select on table public.stores to authenticated;
grant select on table public.profiles to authenticated;
grant select on table public.memberships to authenticated;
grant select, insert, update, delete on table public.store_hours to authenticated;

-- service_role is the secret key used by offline scripts such as the seed. It
-- has full access by default today. Saying so here keeps the scripts working
-- if a project is set up without that default.
grant all on table public.organizations to service_role;
grant all on table public.stores to service_role;
grant all on table public.profiles to service_role;
grant all on table public.memberships to service_role;
grant all on table public.store_hours to service_role;
