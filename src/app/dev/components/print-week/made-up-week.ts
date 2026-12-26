import type { PrintableShift, PrintableWeek } from "@/lib/domain/print-week";
import { weekDays } from "@/lib/time/calendar-day";
import { zonedTimeToUtc } from "@/lib/time/zoned";

const WEEK_START = "2027-03-01";
const TIME_ZONE = "America/New_York";

/** Short and long ones, because the long ones decide how tall a row is. */
const people = [
  { name: "Priya Shah", role: "Assistant manager" },
  { name: "Sam Carter", role: "Sales associate, part-time" },
  { name: "Alexandria Montgomery-Whitfield", role: "Sales associate" },
  { name: "Diego Ramirez", role: "Stock and sales" },
];

/**
 * A busy week for a team of this size. Everybody has a day with two shifts, a
 * day off and times that are not on the hour. Some shifts are drafts and some
 * are open, and the store is closed on Sunday. The hours are examples: they do
 * not add up.
 */
export function madeUpWeek(teamSize: number) {
  const days = weekDays(WEEK_START);
  const shift = (
    day: string,
    from: string,
    to: string,
    isDraft = false,
  ): PrintableShift => ({
    id: `${day} ${from}`,
    startsAt: zonedTimeToUtc(day, from, TIME_ZONE),
    endsAt: zonedTimeToUtc(day, to, TIME_ZONE),
    isDraft,
  });

  const week: PrintableWeek = {
    days: days.map((day, index) => ({
      day,
      isClosed: index === 6,
      paidMinutes: index === 6 ? 0 : 4350,
    })),
    openShifts: days.map((day, index) =>
      index === 5
        ? [shift(day, "12:00", "16:00"), shift(day, "16:00", "20:00", true)]
        : [],
    ),
    rows: Array.from({ length: teamSize }, (_, person) => ({
      id: String(person),
      ...people[person % people.length],
      paidMinutes: 2250,
      cells: days.map((day, index) => {
        // Moves everybody's week along by a day, so the rows differ.
        const turn = (index + person) % 6;
        const shifts =
          index === 6 || turn === 0
            ? []
            : turn === 1
              ? [shift(day, "10:00", "13:00"), shift(day, "16:00", "20:00")]
              : turn === 2
                ? [shift(day, "10:30", "18:30", true)]
                : [shift(day, "10:00", "18:00")];
        return { day, isTimeOff: index !== 6 && turn === 0, shifts };
      }),
    })),
    status: { kind: "posted_with_changes", unpostedChanges: teamSize + 1 },
    hasShifts: true,
  };
  return { week, weekStart: WEEK_START, timeZone: TIME_ZONE };
}
