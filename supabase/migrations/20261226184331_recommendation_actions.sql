-- Recommendation actions: Approve, Skip, Undo and "Check coverage".
--
-- Each of these changes several tables that must agree with each other. An
-- approval writes a line in the decision log, changes the recommendation's
-- status, records what Jambo did about it and, for a staffing suggestion, puts
-- the shift on the schedule. If the app made those writes one request at a
-- time, a failure in the middle would leave, say, a recommendation marked
-- approved with no shift. A Postgres function runs all its steps as one unit:
-- either every step happens or none does.
--
-- All four run with the rights of the person calling them (security invoker),
-- so the Row Level Security rules of the previous migration decide what they
-- may touch. An owner or manager succeeds. A staff member, or a person from
-- another store, is refused and nothing changes.
--
-- The app decides what should happen (it builds the shift and runs the shift
-- checks first). These functions only write it down, safely.
--
-- When a function refuses, it uses one of these codes, and the app turns the
-- code into a plain sentence:
--   42501  not found, or not yours to change
--   JM001  the recommendation is no longer waiting for a decision
--   JM002  its time has passed
--   JM003  there is nothing to undo
--   JM004  the shift it added was changed, posted or deleted since
--   22023  an argument makes no sense
--
-- Order of this file: approve, skip, undo, saving staffing suggestions, and
-- last who may call what.


-- ---------------------------------------------------------------------------
-- Approve
-- ---------------------------------------------------------------------------

-- Approves a pending recommendation, as proposed or with the owner's changes.
--
-- `outcome` is what the app's applier answered for this kind: 'done' when
-- Jambo can really carry it out (only adding a shift, today), or
-- 'needs_connection' when it cannot yet. With 'done' the shift is written
-- here, from the approved payload, so the shift on the schedule is always
-- exactly what the decision log says was approved.
--
-- `edited_payload` is left out for a plain Approve. For "Approve with changes"
-- it is the changed payload. If it turns out equal to the original, the
-- decision is recorded as a plain approval.
--
-- It locks the recommendation first, so two presses at the same moment cannot
-- both approve it. It returns the action row.
create function public.approve_recommendation(
  target_recommendation uuid,
  outcome public.action_status,
  -- Last, because Postgres wants arguments that may be left out at the end.
  edited_payload jsonb default null
)
returns public.actions
language plpgsql security invoker set search_path = ''
as $$
declare
  rec public.recommendations;
  final_payload jsonb;
  was_edited boolean;
  new_decision uuid;
  new_shift uuid;
  new_action public.actions;
begin
  -- "for update" holds the row until this function ends. A person who may not
  -- change it cannot see it, so for them it is "not found".
  select * into rec
  from public.recommendations r
  where r.id = target_recommendation
  for update;

  if not found then
    raise exception 'This recommendation does not exist or is not yours to decide'
      using errcode = '42501';
  end if;

  if rec.status <> 'pending' then
    raise exception 'This recommendation is no longer waiting for a decision'
      using errcode = 'JM001';
  end if;

  if rec.expires_at is not null and rec.expires_at <= now() then
    raise exception 'The time for this recommendation has passed'
      using errcode = 'JM002';
  end if;

  if outcome not in ('done', 'needs_connection') then
    raise exception 'An approval ends as done or as needs_connection'
      using errcode = '22023';
  end if;

  if outcome = 'done' and rec.kind <> 'add_shift' then
    raise exception 'Jambo cannot carry out this kind of recommendation yet'
      using errcode = '22023';
  end if;

  final_payload := coalesce(edited_payload, rec.payload);
  was_edited := final_payload <> rec.payload;

  insert into public.recommendation_decisions
    (store_id, recommendation_id, user_id, decision, original_payload, final_payload)
  values (
    rec.store_id,
    rec.id,
    (select auth.uid()),
    case when was_edited then 'edited' else 'approved' end::public.decision_kind,
    rec.payload,
    final_payload
  )
  returning id into new_decision;

  update public.recommendations r
  set status = case when was_edited then 'edited' else 'approved' end::public.recommendation_status
  where r.id = rec.id;

  if outcome = 'done' then
    -- A draft shift, marked as coming from Jambo. An empty employeeId makes an
    -- open shift. If the person already has a shift then, the database's
    -- no-overlap rule refuses this insert, and with it the whole approval.
    insert into public.shifts
      (store_id, employee_id, starts_at, ends_at, break_minutes, status, source, recommendation_id)
    values (
      rec.store_id,
      (final_payload ->> 'employeeId')::uuid,
      (final_payload ->> 'startsAt')::timestamptz,
      (final_payload ->> 'endsAt')::timestamptz,
      (final_payload ->> 'breakMinutes')::integer,
      'draft',
      'jambo',
      rec.id
    )
    returning id into new_shift;
  end if;

  insert into public.actions
    (store_id, recommendation_id, decision_id, kind, status, result, executed_at)
  values (
    rec.store_id,
    rec.id,
    new_decision,
    rec.kind,
    outcome,
    case when new_shift is null then '{}'::jsonb
      else jsonb_build_object('shiftId', new_shift) end,
    case when outcome = 'done' then now() end
  )
  returning * into new_action;

  return new_action;
