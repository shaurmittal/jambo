-- Today and recommendations: the numbers the Today page shows, what Jambo
-- suggests, and the record of what the owner decided.
--
-- Access is stricter here than on the schedule. Almost everything in this file
-- is for owners and managers only: a staffing suggestion says what a shift
-- costs ("4 hours, $72"), which gives a person's pay away, and the daily
-- numbers, the cash and the reorder costs are the owner's business. Staff get
-- no rows from those tables. Only the weather is for every member.
--
-- The decision log (recommendation_decisions) is append-only. Rows are added
-- and never changed or removed, because they are future training data. See
-- "Keeping the decision log" below.
--
-- Order of this file: the fixed lists, the tables, the link from a shift to
-- its suggestion, the triggers, the RLS policies, and last the table
-- privileges.


-- ---------------------------------------------------------------------------
-- Fixed lists
-- ---------------------------------------------------------------------------

-- Each list below is also in src/lib/domain/recommendation-enums.ts, and a
-- unit test fails if the two differ.

-- What Jambo proposes to do. More kinds come in later phases.
create type public.recommendation_kind as enum ('reorder', 'markdown', 'add_shift');

-- The tag on the card: INVENTORY, PRICING or STAFFING.
create type public.recommendation_category as enum ('inventory', 'pricing', 'staffing');

-- How sure Jambo is. "early" while it is still learning the store.
create type public.recommendation_confidence as enum ('early', 'medium', 'high');

-- Where a suggestion stands. "edited" means approved with changes. "expired"
-- means it is no longer needed, for example the gap was filled another way.
create type public.recommendation_status as enum (
  'pending', 'approved', 'edited', 'skipped', 'expired'
);

-- What made the suggestion: the demo data, simple rules, or a trained model.
create type public.recommendation_generator as enum ('seed', 'rules', 'model');

-- One entry in the decision log. "undone" takes back the decision before it.
create type public.decision_kind as enum ('approved', 'edited', 'skipped', 'undone');

-- Why a suggestion was skipped, as the owner picked it.
create type public.skip_reason as enum (
  'not_now', 'disagree_with_numbers', 'already_handled', 'other'
);

-- What became of an approval. "needs_connection" means Jambo could not carry
-- it out because no POS is connected, and nothing was sent anywhere.
create type public.action_status as enum (
  'pending', 'done', 'failed', 'needs_connection', 'undone'
);

-- The weather in a word, which picks the icon and the wording.
create type public.weather_condition as enum (
  'sunny', 'mostly_sunny', 'partly_cloudy', 'cloudy', 'fog', 'rain', 'snow', 'thunderstorm'
);


-- ---------------------------------------------------------------------------
-- Tables: the numbers on Today
-- ---------------------------------------------------------------------------

-- One row per store and day: what was sold, what it cost, and what customers
-- asked for and could not buy. In Phase 1 the seed fills it. Later it is worked
-- out from the POS. The app only reads this table.
create table public.daily_store_metrics (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  -- A calendar day in the store's own time zone.
  business_date date not null,
  sales_cents integer not null check (sales_cents >= 0),
  -- Cost of the goods sold that day.
  cogs_cents integer not null check (cogs_cents >= 0),
  transactions integer not null check (transactions >= 0),
  units integer not null check (units >= 0),
  -- Sales lost because the item or size was not there.
  missed_demand_cents integer not null check (missed_demand_cents >= 0),
  missed_demand_requests integer not null check (missed_demand_requests >= 0),
  -- Empty means not known. It is one reason staff cannot read this table: a
  -- day's labor cost next to the day's hours gives pay away.
  labor_cost_cents integer check (labor_cost_cents >= 0),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- The index behind this rule starts with store_id, so it is also the
  -- store_id index.
  unique (store_id, business_date)
);

