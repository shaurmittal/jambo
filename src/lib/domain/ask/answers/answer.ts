/** What an answer is, and the small pieces every answer is made of. */
import { formatMoney } from "../../../money/format.ts";
import { formatMonthDay } from "../../../time/format.ts";

export type AnswerNumber = { label: string; value: string };

/** A suggestion the owner has not decided on yet. Jambo advises nothing else. */
export type OpenSuggestion = {
  /** "Reorder Nike Air Max 90". */
  title: string;
  href: string;
};

export type Answer = {
  /** One to three plain sentences. */
  text: string;
  /** The numbers behind it, already formatted. May be empty. */
  numbers: AnswerNumber[];
  /** What this answer does not know. */
  unknown: string | null;
  /** Where the numbers came from: "From your daily sales, up to yesterday." */
  source: string;
  /** The page that shows the same numbers. */
  link: { href: string; label: string };
  suggestion: OpenSuggestion | null;
};

/** What every answer needs to know about the store. */
export type AnswerContext = {
  /** The calendar day it is now in the store. */
  today: string;
  currency: string;
  timeZone: string;
};

/** How many rows of a longer list an answer shows. */
export const SHOWN = 5;

/** The first rows, and "3 more" when there are. */
export function firstOf<Item>(
  items: readonly Item[],
  toNumber: (item: Item) => AnswerNumber,
  one: string,
  many = `${one}s`,
): AnswerNumber[] {
  const more = items.length - SHOWN;
  return [
    ...items.slice(0, SHOWN).map(toNumber),
    ...(more > 0
      ? [{ label: `And ${more} more ${more === 1 ? one : many}`, value: "" }]
      : []),
  ];
}

/** Sentences next to each other. Empty ones are left out. */
export const sentences = (
  ...all: (string | false | null | undefined)[]
): string => all.filter(Boolean).join(" ");

/** "Dec 25 – Dec 31", or one day by itself. */
export const daysWords = ({ from, to }: { from: string; to: string }) =>
  from === to
    ? formatMonthDay(from)
    : `${formatMonthDay(from)} – ${formatMonthDay(to)}`;

export const moneyIn =
  (currency: string) =>
  (cents: number): string =>
    formatMoney(cents, currency);