end;
$$;


-- ---------------------------------------------------------------------------
-- Skip
-- ---------------------------------------------------------------------------

-- Skips a pending recommendation. The reason is optional, and `note` is the
-- owner's own words for the reason "other". It returns the new line of the
-- decision log.
create function public.skip_recommendation(
  target_recommendation uuid,
  reason public.skip_reason default null,
  note text default null
)
returns public.recommendation_decisions
language plpgsql security invoker set search_path = ''
as $$
declare
  rec public.recommendations;
  new_decision public.recommendation_decisions;
begin
  select * into rec
  from public.recommendations r
  where r.id = target_recommendation
  for update;

  if not found then
    raise exception 'This recommendation does not exist or is not yours to decide'
      using errcode = '42501';
  end if;

  if rec.status <> 'pending' then
    raise exception 'This recommendation is no longer waiting for a decision'
      using errcode = 'JM001';
  end if;

  if rec.expires_at is not null and rec.expires_at <= now() then
    raise exception 'The time for this recommendation has passed'
      using errcode = 'JM002';
  end if;

  insert into public.recommendation_decisions
    (store_id, recommendation_id, user_id, decision, original_payload, skip_reason, skip_note)
  values (
    rec.store_id, rec.id, (select auth.uid()), 'skipped', rec.payload,
    -- Spaces, tabs and line breaks around the note go. A note of nothing else
    -- is no note.
    reason, nullif(btrim(note, E' \t\n\r'), '')
  )
  returning * into new_decision;

  update public.recommendations r
  set status = 'skipped'
  where r.id = rec.id;

  return new_decision;
end;
$$;


-- ---------------------------------------------------------------------------
-- Undo
-- ---------------------------------------------------------------------------

-- Takes back the last decision on a recommendation and makes it pending again.
-- Nothing in the decision log is changed: the undo is a new line.
--
-- If the approval put a shift on the schedule, the shift is removed, but only
-- while it is still exactly as Jambo made it: a draft, never posted, never
-- edited. Otherwise the undo is refused (JM004) and nothing changes, because
-- by then the shift is the owner's own work.
--
-- It returns the new line of the decision log.
create function public.undo_recommendation(target_recommendation uuid)
returns public.recommendation_decisions
language plpgsql security invoker set search_path = ''
as $$
declare
  rec public.recommendations;
  last_action public.actions;
  new_decision public.recommendation_decisions;
begin
  select * into rec
  from public.recommendations r
  where r.id = target_recommendation
  for update;

  if not found then
    raise exception 'This recommendation does not exist or is not yours to decide'
      using errcode = '42501';
  end if;

  if rec.status not in ('approved', 'edited', 'skipped') then
    raise exception 'There is no decision on this recommendation to undo'
      using errcode = 'JM003';
  end if;

  if rec.status in ('approved', 'edited') then
    -- The action of the approval being undone: the newest one not undone yet.
    select * into last_action
    from public.actions a
    where a.recommendation_id = rec.id and a.status <> 'undone'
    order by a.created_at desc
    limit 1
    for update;

    if found then
      if last_action.status = 'done' and last_action.kind = 'add_shift' then
        -- updated_at moves on every edit, and posting is an edit too. So
        -- "updated_at = created_at" means nobody has touched the shift.
        delete from public.shifts s
        where s.recommendation_id = rec.id
          and s.store_id = rec.store_id
          and s.status = 'draft'
          and s.published_at is null
          and s.updated_at = s.created_at;

        if not found then
          raise exception 'The shift this approval added was changed, posted or deleted'
            using errcode = 'JM004';
        end if;
      end if;

      update public.actions a
      set status = 'undone'
      where a.id = last_action.id;
    end if;
  end if;

  insert into public.recommendation_decisions
    (store_id, recommendation_id, user_id, decision, original_payload)
  values (rec.store_id, rec.id, (select auth.uid()), 'undone', rec.payload)
  returning * into new_decision;

  update public.recommendations r
  set status = 'pending'
  where r.id = rec.id;

  return new_decision;
