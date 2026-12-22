-- Schedule: who can work, when they can work, the shifts, and the hourly
-- forecast the shifts are planned against.
--
-- Access follows the same idea as the tenancy migration. Every member of a
-- store can look at its schedule, only owners and managers can change it, and
-- two tables are stricter: pay (staff cannot see it) and the forecast (nobody
-- can change it through the app).
--
-- Order of this file: the extension, the fixed lists, the tables, the
-- triggers, the RLS policies, and last the table privileges.


-- ---------------------------------------------------------------------------
-- Extension
-- ---------------------------------------------------------------------------

-- Lets one rule compare "same employee" and "times overlap" together. The
-- shifts table needs it to refuse double bookings.
create extension if not exists btree_gist with schema extensions;


-- ---------------------------------------------------------------------------
-- Fixed lists
-- ---------------------------------------------------------------------------

-- Has the team seen this shift yet? The same list is in
-- src/lib/domain/schedule-enums.ts, and a unit test fails if the two differ.
create type public.shift_status as enum ('draft', 'published');

-- How a shift came to exist: typed in by a person, suggested by Jambo and
-- approved, or copied from another week. The same list is in
-- src/lib/domain/schedule-enums.ts, and a unit test fails if the two differ.
create type public.shift_source as enum ('manual', 'jambo', 'copied');

-- What produced a forecast: the demo data, simple rules, or a trained model.
-- The same list is in src/lib/domain/schedule-enums.ts, and a unit test fails
-- if the two differ.
create type public.forecast_source as enum ('seed', 'rules', 'model');

-- The color a person has on the schedule. These are names of design tokens,
-- never hex codes, so the look can change without touching the data. The same
-- list is in src/lib/domain/schedule-enums.ts, and a unit test fails if the
-- two differ.
create type public.employee_color as enum ('brand', 'mustard', 'lilac', 'success');


-- ---------------------------------------------------------------------------
-- Tables
-- ---------------------------------------------------------------------------

-- A person who can be scheduled. They do not need a login to Jambo.
-- There is deliberately no pay column here: staff can read this table and must
-- not see what others earn. Pay is in employee_pay.
-- Employees are switched off with is_active, never deleted, because past
-- shifts refer to them.
create table public.employees (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  full_name text not null check (trim(full_name) <> ''),
  -- The job, for example "Floor lead".
  role_title text not null check (trim(role_title) <> ''),
  max_weekly_hours numeric(5, 2) not null check (max_weekly_hours > 0 and max_weekly_hours <= 168),
  color public.employee_color not null default 'lilac',
  is_active boolean not null default true,
  -- Optional: the login that belongs to this person. If the login is deleted,
  -- the employee stays and this becomes empty.
  user_id uuid references auth.users (id) on delete set null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- id is already unique, so this looks unnecessary. It is here so that other
  -- tables can point at "this employee in this store" using both columns.
  -- The database ignores RLS when it checks that a linked row exists. With a
  -- link on employee_id alone, a row in store A could point at an employee of
  -- store B. With both columns, the database refuses it.
  unique (id, store_id)
);

create index employees_store_id_idx on public.employees (store_id);

-- A login can be linked to only one employee per store. Employees without a
-- login are left out of this rule, so there can be many of them.
create unique index employees_store_id_user_id_key
  on public.employees (store_id, user_id)
  where user_id is not null;

-- Hourly pay, one row per employee. It has its own table because RLS can hide
-- rows but not columns, and only owners and managers may see pay.
create table public.employee_pay (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  employee_id uuid not null unique,
  hourly_rate_cents integer not null check (hourly_rate_cents >= 0),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- Both columns, so the employee must belong to the same store.
  foreign key (employee_id, store_id)
    references public.employees (id, store_id) on delete cascade
);

create index employee_pay_store_id_idx on public.employee_pay (store_id);

-- When a person can work, per weekday, in the store's own time zone. A day can
-- have several rows (say, a morning and an evening). A day with no row means
-- the person cannot work that day.
create table public.employee_availability (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  employee_id uuid not null,
  -- 0 is Sunday, 6 is Saturday.
  weekday smallint not null check (weekday between 0 and 6),
  -- "All day" is 00:00 to 24:00. Postgres accepts 24:00 as a time, and it
  -- means midnight at the end of the day.
  available_from time not null,
  available_to time not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint employee_availability_ends_after_start check (available_to > available_from),
  -- Both columns, so the employee must belong to the same store.
  foreign key (employee_id, store_id)
    references public.employees (id, store_id) on delete cascade
);

create index employee_availability_store_id_idx on public.employee_availability (store_id);
create index employee_availability_employee_id_weekday_idx
  on public.employee_availability (employee_id, weekday);

