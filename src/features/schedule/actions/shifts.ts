"use server";

import { refresh } from "next/cache";
import type { z } from "zod";
import {
  getViewer,
  type CurrentStore,
  type Viewer,
} from "@/lib/auth/current-store";
import { canManageSchedule } from "@/lib/domain/roles";
import type { PlannedShift, TeamMember } from "@/lib/domain/schedule-types";
import {
  checkShiftInWeek,
  editShift,
  isInSameWeek,
  newShift,
} from "@/lib/domain/shift-edit";
import { firstName, shiftErrorMessage } from "@/lib/domain/shift-messages";
import { shiftWeekStart } from "@/lib/domain/shifts";
import { mapShiftRow } from "../map-rows";
import {
  createShiftSchema,
  deleteShiftSchema,
  updateShiftSchema,
  type DeleteShiftInput,
  type SaveShiftInput,
  type ShiftActionResult,
} from "../schema";
import { shiftProblems } from "../shift-text";
import { loadCheckRows } from "./check-rows";

type Scheduler = { supabase: Viewer["supabase"]; store: CurrentStore };

/** Postgres's code for "an exclusion rule says no": here, a double booking. */
const EXCLUSION_VIOLATION = "23P01";
/** Postgres's code for "this id is taken". */
const UNIQUE_VIOLATION = "23505";

const SHIFT_GONE = refuse(
  "This shift is no longer on the schedule. Somebody may have deleted it.",
);

/** Adds a draft shift. The browser chooses its id (see `schema.ts`). */
export async function createShift(
  input: SaveShiftInput,
): Promise<ShiftActionResult> {
  return asScheduler(createShiftSchema, input, async (scheduler, values) => {
    const { supabase, store } = scheduler;
    const { shiftId, ...details } = values;
    const shift = newShift(shiftId, details, store.timeZone);

    const { refusal, person } = await checkBeforeSaving(scheduler, shift);
    if (refusal) return refusal;

    const { error } = await supabase.from("shifts").insert({
      id: shift.id,
      store_id: store.id,
      ...columnsOf(shift),
      status: shift.status,
      source: shift.source,
    });
    // Saved before, but the answer got lost on the way and somebody pressed
    // Save again. The refreshed page shows the shift.
    if (error?.code === UNIQUE_VIOLATION) {
      return refuse(
        "This shift is already on the schedule. Close this to see it.",
      );
    }
    return savedOrRefused(error, shift, person);
  });
}

/** Changes a shift, or moves it to another person or day of the same week. */
export async function updateShift(
  input: SaveShiftInput,
): Promise<ShiftActionResult> {
  return asScheduler(updateShiftSchema, input, async (scheduler, values) => {
    const { supabase, store } = scheduler;
    const { shiftId, ...details } = values;

    const { data: row } = await supabase
      .from("shifts")
      .select(
        "id, employee_id, starts_at, ends_at, break_minutes, note, status, source, published_at",
      )
      .eq("id", shiftId)
      .eq("store_id", store.id)
      .maybeSingle()
      .throwOnError();
    if (!row) return SHIFT_GONE;

    const saved = mapShiftRow(row);
    const shift = editShift(saved, details, store.timeZone);
    // The database counts deleted posted shifts for each week. One that left
    // for another week would be missing from its old week without a trace.
    if (!isInSameWeek(saved, shift, store)) {
      return refuse(
        "A shift can't move to another week. Delete it here and add it there.",
      );
    }

    const { refusal, person } = await checkBeforeSaving(scheduler, shift);
    if (refusal) return refusal;
    // Nothing changed. Writing anyway would turn a posted shift into a draft.
    if (shift === saved) return { ok: true, shiftId };

    const { data: written, error } = await supabase
      .from("shifts")
      // `published_at` is left alone on purpose. See `editShift`.
      .update({ ...columnsOf(shift), status: shift.status })
      .eq("id", shiftId)
      .eq("store_id", store.id)
      .select("id");
    if (!error && written.length === 0) return SHIFT_GONE;
    return savedOrRefused(error, shift, person);
  });
}