end;
$$;


-- ---------------------------------------------------------------------------
-- Saving what "Check coverage" found
-- ---------------------------------------------------------------------------

-- The staffing rule runs in the app (suggestShifts) and hands its answer to
-- this function, which saves it in one go:
--
-- 1. `filled_suggestions`: ids of pending staffing suggestions that are no
--    longer needed (the gap was filled, or its time passed). They become
--    'expired'.
-- 2. `new_suggestions`: a list of suggestions to add, each an object with
--    title, summary, metrics, reasonsFor, reasonsAgainst, evidence, payload,
--    impactCents, confidence, forDate, expiresAt, dedupeKey and
--    generatorVersion. One whose dedupeKey the store already has (pending, or
--    decided) is silently left out, so pressing the button twice adds nothing.
--
-- It returns the rows it really added.
create function public.save_staffing_suggestions(
  target_store uuid,
  new_suggestions jsonb,
  filled_suggestions uuid[]
)
returns setof public.recommendations
language plpgsql security invoker set search_path = ''
as $$
begin
  update public.recommendations r
  set status = 'expired'
  where r.store_id = target_store
    and r.id = any(filled_suggestions)
    and r.kind = 'add_shift'
    and r.status = 'pending';

  return query
  insert into public.recommendations (
    store_id, kind, category, title, summary, metrics, reasons_for,
    reasons_against, evidence, payload, impact_cents, confidence, status,
    for_date, expires_at, dedupe_key, generated_by, generator_version
  )
  select
    target_store, 'add_shift', 'staffing', s.title, s.summary, s.metrics,
    s."reasonsFor", s."reasonsAgainst", s.evidence, s.payload, s."impactCents",
    s.confidence, 'pending', s."forDate", s."expiresAt", s."dedupeKey",
    'rules', s."generatorVersion"
  from jsonb_to_recordset(coalesce(new_suggestions, '[]'::jsonb)) as s(
    title text,
    summary text,
    metrics jsonb,
    "reasonsFor" jsonb,
    "reasonsAgainst" jsonb,
    evidence jsonb,
    payload jsonb,
    "impactCents" integer,
    confidence public.recommendation_confidence,
    "forDate" date,
    "expiresAt" timestamptz,
    "dedupeKey" text,
    "generatorVersion" text
  )
  on conflict (store_id, dedupe_key) where status <> 'expired' do nothing
  returning *;
end;
$$;


-- ---------------------------------------------------------------------------
-- Who may call what
-- ---------------------------------------------------------------------------

-- Supabase lets everyone call a new function by default. Take that away, then
-- hand back only what is meant: signed-in people, with the access rules inside
-- deciding whether anything happens. The seed calls the last one with the
-- secret key.
revoke execute on function public.approve_recommendation(uuid, public.action_status, jsonb)
  from public, anon;
revoke execute on function public.skip_recommendation(uuid, public.skip_reason, text)
  from public, anon;
revoke execute on function public.undo_recommendation(uuid) from public, anon;
revoke execute on function public.save_staffing_suggestions(uuid, jsonb, uuid[])
  from public, anon;

grant execute on function public.approve_recommendation(uuid, public.action_status, jsonb)
  to authenticated, service_role;
grant execute on function public.skip_recommendation(uuid, public.skip_reason, text)
  to authenticated, service_role;
grant execute on function public.undo_recommendation(uuid)
  to authenticated, service_role;
grant execute on function public.save_staffing_suggestions(uuid, jsonb, uuid[])
  to authenticated, service_role;
