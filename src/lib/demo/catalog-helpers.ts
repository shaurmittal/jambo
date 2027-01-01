/** Small pure helpers the files of the demo catalogue share. */
import type { Database } from "../supabase/database.types.ts";

type Tables = Database["public"]["Tables"];
export type Row<Table extends keyof Tables> = Tables[Table]["Insert"];
/** A row whose id is known, so that other rows can point at it. */
export type RowWithId<Table extends keyof Tables> = Row<Table> & { id: string };
/**
 * The database fills in the moment and the name when a person logs a request.
 * For the seed it does not, so here both are required.
 */
export type DemandRequestRow = RowWithId<"demand_requests"> & {
  requested_at: string;
  logged_by_name: string;
};

/**
 * Works out a row's id from what the row is about, so running the seed again
 * gives the same id. The seed passes in `idFor` from `scripts/seed/ids.ts`.
 */
export type MakeId = (
  table: string,
  ...naturalKey: (string | number)[]
) => string;

export const sum = (numbers: readonly number[]) =>
  numbers.reduce((total, number) => total + number, 0);

/**
 * Splits whole units over weights, so that the parts add up to the total
 * exactly. What rounding down leaves over goes to the largest remainders.
 */
export function spread(total: number, weights: readonly number[]): number[] {
  const whole = sum(weights);
  if (whole === 0) return weights.map(() => 0);
  const exact = weights.map((weight) => (total * weight) / whole);
  const parts = exact.map(Math.floor);
  const byRemainder = exact
    .map((value, index) => ({ index, left: value - parts[index] }))
    .sort((a, b) => b.left - a.left || a.index - b.index);
  for (const { index } of byRemainder.slice(0, total - sum(parts))) {
    parts[index] += 1;
  }
  return parts;
}

/**
 * Numbers from 0 up to 1 that look random but are always the same for the same
 * text. The demo data must not change when the seed runs again. (The hash is
 * FNV-1a and the generator mulberry32, both well known and tiny.)
 */
export function diceFor(text: string): () => number {
  let state = 2166136261;
  for (const character of text) {
    state = Math.imul(state ^ (character.codePointAt(0) ?? 0), 16777619);
  }
  return () => {
    state = (state + 0x6d2b79f5) | 0;
    let mixed = Math.imul(state ^ (state >>> 15), 1 | state);
    mixed ^= mixed + Math.imul(mixed ^ (mixed >>> 7), 61 | mixed);
    return ((mixed ^ (mixed >>> 14)) >>> 0) / 4294967296;
  };
}

/** One item, where a heavier one is picked more often. */
export function pickWeighted<Item>(
  items: readonly Item[],
  weightOf: (item: Item) => number,
  dice: () => number,
): Item {
  let left = dice() * sum(items.map(weightOf));
  for (const item of items) {
    left -= weightOf(item);
    if (left < 0) return item;
  }
  return items[items.length - 1];
}

/**
 * The same day of the month, so many months later (or earlier, when negative).
 * A day the month does not have becomes its last day.
 */
export function addMonths(day: string, count: number): string {
  const [year, month, date] = day.split("-").map(Number);
  const lastOfMonth = new Date(Date.UTC(year, month + count, 0));
  const wanted = Math.min(date, lastOfMonth.getUTCDate());
  lastOfMonth.setUTCDate(wanted);
  return lastOfMonth.toISOString().slice(0, 10);
}
