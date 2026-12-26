/**
 * What goes on paper when the Schedule page is printed.
 *
 * The page is made to be pinned up in the shop, so it must never show pay. This
 * copies over the few facts that are printed and leaves everything else behind,
 * so the part that draws the paper is never given a cost, a forecast, a warning
 * or a note. It adds nothing up: every number was worked out by `buildWeekView`.
 */
import type { WeekStatus } from "./schedule-status.ts";
import type { ShiftView, WeekView } from "./schedule-view.ts";

export type PrintableShift = {
  id: string;
  startsAt: Date;
  endsAt: Date;
  /** Not posted to the team yet. */
  isDraft: boolean;
};

export type PrintableRow = {
  id: string;
  name: string;
  role: string;
  /** Paid minutes in the whole week. */
  paidMinutes: number;
  /** Seven, one for each day. The shifts are in the order they start. */
  cells: { day: string; isTimeOff: boolean; shifts: PrintableShift[] }[];
};

export type PrintableWeek = {
  /** Seven, in order. */
  days: { day: string; isClosed: boolean; paidMinutes: number }[];
  /** The open shifts of each day, or `null` when the week has none. */
  openShifts: PrintableShift[][] | null;
  rows: PrintableRow[];
  status: WeekStatus;
  hasShifts: boolean;
};

export function printableWeek(view: WeekView): PrintableWeek {
  const openShifts = view.openShifts.map(({ shifts }) => shifts.map(toShift));
  return {
    days: view.days.map(({ day, isClosed, paidMinutes }) => ({
      day,
      isClosed,
      paidMinutes,
    })),
    openShifts: openShifts.some((shifts) => shifts.length > 0)
      ? openShifts
      : null,
    rows: view.rows.map(({ employee, weekPaidMinutes, cells }) => ({
      id: employee.id,
      name: employee.fullName,
      role: employee.roleTitle,
      paidMinutes: weekPaidMinutes,
      cells: cells.map(({ day, isTimeOff, shifts }) => ({
        day,
        isTimeOff,
        shifts: shifts.map(toShift),
      })),
    })),
    status: view.status,
    hasShifts: view.hasShifts,
  };
}

function toShift({ shift }: ShiftView): PrintableShift {
  return {
    id: shift.id,
    startsAt: shift.startsAt,
    endsAt: shift.endsAt,
    isDraft: shift.status === "draft",
  };
}

/**
 * Where the week stands, for somebody who reads it on a wall. Anything that is
 * not final says so, so that nobody pins up the wrong week.
 */
export function printStatus(status: WeekStatus): {
  isFinal: boolean;
  text: string;
} {
  switch (status.kind) {
    case "posted":
      return { isFinal: true, text: "Posted to the team" };
    case "draft":
      return {
        isFinal: false,
        text: "Draft, not final. This week is not posted to the team yet.",
      };
    case "posted_with_changes": {
      const { unpostedChanges } = status;
      const changes =
        unpostedChanges === 1
          ? "1 change is"
          : `${unpostedChanges} changes are`;
      return {
        isFinal: false,
        text: `Not final. ${changes} not posted to the team yet.`,
      };
    }
  }
}
