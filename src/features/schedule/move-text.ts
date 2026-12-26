/**
 * What is said while a shift is being moved: to a screen reader, and in the
 * line on the page for people who move it with the keyboard and can see it.
 *
 * Always names and the store's own days, never ids.
 */
import type {
  PlannedShift,
  StoreScheduleSettings,
  TeamMember,
} from "@/lib/domain/schedule-types";
import type { DropAnswer } from "@/lib/domain/shift-move";
import { shiftDay } from "@/lib/domain/shifts";
import {
  formatDayLong,
  formatTimeRange,
  formatTimeRangeWords,
} from "@/lib/time/format";
import { shiftProblems } from "./shift-text";

/** A cell of the grid with its person. `null` is the row of open shifts. */
export type MovePlace = { day: string; person: TeamMember | null };

export type MovedBy = "keyboard" | "pointer";

/** Read after a shift's name, to everybody who can move it. */
export const MOVE_INSTRUCTIONS =
  "Press Enter to edit this shift. Press Space to move this shift: then use the arrow keys to choose a day and a person, Space or Enter to drop it, or Escape to cancel.";

/** "Diego Ramirez, Tuesday, December 22" */
export function cellName(day: string, person: TeamMember | null): string {
  return `${person ? person.fullName : "Open shifts"}, ${formatDayLong(day)}`;
}

export function pickedUpText(
  shift: PlannedShift,
  person: TeamMember | null,
  by: MovedBy,
  timeZone: string,
): string {
  const whose = person ? `the shift of ${person.fullName}` : "the open shift";
  const day = formatDayLong(shiftDay(shift, timeZone));
  const times = formatTimeRangeWords(shift.startsAt, shift.endsAt, timeZone);
  const keys =
    by === "keyboard"
      ? " Use the arrow keys to move it, Space or Enter to drop it, or Escape to cancel."
      : "";
  return `Picked up ${whose}, ${day}, ${times}.${keys}`;
}

export function overText(place: MovePlace | null): string {
  return place
    ? `Over ${cellName(place.day, place.person)}.`
    : "Not over a day. The shift stays where it is if you drop it here.";
}

/** What a drop did. It says "Saving", because the server has not answered. */
export function droppedText(
  answer: DropAnswer,
  place: MovePlace | null,
  { settings }: { settings: StoreScheduleSettings },
): string {
  if (answer.kind === "unchanged" || !place) {
    return "Not moved. The shift is where it was.";
  }
  const { errors, warnings } = shiftProblems(
    {
      errors: answer.kind === "refused" ? answer.errors : [],
      warnings: answer.kind === "moved" ? answer.warnings : [],
    },
    place.person,
    settings,
  );
  if (answer.kind === "refused") return `Not moved. ${errors.join(" ")}`;
  return [
    `Dropped on ${cellName(place.day, place.person)}. Saving.`,
    ...(warnings.length > 0 ? [`Worth a look: ${warnings.join(" ")}`] : []),
  ].join(" ");
}

export function canceledText(
  shift: PlannedShift,
  person: TeamMember | null,
  timeZone: string,
): string {
  return `Move canceled. The shift stays on ${cellName(shiftDay(shift, timeZone), person)}.`;
}

/** The start of the line on the page: "Moving Priya Shah, 10 AM – 6 PM". */
export function movingText(
  shift: PlannedShift,
  person: TeamMember | null,
  timeZone: string,
): string {
  const times = formatTimeRange(shift.startsAt, shift.endsAt, timeZone);
  return `Moving ${person ? person.fullName : "open shift"}, ${times}`;
}
