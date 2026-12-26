-- Schedule actions: the changes to the schedule that touch more than one row.
--
-- The app talks to the database one request at a time, and each request is
-- all-or-nothing by itself. An action that needs several steps (post a week,
-- save a person with their pay) would be several requests, and a failure in
-- the middle would leave it half done. A Postgres function runs all its steps
-- as one unit: either every step happens or none does.
--
-- The two functions the app calls run with the rights of the person calling
-- them (security invoker), so the Row Level Security rules of the schedule
-- migration decide what they may touch. An owner or manager succeeds. A staff
-- member, or a person from another store, is refused and nothing changes.
--
-- Order of this file: the counter for deleted posted shifts, posting a week,
-- saving an employee, and last who may call what.


-- ---------------------------------------------------------------------------
-- Counting posted shifts that were deleted
-- ---------------------------------------------------------------------------

-- "Posted · N unposted changes" counts the week's draft shifts plus the posted
-- shifts deleted since the week was last posted. A deleted shift leaves no row
-- behind, so this trigger adds 1 to the week's counter as the shift goes.
--
-- It is a trigger, not app code, so the count stays right whoever deletes the
-- shift and however they do it. A shift that was never posted has no
-- published_at and is not counted (see the "when" on the trigger below).
--
-- security definer: it runs with its creator's rights, so the count cannot be
-- skipped by a rule on schedule_weeks. That is safe because it takes no input
-- and only runs after a delete the person was already allowed to make.
create function public.count_removed_posted_shift()
returns trigger
language plpgsql security definer set search_path = ''
as $$
declare
  local_day date;
  first_weekday smallint;
begin
  -- The calendar day the shift started on, on the store's own clock.
  select (old.starts_at at time zone s.timezone)::date, s.week_starts_on
    into local_day, first_weekday
  from public.stores s
  where s.id = old.store_id;

  -- No store: the whole store is being deleted, and its weeks go with it.
  if not found then
    return null;
  end if;

  -- Step back to the first day of that week. "dow" is 0 for Sunday, like
  -- week_starts_on. Adding 7 keeps the count from going negative. The same
  -- rule is `startOfWeek` in src/lib/time/calendar-day.ts.
  update public.schedule_weeks w
  set removed_since_published = w.removed_since_published + 1
  where w.store_id = old.store_id
    and w.week_start_date
      = local_day - ((extract(dow from local_day)::integer - first_weekday + 7) % 7);

  return null;
end;
$$;

create trigger count_removed_posted_shift
  after delete on public.shifts
  for each row
  when (old.published_at is not null)
  execute function public.count_removed_posted_shift();


-- ---------------------------------------------------------------------------
-- Posting a week to the team
-- ---------------------------------------------------------------------------

-- Marks every draft shift of the week as posted, records the week in
-- schedule_weeks (when and by whom) and sets its deleted-shift counter back to
-- 0. `week_start` must be the first day of a week for that store.
--
-- It returns the week's row, so the app can show when it was posted.
create function public.post_schedule_week(target_store uuid, week_start date)
returns public.schedule_weeks
language plpgsql security invoker set search_path = ''
as $$
declare
  store_zone text;
  first_weekday smallint;
  posted_at timestamptz := now();
  posted_week public.schedule_weeks;
begin
  -- A person from another store cannot see this row, so for them it is
  -- "not found", the same as a store that does not exist.
  select s.timezone, s.week_starts_on
    into store_zone, first_weekday
  from public.stores s
  where s.id = target_store;

  if not found then
    raise exception 'This store does not exist or is not yours'
      using errcode = '42501';
  end if;

  if extract(dow from week_start)::integer <> first_weekday then
    raise exception 'That day is not the first day of a week for this store'
      using errcode = '22023';
  end if;

  -- The week's row first. Staff are refused here, before any shift changes.
  insert into public.schedule_weeks
    (store_id, week_start_date, published_at, published_by, removed_since_published)
  values
    (target_store, week_start, posted_at, (select auth.uid()), 0)
  on conflict (store_id, week_start_date) do update
    set published_at = excluded.published_at,
        published_by = excluded.published_by,
        removed_since_published = 0
  returning * into posted_week;

  -- The week runs from midnight to midnight on the store's own clock. Writing
  -- the day as a clock time "at time zone" gives the instant of that midnight,
  -- so the week is the right length even when the clocks change during it.
  update public.shifts
  set status = 'published', published_at = posted_at
  where store_id = target_store
    and status = 'draft'
    and starts_at >= (week_start::timestamp at time zone store_zone)
    and starts_at < ((week_start + 7)::timestamp at time zone store_zone);

  return posted_week;
