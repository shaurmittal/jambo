/**
 * What the Edit dialog of a recommendation works out while the owner is
 * changing it. The checks and the sums are the ones the Schedule page uses.
 */
import {
  averageHourlyRateCents,
  shiftCostCents,
  weeklyPaidMinutes,
} from "./labor.ts";
import type {
  AddShiftPayload,
  MarkdownPayload,
  ReorderPayload,
} from "./recommendation-payloads.ts";
import type { ScheduleShift } from "./schedule-types.ts";
import type { WeekViewInput } from "./schedule-view.ts";
import { paidMinutes, shiftWeekStart } from "./shifts.ts";

/** More pairs of one size than any shop orders at once: a slip of the finger. */
const MAX_QUANTITY = 999;

/** A typed number of pairs, or `null` when it is not one. Empty is not zero. */
export function parseQuantity(text: string): number | null {
  const typed = text.trim();
  if (!/^\d{1,6}$/.test(typed)) return null;
  const quantity = Number(typed);
  return quantity <= MAX_QUANTITY ? quantity : null;
}

// An approval without a real change is logged as a plain approval. These say
// whether anything was changed.

export function isSameReorder(a: ReorderPayload, b: ReorderPayload): boolean {
  return (
    a.sizes.length === b.sizes.length &&
    a.sizes.every(
      ({ size, quantity }, index) =>
        size === b.sizes[index].size && quantity === b.sizes[index].quantity,
    )
  );
}

export function isSameMarkdown(
  a: MarkdownPayload,
  b: MarkdownPayload,
): boolean {
  return a.percentOff === b.percentOff;
}

export function isSameShift(a: AddShiftPayload, b: AddShiftPayload): boolean {
  return (
    a.employeeId === b.employeeId &&
    // The same moment can be written in two ways.
    Date.parse(a.startsAt) === Date.parse(b.startsAt) &&
    Date.parse(a.endsAt) === Date.parse(b.endsAt) &&
    a.breakMinutes === b.breakMinutes
  );
}

/** The schedule week a suggested shift belongs to, among the ones sent along. */
export function weekOfShift(
  { startsAt }: Pick<AddShiftPayload, "startsAt">,
  weeks: Readonly<Record<string, WeekViewInput>>,
): WeekViewInput | null {
  const shift = { startsAt: new Date(startsAt) };
  return (
    Object.values(weeks).find(
      ({ weekStart, settings }) =>
        shiftWeekStart(shift, settings) === weekStart,
    ) ?? null
  );
}

export type ShiftTotals = {
  paidMinutes: number;
  /** `null` when no pay rate is known for it. */
  costCents: number | null;
  /** The person's paid minutes that week with this shift. `null`: open shift. */
  weekPaidMinutesAfter: number | null;
};

/** What a shift that is not on the schedule yet would add to its week. */
export function shiftTotals(
  shift: ScheduleShift,
  { weekStart, settings, shifts, employees, rates }: WeekViewInput,
): ShiftTotals {
  const { employeeId } = shift;
  const rate =
    rates === null
      ? null
      : employeeId === null
        ? averageHourlyRateCents(employees, rates)
        : (rates[employeeId] ?? null);
  const minutes = paidMinutes(shift);
  const weekMinutes = weeklyPaidMinutes(
    [...shifts, shift],
    weekStart,
    settings,
  );
  return {
    paidMinutes: minutes,
    costCents: rate === null ? null : shiftCostCents(minutes, rate),
    weekPaidMinutesAfter:
      employeeId === null ? null : (weekMinutes[employeeId] ?? 0),
  };
}
