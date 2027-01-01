/**
 * Turning what an owner typed into the few words that matter, so that it can be
 * compared with the questions Jambo knows. No language model: a fixed list of
 * words, and a small allowance for typing mistakes.
 */

/** When a question is about. Each question says which of these it can answer. */
export type TimeWord =
  | "yesterday"
  | "today"
  | "tomorrow"
  | "weekday"
  | "week"
  | "month"
  | "next_week"
  | "next_month"
  | "season"
  /** A year, a quarter, a named month: nothing here covers those. */
  | "other";

const weekdays = [
  "sunday",
  "monday",
  "tuesday",
  "wednesday",
  "thursday",
  "friday",
  "saturday",
];

/** Words that carry no meaning here. Whatever is left is what was asked. */
export const ignored: ReadonlySet<string> = new Set(
  "a about after again anyone anybody someone somebody all also am an and any are as at be been before but by can compare could customer did do does each every everyone find for from full get give go going got doing had happen has have hello here hey hi how i if in into is it item jambo just kind know last left let level like ll look many me more most much my near need new next no number of off on one or our people please previous prior re recent right see shoe shop show so some still store tell than that the their them then there these they thing this time to total up us ve versus vs want was we were what when where which while will with worth would you your pair product style against check analyze analyse break down happening me".split(
    " ",
  ),
);

/** They turn a question around. `Reading.isNegated` keeps that. */
const negations =
  "not no never nobody none nothing neither nor without except isnt arent dont doesnt didnt wasnt werent havent hasnt hadnt wont cant cannot couldnt shouldnt wouldnt aint".split(
    " ",
  );
const negation = new RegExp(`\\b(${negations.join("|")})\\b`);

/** Different words for the same thing. The first is the one we keep. */
const synonyms = [
  "sale sell sold selling revenue turnover takings sales",
  "profit earn earned earning profitable loss losing p&l pnl",
  "margin markup",
  "target goal",
  "stock inventory shelf shelves stocked hand",
  "size sizing",
  "out empty missing gone",
  "ask asked asking request requested wanted wants",
  "miss missed lost lose demand walkout walked turned",
  "slow stuck dead deadstock stale idle aging aged sitting unsold",
  "staff staffed staffing employee team crew rota schedule scheduled shift working work",
  "labor labour wage",
  "floor",
  "who",
  "cash",
  "money",
  "bill invoice owe owed due",
  "rent",
  "order ordered ordering reorder restock buy",
  "arrived delivered received",
  "deliver delivery shipment arrive arriving arrival incoming coming come way",
  "late delayed overdue behind",
  "supplier vendor brand distributor",
  "reliable trust dependable",
  "least worst lowest fewest unreliable",
  "best top",
  "should",
  "paid",
  "cost",
  "spend spent spending expense",
  "why reason",
];

/** The word without its plural "s": "sizes" and "size" are one word. */
const singular = (word: string) =>
  word.length > 3 && word.endsWith("s") && !word.endsWith("ss")
    ? word.slice(0, -1)
    : word;

const canonical = new Map(
  synonyms.flatMap((group) => {
    const words = group.split(" ").map(singular);
    return words.map((word) => [word, words[0]] as const);
  }),
);

/** Time words, as single words. The longer ones are cut out first. */
const times = new Map<string, TimeWord>([
  ["yesterday", "yesterday"],
  ["today", "today"],
  ["tonight", "today"],
  ["now", "today"],
  ["currently", "today"],
  ["moment", "today"],
  ["tomorrow", "tomorrow"],
  ["week", "week"],
  ["weekly", "week"],
  ["month", "month"],
  ["monthly", "month"],
  ...weekdays.map((day) => [day, "weekday"] as const),
  ..."year yearly annual annually quarter quarterly weekend january february april june july august september october november december decade"
    .split(" ")
    .map((word) => [word, "other"] as const),
]);

