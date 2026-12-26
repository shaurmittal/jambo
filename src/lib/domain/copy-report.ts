/**
 * What "Copy last week" tells the owner afterwards: "Copied 22 shifts. Skipped
 * 2: Lena is off Thursday and Friday."
 */
import { formatWeekday } from "../time/format.ts";
import type { WeekCopySkip } from "./copy-week.ts";
import type { TeamMember } from "./schedule-types.ts";
import type { ShiftErrorCode } from "./shift-checks.ts";
import { firstName } from "./shift-messages.ts";

/** The rest of a sentence that starts with a name. `days` is "Thursday". */
const reasons: Record<ShiftErrorCode, (days: string) => string> = {
  time_off: (days) => `is off ${days}`,
  // It is true for the whole week, so the days would only be noise.
  inactive: () => "is no longer on the team",
  overlap: (days) => `would have two shifts at once on ${days}`,
  // A copied shift keeps its clock times. The only thing that can break them is
  // the night the clocks change.
  invalid_range: (days) =>
    `can't keep the same times on ${days}, because the clocks change`,
};

/**
 * `copied` is how many shifts were saved, and `skipped` has one entry for each
 * shift that was not. `people` gives the names.
 */
export function weekCopyReport(
  { copied, skipped }: { copied: number; skipped: readonly WeekCopySkip[] },
  people: readonly Pick<TeamMember, "id" | "fullName">[],
): string {
  if (copied === 0 && skipped.length === 0) {
    return "There were no shifts to copy.";
  }
  const done =
    copied === 0
      ? "No shifts were copied."
      : `Copied ${copied} ${copied === 1 ? "shift" : "shifts"}.`;
  if (skipped.length === 0) return done;

  const sentences = [...Map.groupBy(skipped, ({ employeeId }) => employeeId)]
    .map(([id, theirs]) => `${nameOf(id, people)} ${whyOf(theirs)}`)
    .join("; ");
  return `${done} Skipped ${skipped.length}: ${sentences}.`;
}

function nameOf(
  id: string | null,
  people: readonly Pick<TeamMember, "id" | "fullName">[],
): string {
  if (id === null) return "an open shift";
  const person = people.find((other) => other.id === id);
  return person ? firstName(person.fullName) : "somebody";
}

/** One person's reasons, each with its days in the order of the week. */
function whyOf(skipped: readonly WeekCopySkip[]): string {
  const clauses = [...Map.groupBy(skipped, ({ reason }) => reason)].map(
    ([reason, same]) => {
      const days = [...new Set(same.map(({ day }) => day))].toSorted();
      return reasons[reason](listOf(days.map(formatWeekday)));
    },
  );
  return listOf(clauses);
}

/** "Monday", "Monday and Friday", "Monday, Tuesday and Friday". */
function listOf(words: readonly string[]): string {
  if (words.length < 2) return words.join("");
  return `${words.slice(0, -1).join(", ")} and ${words.at(-1)}`;
}