/** Deletes a shift. The database counts it if the team had been given it. */
export async function deleteShift(
  input: DeleteShiftInput,
): Promise<ShiftActionResult> {
  return asScheduler(
    deleteShiftSchema,
    input,
    async ({ supabase, store }, { shiftId }) => {
      const { data } = await supabase
        .from("shifts")
        .delete()
        .eq("id", shiftId)
        .eq("store_id", store.id)
        .select("id")
        .throwOnError();
      return data.length === 0 ? SHIFT_GONE : { ok: true, shiftId };
    },
  );
}

// ---------------------------------------------------------------------------
// Shared steps. This file is "use server", and only what it exports can be
// called from a browser. None of these are exported.
// ---------------------------------------------------------------------------

/**
 * What every action here has in common: find out who is asking, stop anyone who
 * may not change the schedule, check the input, do the work, and have the page
 * read its data again.
 *
 * The page is refreshed after a refusal too. "Sam already has a shift then"
 * usually means the page was out of date, and now it shows that shift. It is
 * not refreshed when something broke, because then the page might not load, and
 * the owner would lose what they typed.
 */
async function asScheduler<Schema extends z.ZodType>(
  schema: Schema,
  input: unknown,
  work: (
    scheduler: Scheduler,
    values: z.output<Schema>,
  ) => Promise<ShiftActionResult>,
): Promise<ShiftActionResult> {
  try {
    const viewer = await getViewer();
    if (!viewer) return refuse("You're signed out. Sign in again to go on.");
    const { supabase, membership } = viewer;
    if (!membership || !canManageSchedule(membership.role)) {
      return refuse("Only an owner or a manager can change the schedule.");
    }

    const parsed = schema.safeParse(input);
    if (!parsed.success) return refuse(parsed.error.issues[0].message);

    const result = await work(
      { supabase, store: membership.store },
      parsed.data,
    );
    refresh();
    return result;
  } catch (error) {
    // Only the code and the message. A database error's details can quote the
    // whole row, and logs are kept.
    const { code, message } = error as { code?: string; message?: string };
    console.error("Changing a shift failed:", code, message);
    return refuse("Jambo couldn't save that change. Try again in a minute.");
  }
}

/** The rules of `checkShift`, on fresh data. Warnings do not stop a save. */
async function checkBeforeSaving(
  { supabase, store }: Scheduler,
  shift: PlannedShift,
): Promise<{ refusal: ShiftActionResult | null; person: TeamMember | null }> {
  const weekStart = shiftWeekStart(shift, store);
  const rows = await loadCheckRows(
    supabase,
    store,
    shift.employeeId,
    weekStart,
  );
  const person = rows.employees[0] ?? null;
  if (shift.employeeId !== null && !person) {
    return { refusal: refuse("That person isn't on your team."), person };
  }

  const { errors } = shiftProblems(
    checkShiftInWeek(shift, rows),
    person,
    store,
  );
  return {
    refusal: errors.length > 0 ? refuse(errors.join(" ")) : null,
    person,
  };
}

/** The columns an edit can change. */
function columnsOf(shift: PlannedShift) {
  return {
    employee_id: shift.employeeId,
    starts_at: shift.startsAt.toISOString(),
    ends_at: shift.endsAt.toISOString(),
    break_minutes: shift.breakMinutes,
    note: shift.note,
  };
}

/**
 * The database refuses double bookings too. That only happens when somebody
 * else saved a shift in the moment between our check and our write.
 */
function savedOrRefused(
  error: { code: string } | null,
  shift: PlannedShift,
  person: TeamMember | null,
): ShiftActionResult {
  if (error?.code === EXCLUSION_VIOLATION) {
    const name = person && firstName(person.fullName);
    return refuse(shiftErrorMessage("overlap", { name }));
  }
  if (error) throw error;
  return { ok: true, shiftId: shift.id };
}

function refuse(error: string): ShiftActionResult {
  return { ok: false, error };
}
