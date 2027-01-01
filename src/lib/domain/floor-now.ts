/**
 * Who is on shift at this moment, and when that changes, for "On the floor now"
 * on the Today page. It reads the same shifts as the Schedule page.
 */
import { formatTime } from "../time/format.ts";
import type { ScheduleShift } from "./schedule-types.ts";
import { firstName } from "./shift-messages.ts";
import { listOf } from "./words.ts";

type Person = { id: string; fullName: string };

export type FloorNow = {
  /** The bold start of the line, or `null` when nobody is on. */
  who: string | null;
  /** The rest of it, or the whole sentence when nobody is on. */
  text: string;
};

export const NOBODY_ON = "Nobody is scheduled right now.";

/**
 * "Priya and Diego" and "are on until 4 PM." when they all leave together.
 * When only some leave, or somebody joins, it says exactly that: "are on now.
 * Sam joins at 4 PM." Open shifts have nobody in them, so they do not count.
 *
 * `shifts` needs every shift that touches now or comes right after.
 */
export function floorNow(
  shifts: readonly ScheduleShift[],
  people: readonly Person[],
  now: Date,
  timeZone: string,
): FloorNow {
  const onNow = peopleOnAt(shifts, now);
  if (onNow.length === 0) return { who: null, text: NOBODY_ON };

  const names = (ids: readonly string[]) => listOf(shortNames(ids, people));
  const are = onNow.length === 1 ? "is" : "are";
  const change = nextChange(shifts, now, onNow);
  const at = formatTime(change.at, timeZone);
  if (change.on.length === 0) {
    return { who: names(onNow), text: `${are} on until ${at}.` };
  }

  const leaving = onNow.filter((id) => !change.on.includes(id));
  const joining = change.on.filter((id) => !onNow.includes(id));
  const clauses = [
    ...(leaving.length > 0
      ? [`${names(leaving)} ${leaving.length === 1 ? "leaves" : "leave"}`]
      : []),
    ...(joining.length > 0
      ? [`${names(joining)} ${joining.length === 1 ? "joins" : "join"}`]
      : []),
  ];
  return {
    who: names(onNow),
    text: `${are} on now. ${listOf(clauses)} at ${at}.`,
  };
}

/** Everybody with a shift at a moment, longest on first. */
function peopleOnAt(shifts: readonly ScheduleShift[], moment: Date): string[] {
  const ids = shifts
    .filter(({ startsAt, endsAt }) => startsAt <= moment && moment < endsAt)
    .toSorted((a, b) => a.startsAt.getTime() - b.startsAt.getTime())
    .flatMap(({ employeeId }) => (employeeId === null ? [] : [employeeId]));
  return [...new Set(ids)];
}

/**
 * The first moment after now when other people are on. Somebody whose next shift
 * starts the minute this one ends simply stays, so that is not a change.
 */
function nextChange(
  shifts: readonly ScheduleShift[],
  now: Date,
  onNow: readonly string[],
): { at: Date; on: string[] } {
  const moments = shifts
    .flatMap(({ startsAt, endsAt }) => [startsAt, endsAt])
    .filter((moment) => moment > now)
    .toSorted((a, b) => a.getTime() - b.getTime());
  for (const at of moments) {
    const on = peopleOnAt(shifts, at);
    const isSame =
      on.length === onNow.length && on.every((id) => onNow.includes(id));
    if (!isSame) return { at, on };
  }
  // Somebody is on now, so at the latest their last shift ends.
  throw new Error("A shift that is running has to end");
}

/** First names. Two people with the same one get their full names. */
function shortNames(
  ids: readonly string[],
  people: readonly Person[],
): string[] {
  return ids.map((id) => {
    const person = people.find((other) => other.id === id);
    if (!person) return "Somebody";
    const first = firstName(person.fullName);
    const isShared = people.some(
      (other) => other.id !== id && firstName(other.fullName) === first,
    );
    return isShared ? person.fullName : first;
  });
}