-- How much cash the store will have after the bills due in the coming days.
-- The Today page shows the newest row. Seeded in Phase 1.
create table public.cash_outlook (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  -- The day this outlook was worked out, in the store's own time zone.
  as_of_date date not null,
  -- How many days ahead it looks.
  horizon_days integer not null check (horizon_days > 0),
  -- Can be below zero: that is the warning the owner needs.
  cash_after_bills_cents bigint not null,
  -- The expected balance day by day, for the small chart:
  -- [{"date": "2026-12-27", "balanceCents": 2310000}, ...]
  daily_points jsonb not null default '[]'::jsonb
    check (jsonb_typeof(daily_points) = 'array'),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- The index behind this rule starts with store_id, so it is also the
  -- store_id index.
  unique (store_id, as_of_date)
);

-- A saved copy of the weather, one row per store and day, so the page never
-- waits on a weather service. Temperatures are in Fahrenheit.
create table public.weather_daily (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  -- A calendar day in the store's own time zone.
  forecast_date date not null,
  condition public.weather_condition not null,
  -- Empty for a day that is not today. "NaN" is refused, as in the forecast.
  temp_now_f numeric(5, 1) check (temp_now_f <> 'NaN'),
  temp_high_f numeric(5, 1) not null check (temp_high_f <> 'NaN'),
  temp_low_f numeric(5, 1) not null check (temp_low_f <> 'NaN'),
  -- When this copy was taken.
  fetched_at timestamptz not null default now(),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint weather_daily_high_not_below_low check (temp_high_f >= temp_low_f),
  -- The index behind this rule starts with store_id, so it is also the
  -- store_id index.
  unique (store_id, forecast_date)
);

-- Something that happened in the store, for "On the floor now". Seeded in
-- Phase 1. Rows are only ever added: there is no way to change or remove one
-- through the app.
create table public.activity_events (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  occurred_at timestamptz not null,
  -- Shown in bold at the start of the line: "Priya", or "4 customers".
  actor_name text not null check (trim(actor_name) <> ''),
  -- What they did: "logged a request for a size 9 Air Max."
  verb text not null check (trim(verb) <> ''),
  -- An optional second sentence: "The customer took the Samba instead."
  summary text,
  -- What sort of event this is, for example "demand_request". The list will be
  -- fixed when the features that write these events exist.
  kind text not null check (trim(kind) <> ''),
  created_at timestamptz not null default now()
);

create index activity_events_store_id_occurred_at_idx
  on public.activity_events (store_id, occurred_at desc);