/** Words that mean something else together than apart. */
const phrases: [RegExp, string][] = [
  // These have a "not" in them that does not turn anything around.
  [/\b(that )?(we|i) (did ?nt|did not|do ?nt|do not) have\b/g, " miss "],
  [/\bleft without (buying|anything|a purchase)\b/g, " walkout "],
  [/\bmiss(ed|ing)? out\b/g, " miss "],
  [/\bunpaid\b/g, " not paid "],
  // "Did I pay" is about what was done, "what do I pay" about what is ahead.
  [/\b(did|has|was|were|already)\b(.*)\bpay\b/g, " $2 paid "],
  [/\bmost (reliable|dependable)\b|\bon time\b/g, " best reliable "],
  [/\b(sells?|selling|sold) (the )?most\b/g, " best sales "],
  [
    /^what( is|s| are|re)?( we)? (sells?|selling)\b(?!.*\b(not|best|worst|least|slow\w*)\b)/g,
    " best sales ",
  ],
  // What was bought before is not what is on its way now.
  [/\b(did|have|had) (we|i) (buy|order|bought|ordered)\b/g, " bought "],
  [/\bcash\b(.*)\bdid\b|\bcash\b(?=.*\blast\b)/g, " past cash $1 "],
  [/\bto (order|buy|reorder)\b/g, " should order "],
  // "Off" alone is ignored, and would make this "who is on".
  [/\bwho\b(.*)\boff\b/g, " who absent $1 "],
  [/\bwalk(ed|s|ing)? (out|away)\b/g, " walkout "],
  [/\bmark(ed|ing)? down\b/g, " markdown "],
  // "Pairs" alone says nothing, because every shoe is one.
  [/\bhow many (pairs|shoes)\b(?! of)/g, " stock "],
  // Not "who is on the floor".
  [/\b(who|what) are you\b/g, " yourself "],
];

/** What a season is called in the answer. */
const seasons: [RegExp, string][] = [
  [/\bback[\s-]*to[\s-]*school\b/, "back-to-school"],
  [/\b(christmas|xmas)\b/, "Christmas"],
  [/\bblack friday\b/, "Black Friday"],
  [/\bholidays?( season)?\b/, "the holidays"],
  [/\b(spring|summer|winter|autumn)\b/, ""],
  // "Fall Boots" is a product, so "fall" needs a word that makes it a season.
  [/\b(for|this|next|in|the) fall\b(?! boots?)/, "fall"],
  [/\b(next|new|coming) season\b/, "next season"],
];