end;
$$;


-- ---------------------------------------------------------------------------
-- Saving an employee with their pay and availability
-- ---------------------------------------------------------------------------

-- Adds a person (target_employee left out) or changes one, together with their
-- hourly pay and the weekly windows they can work. Pay is in its own table so
-- staff cannot read it, which makes this three writes. Here they are one.
--
-- `new_availability` replaces every window the person had. It is a list such
-- as [{"weekday": 1, "from": "10:00", "to": "18:00"}], on the store's own
-- clock, where weekday 0 is Sunday and "24:00" is the end of the day. An empty
-- list means the person cannot work at all.
--
-- It never switches a person off or on. A new person starts active, and
-- deactivating is its own plain update. If saving wrote that too, an edit form
-- left open while somebody else deactivated the person would switch them back
-- on without anyone meaning to.
--
-- It returns the employee's id.
create function public.save_employee(
  target_store uuid,
  new_full_name text,
  new_role_title text,
  new_max_weekly_hours numeric,
  new_color public.employee_color,
  new_hourly_rate_cents integer,
  new_availability jsonb,
  -- Last, because Postgres wants arguments that may be left out at the end.
  target_employee uuid default null
)
returns uuid
language plpgsql security invoker set search_path = ''
as $$
declare
  saved_employee uuid;
begin
  if target_employee is null then
    insert into public.employees
      (store_id, full_name, role_title, max_weekly_hours, color)
    values
      (target_store, new_full_name, new_role_title, new_max_weekly_hours, new_color)
    returning id into saved_employee;
  else
    update public.employees e
    set full_name = new_full_name,
        role_title = new_role_title,
        max_weekly_hours = new_max_weekly_hours,
        color = new_color
    where e.id = target_employee and e.store_id = target_store
    returning e.id into saved_employee;

    -- The access rules hide the row from anyone who may not change it, so
    -- "nothing was changed" and "not allowed" look the same here. Stop either
    -- way, or the pay below would be written for nobody.
    if saved_employee is null then
      raise exception 'This employee does not exist or is not yours to change'
        using errcode = '42501';
    end if;
  end if;

  insert into public.employee_pay (store_id, employee_id, hourly_rate_cents)
  values (target_store, saved_employee, new_hourly_rate_cents)
  on conflict (employee_id) do update
    set hourly_rate_cents = excluded.hourly_rate_cents;

  delete from public.employee_availability a
  where a.employee_id = saved_employee and a.store_id = target_store;

  insert into public.employee_availability
    (store_id, employee_id, weekday, available_from, available_to)
  select target_store, saved_employee, w.weekday, w."from", w."to"
  from jsonb_to_recordset(coalesce(new_availability, '[]'::jsonb))
    as w(weekday smallint, "from" time, "to" time);

  return saved_employee;
end;
$$;


-- ---------------------------------------------------------------------------
-- Who may call what
-- ---------------------------------------------------------------------------

-- Supabase lets everyone call a new function by default. Take that away, then
-- hand back only what is meant.

-- Only the trigger uses this one. Nobody should be able to call it directly.
revoke execute on function public.count_removed_posted_shift()
  from public, anon, authenticated;

-- Signed-in people may call these two. The access rules inside decide whether
-- anything happens. Visitors who are not signed in may not call them at all.
revoke execute on function public.post_schedule_week(uuid, date) from public, anon;
revoke execute on function public.save_employee(
  uuid, text, text, numeric, public.employee_color, integer, jsonb, uuid
) from public, anon;

grant execute on function public.post_schedule_week(uuid, date)
  to authenticated, service_role;
grant execute on function public.save_employee(
  uuid, text, text, numeric, public.employee_color, integer, jsonb, uuid
) to authenticated, service_role;