-- Whole days off, in the store's own time zone. The first and last day are
-- both included, so one day off has the same date twice.
create table public.time_off (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  employee_id uuid not null,
  starts_on date not null,
  ends_on date not null,
  reason text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint time_off_ends_on_or_after_start check (ends_on >= starts_on),
  -- Both columns, so the employee must belong to the same store.
  foreign key (employee_id, store_id)
    references public.employees (id, store_id) on delete cascade
);

create index time_off_store_id_idx on public.time_off (store_id);
create index time_off_employee_id_starts_on_idx on public.time_off (employee_id, starts_on);

-- One stretch of work for one person, or an open shift nobody has yet.
create table public.shifts (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  -- Empty means an open shift.
  employee_id uuid,
  starts_at timestamptz not null,
  ends_at timestamptz not null,
  break_minutes integer not null default 0 check (break_minutes >= 0),
  note text,
  status public.shift_status not null default 'draft',
  source public.shift_source not null default 'manual',
  -- When this shift was last posted to the team. Empty means never. This lets
  -- the app tell a shift that is new since posting from one that was posted
  -- and then edited: both are drafts, but only the second has a time here.
  published_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint shifts_ends_after_start check (ends_at > starts_at),
  constraint shifts_max_16_hours check (ends_at - starts_at <= interval '16 hours'),
  constraint shifts_break_shorter_than_shift check (
    break_minutes * interval '1 minute' < ends_at - starts_at
  ),
  constraint shifts_published_has_published_at check (
    status <> 'published' or published_at is not null
  ),
  -- Both columns, so the employee must belong to the same store. The check is
  -- skipped when employee_id is empty, which is what allows open shifts.
  -- There is no "on delete" rule: an employee who has shifts cannot be
  -- deleted. Deleting a whole store still works, because its shifts go too.
  foreign key (employee_id, store_id) references public.employees (id, store_id),
  -- One person cannot work two shifts at once. The start counts as part of a
  -- shift and the end does not, so 9:00 to 14:00 followed by 14:00 to 18:00 is
  -- fine. Open shifts are left out, because several can be needed at once.
  constraint shifts_no_overlap exclude using gist (
    employee_id with =,
    tstzrange(starts_at, ends_at) with &&
  ) where (employee_id is not null)
);

-- Finds a store's shifts for a week. It starts with store_id, so it is also
-- the store_id index.
create index shifts_store_id_starts_at_idx on public.shifts (store_id, starts_at);

-- One row per store and week, added the first time that week is posted to the
-- team. No row means the week has never been posted.
create table public.schedule_weeks (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  -- The first day of the week, in the store's own time zone.
  week_start_date date not null,
  -- When the week was last posted.
  published_at timestamptz not null default now(),
  -- Who posted it. Becomes empty if that login is deleted.
  published_by uuid references auth.users (id) on delete set null,
  -- How many posted shifts were deleted since the week was last posted. A
  -- deleted shift leaves no row to count, so the number is kept here. The app
  -- shows "N unposted changes" as the week's draft shifts plus this number,
  -- and sets it back to 0 when the week is posted.
  removed_since_published integer not null default 0 check (removed_since_published >= 0),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- The index behind this rule starts with store_id, so it is also the
  -- store_id index.
  unique (store_id, week_start_date)
);

-- How busy each hour is expected to be. The app only reads this table.
create table public.demand_forecast_hourly (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  -- The moment the hour starts. Do not add a rule that this must be a whole
  -- hour in UTC: Newfoundland is half an hour off, so an hour that starts at
  -- 9:00 there starts at half past in UTC.
  hour_start timestamptz not null,
  -- "NaN" (not a number) is a value Postgres allows in this kind of column,
  -- and it counts as larger than every number, so ">= 0" alone would let it
  -- in. A forecasting job with a bug could produce it.
  expected_transactions numeric(8, 2) not null
    check (expected_transactions >= 0 and expected_transactions <> 'NaN'),
  expected_sales_cents integer not null check (expected_sales_cents >= 0),
  -- What a normal hour like this one looks like, to compare against.
  baseline_transactions numeric(8, 2) not null
    check (baseline_transactions >= 0 and baseline_transactions <> 'NaN'),
  source public.forecast_source not null,
  -- Which version of the model made this number. Empty if no model did.
  model_version text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- The index behind this rule starts with store_id, so it is also the
  -- store_id index.
  unique (store_id, hour_start)
);


-- ---------------------------------------------------------------------------
-- Triggers
-- ---------------------------------------------------------------------------