-- Something ahead that the owner should know about, for "Coming up". Seeded in
-- Phase 1.
create table public.agenda_items (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  -- Shown in bold at the start of the line: "5 weeks".
  title text not null check (trim(title) <> ''),
  -- The rest of the line: "until spring stock arrives and needs the shelf."
  detail text,
  -- The day it is about, in the store's own time zone.
  due_on date not null,
  -- What sort of item this is, for example "stock_arrival".
  kind text not null check (trim(kind) <> ''),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index agenda_items_store_id_due_on_idx on public.agenda_items (store_id, due_on);


-- ---------------------------------------------------------------------------
-- Tables: recommendations
-- ---------------------------------------------------------------------------

-- One thing Jambo suggests. It is data, not code: the app draws the card from
-- these columns, and nothing happens until the owner approves.
--
-- The five jsonb columns have their shapes checked in the app, by the schemas
-- in src/lib/domain/recommendation-payloads.ts, one set per kind.
create table public.recommendations (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  kind public.recommendation_kind not null,
  category public.recommendation_category not null,
  -- "Reorder Nike Air Max 90".
  title text not null check (trim(title) <> ''),
  -- One sentence that says what approving would do.
  summary text not null check (trim(summary) <> ''),
  -- What the card shows that cannot be worked out from the payload, such as
  -- the status chip and, for a shift, its cost.
  metrics jsonb not null check (jsonb_typeof(metrics) = 'object'),
  -- Sentences, most important first. The second rule is a product principle
  -- enforced here: a suggestion without a reason against cannot be saved.
  reasons_for jsonb not null check (
    case when jsonb_typeof(reasons_for) = 'array'
      then jsonb_array_length(reasons_for) >= 1 else false end
  ),
  reasons_against jsonb not null check (
    case when jsonb_typeof(reasons_against) = 'array'
      then jsonb_array_length(reasons_against) >= 1 else false end
  ),
  -- The facts behind it, drawn in the card's inset panel.
  evidence jsonb not null check (jsonb_typeof(evidence) = 'object'),
  -- The exact action to carry out if the owner approves.
  payload jsonb not null check (jsonb_typeof(payload) = 'object'),
  -- The money the action itself moves (what the order costs, what the markdown
  -- gives up, what the shift costs). Cards are shown largest first.
  impact_cents integer not null check (impact_cents >= 0),
  confidence public.recommendation_confidence not null,
  status public.recommendation_status not null default 'pending',
  -- The day this suggestion was made for, in the store's own time zone.
  for_date date not null,
  -- After this moment the suggestion is no longer shown or approvable. Empty
  -- means it does not run out. For a shift it is the shift's start.
  expires_at timestamptz,
  -- Says what the suggestion is about, so making the same one twice is
  -- noticed. For a shift: kind, day, start and end.
  dedupe_key text not null check (trim(dedupe_key) <> ''),
  generated_by public.recommendation_generator not null,
  -- Which version of the rules or the model made it. Empty for the seed.
  generator_version text,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- So other tables can point at "this recommendation in this store" using
  -- both columns (see the same note on employees in the schedule migration).
  unique (id, store_id)
);

-- Finds a store's pending suggestions. It starts with store_id, so it is also
-- the store_id index.
create index recommendations_store_id_status_idx
  on public.recommendations (store_id, status);

-- The same suggestion cannot exist twice in a store. Expired ones are left out
-- of the rule: if a gap was filled and later opens again, Jambo may suggest it
-- again as a new row. A suggestion the owner approved or skipped stays in the
-- rule, so Jambo does not ask the same question twice.
create unique index recommendations_store_id_dedupe_key_key
  on public.recommendations (store_id, dedupe_key)
  where status <> 'expired';

-- The decision log: every Approve, Approve with changes, Skip and Undo.
-- APPEND-ONLY. Undo does not change the earlier row, it adds a new one.
create table public.recommendation_decisions (
  id uuid primary key default gen_random_uuid(),
  -- No "on delete cascade" here, on purpose: a store that has decisions cannot
  -- be deleted without clearing its log first, which only a demo store allows.
  store_id uuid not null references public.stores (id),
  recommendation_id uuid not null,
  -- Who decided. A login that has decided something cannot be deleted.
  user_id uuid not null references auth.users (id),
  decision public.decision_kind not null,
  -- What Jambo proposed, copied at the moment of the decision.
  original_payload jsonb not null check (jsonb_typeof(original_payload) = 'object'),
  -- What was approved: the same as the original, or the owner's changed
  -- version. Empty for a skip and an undo.
  final_payload jsonb check (jsonb_typeof(final_payload) = 'object'),
  skip_reason public.skip_reason,
  -- The owner's own words, when they picked "Other".
  skip_note text check (char_length(skip_note) <= 200),
  decided_at timestamptz not null default now(),
  created_at timestamptz not null default now(),
  constraint recommendation_decisions_final_payload_when_approved check (
    (decision in ('approved', 'edited')) = (final_payload is not null)
  ),
  constraint recommendation_decisions_reason_only_for_skips check (
    decision = 'skipped' or (skip_reason is null and skip_note is null)
  ),
  -- Both columns, so the recommendation must belong to the same store.
  foreign key (recommendation_id, store_id)
    references public.recommendations (id, store_id),
  -- So an action can point at "this decision about this recommendation".
  unique (id, recommendation_id)
);

create index recommendation_decisions_store_id_decided_at_idx
  on public.recommendation_decisions (store_id, decided_at);
create index recommendation_decisions_recommendation_id_idx
  on public.recommendation_decisions (recommendation_id);

-- What Jambo did, or could not yet do, after an approval. One row per
-- approval.
create table public.actions (
  id uuid primary key default gen_random_uuid(),
  store_id uuid not null references public.stores (id) on delete cascade,
  recommendation_id uuid not null,
  -- The approval this action followed.
  decision_id uuid not null unique,
  kind public.recommendation_kind not null,
  status public.action_status not null,
  -- What came of it, for example {"shiftId": "..."}.
  result jsonb not null default '{}'::jsonb check (jsonb_typeof(result) = 'object'),
  -- When it was really carried out. Empty when it was not.
  executed_at timestamptz,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  -- Jambo must never say it did something it cannot do. Adding a shift is the
  -- only kind it can carry out today, so no other kind can be marked done.
  -- A later migration widens this as each kind becomes real.
  constraint actions_done_only_when_possible check (
    status <> 'done' or kind = 'add_shift'
  ),
  constraint actions_executed_at_when_done check (
    status <> 'done' or executed_at is not null
  ),
  -- Both columns, so the recommendation must belong to the same store.
  foreign key (recommendation_id, store_id)
    references public.recommendations (id, store_id) on delete cascade,
  -- Both columns, so the decision must be about the same recommendation.
  foreign key (decision_id, recommendation_id)
    references public.recommendation_decisions (id, recommendation_id)
);

create index actions_store_id_idx on public.actions (store_id);
create index actions_recommendation_id_idx on public.actions (recommendation_id);


-- ---------------------------------------------------------------------------
-- The link from a shift to the suggestion it came from
-- ---------------------------------------------------------------------------

-- Empty for a shift a person made. Staff can read shifts, so they can see this
-- id, but it leads nowhere for them: they cannot read recommendations.
alter table public.shifts add column recommendation_id uuid;

alter table public.shifts
  -- Both columns, so the recommendation must belong to the same store.
  add constraint shifts_recommendation_fkey
    foreign key (recommendation_id, store_id)
    references public.recommendations (id, store_id),
  add constraint shifts_recommendation_is_from_jambo check (
    recommendation_id is null or source = 'jambo'
  );

-- One suggestion puts at most one shift on the schedule. This is also what
-- stops a second Approve, sent by mistake, from adding the shift twice.
create unique index shifts_recommendation_id_key
  on public.shifts (recommendation_id)
  where recommendation_id is not null;


-- ---------------------------------------------------------------------------
-- Triggers
-- ---------------------------------------------------------------------------

-- Keeps updated_at correct on every edit. The function is in the tenancy
-- migration. The two append-only tables have no updated_at.
create trigger set_updated_at before update on public.daily_store_metrics
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.cash_outlook
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.weather_daily
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.agenda_items
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.recommendations
  for each row execute function public.set_updated_at();
create trigger set_updated_at before update on public.actions
  for each row execute function public.set_updated_at();


-- ---------------------------------------------------------------------------
-- Keeping the decision log
-- ---------------------------------------------------------------------------

-- The access rules further down already stop every app user from changing or
-- removing a decision. This trigger is the lock behind that lock: it also
-- stops the secret key, which skips access rules. So an offline job with a
-- bug cannot damage the log either.
--
-- One exception: the rows of a store marked is_demo may be deleted. The demo
-- seed clears a demo store's log when it rebuilds the demo, and clicks on
-- made-up data are not training data. Nothing may be changed, in any store.
--
-- security definer: it reads `stores` whoever is asking. It takes no input and
-- nobody may call it directly.
create function public.protect_decision_log()
returns trigger
language plpgsql security definer set search_path = ''
as $$
begin
  if tg_op = 'DELETE' then
    if exists (
      select 1 from public.stores s where s.id = old.store_id and s.is_demo
    ) then
      return old;
    end if;
    raise exception 'The decision log is append-only: a decision is never removed'
      using errcode = '42501';
  end if;

  -- UPDATE, or TRUNCATE (emptying the whole table at once).
  raise exception 'The decision log is append-only: a decision is never changed'
    using errcode = '42501';
end;
$$;

create trigger protect_decision_log
  before update or delete on public.recommendation_decisions
  for each row execute function public.protect_decision_log();

create trigger protect_decision_log_from_truncate
  before truncate on public.recommendation_decisions
  for each statement execute function public.protect_decision_log();

revoke execute on function public.protect_decision_log() from public, anon, authenticated;


-- ---------------------------------------------------------------------------
-- Row Level Security
-- ---------------------------------------------------------------------------

-- With RLS on, a row is hidden and locked unless a policy allows it. So where
-- a table has no policy for an action below, no signed-in user can do it.
alter table public.daily_store_metrics enable row level security;
alter table public.cash_outlook enable row level security;
alter table public.weather_daily enable row level security;
alter table public.activity_events enable row level security;
alter table public.agenda_items enable row level security;
alter table public.recommendations enable row level security;
alter table public.recommendation_decisions enable row level security;
alter table public.actions enable row level security;

-- The daily numbers, the cash, the activity and the agenda: owners and
-- managers can look, and nobody can write. Only the seed, and later the
-- offline jobs, write them with the secret key.
create policy "Owners and managers can view daily metrics"
  on public.daily_store_metrics for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can view the cash outlook"
  on public.cash_outlook for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can view activity"
  on public.activity_events for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can view the agenda"
  on public.agenda_items for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

-- Weather: every member can look, and nobody can write.
create policy "Members can view the weather"
  on public.weather_daily for select to authenticated
  using (public.is_store_member(store_id));

-- Recommendations: owners and managers only, even for looking.
create policy "Owners and managers can view recommendations"
  on public.recommendations for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

-- The only suggestion a person can add is the one "Check coverage" makes: a
-- pending staffing suggestion from the rules. Everything else comes from the
-- seed or, later, the night manager.
create policy "Owners and managers can add staffing suggestions"
  on public.recommendations for insert to authenticated
  with check (
    public.has_store_role(store_id, array['owner', 'manager']::public.store_role[])
    and kind = 'add_shift'
    and category = 'staffing'
    and generated_by = 'rules'
    and status = 'pending'
  );

-- Changing a recommendation means changing its status. The privileges at the
-- end of this file allow no other column.
create policy "Owners and managers can change a recommendation's status"
  on public.recommendations for update to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]))
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