/** No capitals, accents, apostrophes or extra spaces. */
export function plain(text: string): string {
  return text
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase()
    .replace(/[’']s\b/g, "")
    .replace(/[’']/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

/** "Nike Air Max 90" as "nike", "air", "max", "90". */
export const wordsOf = (text: string): string[] =>
  plain(text)
    .split(/[^\p{L}\p{N}&.]+/u)
    .map((word) => singular(word.replace(/^\.+|\.+$/g, "")))
    .filter(Boolean);

export type Reading = {
  /** What was asked, without the words that carry no meaning. Once each. */
  words: string[];
  times: TimeWord[];
  /** 0 is Sunday. `null` when no weekday was named. */
  weekday: number | null;
  /** "Not", "nobody", "isn't": it asks the opposite. */
  isNegated: boolean;
  /** "How many", so an answer in dollars is no answer. */
  isCount: boolean;
  /** "Will". Most of what Jambo knows is about days that are over. */
  isFuture: boolean;
  /** "Who worked last Saturday". */
  isPastShift: boolean;
  /** "back-to-school". `null` when no season was named. */
  season: string | null;
};

/** Everything after this is ignored. Nobody asks one question in 60 words. */
const MAX_WORDS = 60;
const MAX_LETTERS = 2000;

/**
 * Reads a question. `known` is every word the questions and the time words
 * use, to put typing mistakes right.
 */
export function readQuestion(
  text: string,
  known: ReadonlySet<string> = new Set(),
): Reading {
  let rest = plain(text.slice(0, MAX_LETTERS)).replace(/\d+(\.\d+)?\s*%/g, " ");
  const isCount = /\bhow many\b|\bnumber of\b/.test(rest);
  for (const [pattern, word] of phrases) rest = rest.replace(pattern, word);
  const isNegated = negation.test(rest);
  const isFuture = /\b(will|going to|gonna)\b/.test(rest);
  const isPastShift =
    /\bworked\b|\b(was|were|did) .*\b(on|work|working)\b/.test(rest) ||
    new RegExp(`\\blast (${weekdays.join("|")})\\b`).test(rest);
  rest = rest.replace(new RegExp(negation, "g"), " ");
  const found = new Set<TimeWord>();
  const cut = (pattern: RegExp, time: TimeWord) => {
    rest = rest.replace(pattern, () => {
      found.add(time);
      return " ";
    });
  };

  let season: string | null = null;
  for (const [pattern, name] of seasons) {
    const match = pattern.exec(rest);
    if (!match) continue;
    season ??= name || match[0];
    cut(pattern, "season");
  }
  cut(/\b(next|coming|following) (7 days|week)\b/g, "next_week");
  cut(/\b(next|coming|following) (30 days|month|4 weeks)\b/g, "next_month");
  cut(/\b(7|seven) days\b/g, "week");
  cut(/\b(30|28|thirty) days\b|\b(4|four) weeks\b/g, "month");
  cut(/\b(19|20)\d\d\b/g, "other");

  const words = new Set<string>();
  let weekday: number | null = null;
  for (const typed of wordsOf(rest).slice(0, MAX_WORDS)) {
    if (ignored.has(typed)) continue;
    const word = corrected(typed, known);
    const time = times.get(word);
    if (time) {
      found.add(time);
      if (time === "weekday") weekday ??= weekdays.indexOf(word);
    } else if (!ignored.has(word)) {
      words.add(canonical.get(word) ?? word);
    }
  }
  return {
    words: [...words],
    times: [...found],
    weekday,
    isNegated,
    isCount,
    isFuture,
    isPastShift,
    season,
  };
}

/** "size 9.5", "size 2Y", "a 10.5": the size, and the text without it. */
export function takeSize(text: string): { size: string | null; rest: string } {
  const pattern =
    /\bsizes?\s+(\d+(?:\.\d+)?[kcy]?|x{0,3}[sl]|m)\b(?!\s*%)|\b(\d{1,2}\.5)\b(?!\s*%)/;
  const all = plain(text.slice(0, MAX_LETTERS));
  const match = pattern.exec(all);
  return match
    ? {
        size: (match[1] ?? match[2]).toUpperCase(),
        rest: all.replace(match[0], " "),
      }
    : { size: null, rest: all };
}

/** Every single word that means something here, spelled right. */
export const knownWords: ReadonlySet<string> = new Set([
  ...ignored,
  ...canonical.keys(),
  ...times.keys(),
]);

/** The known word somebody meant, or the word as it was typed. */
function corrected(word: string, known: ReadonlySet<string>): string {
  if (known.has(word)) return word;
  let best = word;
  let fewest = Infinity;
  for (const candidate of known) {
    if (!isMistypeOf(word, candidate)) continue;
    const mistakes = mistakesBetween(word, candidate);
    if (mistakes < fewest) [best, fewest] = [candidate, mistakes];
  }
  return best;
}

/**
 * Whether `typed` is likely `meant` with a mistake in it. Short words get very
 * little room, because they are close to many others: "snow" must never be
 * read as "slow", "show" or "now".
 */
export function isMistypeOf(typed: string, meant: string): boolean {
  if (typed === meant) return true;
  if (/\d/.test(typed + meant)) return false;
  const shortest = Math.min(typed.length, meant.length);
  if (shortest < 4 || typed[0] !== meant[0]) return false;
  if (shortest === 4) {
    // A letter too many or too few, or two swapped. Never another letter.
    return (
      (typed.length !== meant.length && mistakesBetween(typed, meant) === 1) ||
      isSwap(typed, meant)
    );
  }
  return mistakesBetween(typed, meant) <= (shortest >= 8 ? 2 : 1);
}

const isSwap = (a: string, b: string) =>
  a.length === b.length &&
  a !== b &&
  [...a].sort().join("") === [...b].sort().join("") &&
  mistakesBetween(a, b) === 1;

/** Letters added, left out, changed or swapped with their neighbour. */
function mistakesBetween(a: string, b: string): number {
  if (Math.abs(a.length - b.length) > 2) return 3;
  const rows = Array.from({ length: a.length + 1 }, (_, i) =>
    Array.from({ length: b.length + 1 }, (_, j) =>
      i === 0 ? j : j === 0 ? i : 0,
    ),
  );
  for (let i = 1; i <= a.length; i += 1) {
    for (let j = 1; j <= b.length; j += 1) {
      const change = a[i - 1] === b[j - 1] ? 0 : 1;
      rows[i][j] = Math.min(
        rows[i - 1][j] + 1,
        rows[i][j - 1] + 1,
        rows[i - 1][j - 1] + change,
      );
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) {
        rows[i][j] = Math.min(rows[i][j], rows[i - 2][j - 2] + 1);
      }
    }
  }
  return rows[a.length][b.length];
}
