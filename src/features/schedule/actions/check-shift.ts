import type { PlannedShift, TeamMember } from "@/lib/domain/schedule-types";
import { checkShiftInWeek } from "@/lib/domain/shift-edit";
import { shiftWeekStart } from "@/lib/domain/shifts";
import { shiftProblems } from "../shift-text";
import { refuse, type Refusal, type Scheduler } from "./as-scheduler";
import { loadCheckRows } from "./check-rows";

/**
 * The rules of `checkShift`, on fresh data. Warnings do not stop a save. Saving
 * a shift by hand and approving one Jambo suggested both come through here.
 */
export async function checkBeforeSaving(
  { supabase, store }: Scheduler,
  shift: PlannedShift,
): Promise<{ refusal: Refusal | null; person: TeamMember | null }> {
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