-- The decision log: owners and managers can look and add, under their own
-- name only. There is no update and no delete policy, for anyone.
create policy "Owners and managers can view decisions"
  on public.recommendation_decisions for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can add their own decisions"
  on public.recommendation_decisions for insert to authenticated
  with check (
    public.has_store_role(store_id, array['owner', 'manager']::public.store_role[])
    and user_id = (select auth.uid())
  );

-- Actions: owners and managers can look, add, and change the status (Undo
-- marks an action as undone).
create policy "Owners and managers can view actions"
  on public.actions for select to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can add actions"
  on public.actions for insert to authenticated
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));

create policy "Owners and managers can change an action's status"
  on public.actions for update to authenticated
  using (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]))
  with check (public.has_store_role(store_id, array['owner', 'manager']::public.store_role[]));


-- ---------------------------------------------------------------------------
-- Table privileges
-- ---------------------------------------------------------------------------

-- The second lock, as in the earlier migrations: take away everything Supabase
-- gives new tables by default, then hand back only what the policies allow.
revoke all on table public.daily_store_metrics from anon, authenticated;
revoke all on table public.cash_outlook from anon, authenticated;
revoke all on table public.weather_daily from anon, authenticated;
revoke all on table public.activity_events from anon, authenticated;
revoke all on table public.agenda_items from anon, authenticated;
revoke all on table public.recommendations from anon, authenticated;
revoke all on table public.recommendation_decisions from anon, authenticated;
revoke all on table public.actions from anon, authenticated;

grant select on table public.daily_store_metrics to authenticated;
grant select on table public.cash_outlook to authenticated;
grant select on table public.weather_daily to authenticated;
grant select on table public.activity_events to authenticated;
grant select on table public.agenda_items to authenticated;

-- Of a recommendation, only the status can be changed: not its wording, its
-- numbers or what it proposes.
grant select, insert on table public.recommendations to authenticated;
grant update (status) on table public.recommendations to authenticated;

-- Look and add. No update, no delete.
grant select, insert on table public.recommendation_decisions to authenticated;

grant select, insert on table public.actions to authenticated;
grant update (status) on table public.actions to authenticated;

-- The secret key, used only by offline scripts, keeps full access. The
-- decision log is still protected from it by the trigger above.
grant all on table public.daily_store_metrics to service_role;
grant all on table public.cash_outlook to service_role;
grant all on table public.weather_daily to service_role;
grant all on table public.activity_events to service_role;
grant all on table public.agenda_items to service_role;
grant all on table public.recommendations to service_role;
grant all on table public.recommendation_decisions to service_role;
grant all on table public.actions to service_role;
