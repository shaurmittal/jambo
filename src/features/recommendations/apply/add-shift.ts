import { refuse } from "@/features/schedule/actions/as-scheduler";
import { checkBeforeSaving } from "@/features/schedule/actions/check-shift";
import { readWeekInput } from "@/features/schedule/read-week";
import type { AddShiftPayload } from "@/lib/domain/recommendation-payloads";
import type { PlannedShift } from "@/lib/domain/schedule-types";
import { isInSameWeek } from "@/lib/domain/shift-edit";
import { breakMinutesAllowed } from "@/lib/domain/shift-form";
import { firstName } from "@/lib/domain/shift-messages";
import { shiftWeekStart } from "@/lib/domain/shifts";
import { isStillShort } from "@/lib/domain/suggest-shifts";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import { formatTimeRangeWords, formatWeekdayShort } from "@/lib/time/format";
import { businessDayOf, snapToQuarterHour } from "@/lib/time/zoned";
import type { Applier } from "./types";

/** What the owner can do about a shift that cannot be added. */
const WHAT_NOW = "Edit the suggestion or skip it.";

const isOnQuarterHour = (instant: string) =>
  snapToQuarterHour(new Date(instant)).getTime() === Date.parse(instant);

const startOf = ({ startsAt }: AddShiftPayload) => ({
  startsAt: new Date(startsAt),
});

/** Jambo can really do this one: it puts a draft shift on the schedule. */
export const addShift: Applier<"add_shift"> = {
  withEdits(saved, edited, store) {
    // The same limits as the dialog on the Schedule page (`shiftFormSchema`).
    if (!isOnQuarterHour(edited.startsAt) || !isOnQuarterHour(edited.endsAt)) {
      return refuse("Choose a time on a quarter hour.");
    }
    if (!breakMinutesAllowed(edited.breakMinutes)) {
      return refuse("Choose a break of up to 4 hours.");
    }
    // The evidence on the card is about one week. A shift somewhere else would
    // be a new shift, not a change to this suggestion.
    if (!isInSameWeek(startOf(saved), startOf(edited), store)) {
      return refuse(
        "Keep the shift in the same week, or add it on the Schedule page.",
      );
    }
    // Everything in this payload is in the Edit form.
    return { ok: true, payload: edited };
  },

  async stillNeeded(scheduler, saved) {
    const { store } = scheduler;
    const week = await readWeekInput(
      scheduler,
      shiftWeekStart(startOf(saved), store),
      todayInTimeZone(store.timeZone),
    );
    return isStillShort(saved, week)
      ? { ok: true }
      : refuse(
          "Those hours have enough people now, so nothing was added. Skip this one, or add a shift on the Schedule page.",
        );
  },

  async prepare(scheduler, payload, recommendationId) {
    const { store } = scheduler;
    const shift: PlannedShift = {
      // The database chooses the shift's own id. The checks only need one that
      // no other shift has.
      id: recommendationId,
      employeeId: payload.employeeId,
      startsAt: new Date(payload.startsAt),
      endsAt: new Date(payload.endsAt),
      breakMinutes: payload.breakMinutes,
      note: null,
      status: "draft",
      source: "jambo",
      publishedAt: null,
    };
    const { refusal, person } = await checkBeforeSaving(scheduler, shift);
    if (refusal) return refuse(`${refusal.error} ${WHAT_NOW}`);

    const day = businessDayOf(shift.startsAt, store.timeZone);
    const who = person
      ? `${firstName(person.fullName)} is`
      : "An open shift is";
    const when = `${formatWeekdayShort(day)} ${formatTimeRangeWords(shift.startsAt, shift.endsAt, store.timeZone)}`;
    return {
      ok: true,
      outcome: "done",
      message: `Approved. ${who} on the schedule for ${when} as a draft.`,
      weekStart: shiftWeekStart(shift, store),
    };
  },
};