-- Keeps updated_at correct on every edit. The function is in the tenancy
-- migration.
create trigger set_updated_at before update on public.employees
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.employee_pay
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.employee_availability
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.time_off
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.shifts
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.schedule_weeks
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.demand_forecast_hourly
  for each row execute function public.set_updated_at();


-- ---------------------------------------------------------------------------
-- Row Level Security
-- ---------------------------------------------------------------------------

-- With RLS on, a row is hidden and locked unless a policy allows it. So where
-- a table has no policy for an action below, no signed-in user can do it.
alter table public.employees enable row level security;
alter table public.employee_pay enable row level security;
alter table public.employee_availability enable row level security;
alter table public.time_off enable row level security;
alter table public.shifts enable row level security;
alter table public.schedule_weeks enable row level security;
alter table public.demand_forecast_hourly enable row level security;

-- Employees: every member can look, only owners and managers can change them.
-- There is no delete policy, because employees are switched off instead.
create policy "Members can view employees"
  on public.employees for select to authenticated
  using (public.is_store_member(store_id));

create policy "Owners and managers can add employees"
  on public.employees for insert to authenticated
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can change employees"
  on public.employees for update to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]))
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

-- Pay: only owners and managers, even for looking. Staff get no rows at all.
create policy "Owners and managers can view pay"
  on public.employee_pay for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can add pay"
  on public.employee_pay for insert to authenticated
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can change pay"
  on public.employee_pay for update to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]))
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

-- Availability: every member can look, only owners and managers can change it.
create policy "Members can view availability"
  on public.employee_availability for select to authenticated
  using (public.is_store_member(store_id));

create policy "Owners and managers can add availability"
  on public.employee_availability for insert to authenticated
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can change availability"
  on public.employee_availability for update to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]))
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can delete availability"
  on public.employee_availability for delete to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

-- Time off: every member can look, only owners and managers can change it.
create policy "Members can view time off"
  on public.time_off for select to authenticated
  using (public.is_store_member(store_id));

create policy "Owners and managers can add time off"
  on public.time_off for insert to authenticated
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can change time off"
  on public.time_off for update to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]))
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can delete time off"
  on public.time_off for delete to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

-- Shifts: every member can look, only owners and managers can change them.
create policy "Members can view shifts"
  on public.shifts for select to authenticated
  using (public.is_store_member(store_id));

create policy "Owners and managers can add shifts"
  on public.shifts for insert to authenticated
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can change shifts"
  on public.shifts for update to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]))
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can delete shifts"
  on public.shifts for delete to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

-- Posted weeks: every member can look, only owners and managers can post. A
-- posted week cannot be taken back, so there is no delete policy.
create policy "Members can view schedule weeks"
  on public.schedule_weeks for select to authenticated
  using (public.is_store_member(store_id));

create policy "Owners and managers can add schedule weeks"
  on public.schedule_weeks for insert to authenticated
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can change schedule weeks"
  on public.schedule_weeks for update to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]))
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

-- Forecast: every member can look, and nobody can write, not even an owner.
-- Only the seed, and later the forecasting job, write it with the secret key.
create policy "Members can view the hourly forecast"
  on public.demand_forecast_hourly for select to authenticated
  using (public.is_store_member(store_id));


-- ---------------------------------------------------------------------------
-- Table privileges
-- ---------------------------------------------------------------------------

-- The second lock, as in the tenancy migration: take away everything Supabase
-- gives new tables by default, then hand back only what the policies allow.
revoke all on table public.employees from anon, authenticated;
revoke all on table public.employee_pay from anon, authenticated;
revoke all on table public.employee_availability from anon, authenticated;
revoke all on table public.time_off from anon, authenticated;
revoke all on table public.shifts from anon, authenticated;
revoke all on table public.schedule_weeks from anon, authenticated;
revoke all on table public.demand_forecast_hourly from anon, authenticated;

grant select, insert, update on table public.employees to authenticated;
grant select, insert, update on table public.employee_pay to authenticated;
grant select, insert, update, delete on table public.employee_availability to authenticated;
grant select, insert, update, delete on table public.time_off to authenticated;
grant select, insert, update, delete on table public.shifts to authenticated;
grant select, insert, update on table public.schedule_weeks to authenticated;
grant select on table public.demand_forecast_hourly to authenticated;

-- The secret key, used only by offline scripts, keeps full access.
grant all on table public.employees to service_role;
grant all on table public.employee_pay to service_role;
grant all on table public.employee_availability to service_role;
grant all on table public.time_off to service_role;
grant all on table public.shifts to service_role;
grant all on table public.schedule_weeks to service_role;
grant all on table public.demand_forecast_hourly to service_role;
