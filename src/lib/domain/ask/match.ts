/**
 * Which question somebody asked. It compares the words that matter with the
 * ways each question can be asked, and takes the closest. When nothing is close
 * enough it says so: a wrong answer with a real number in it is worse than none.
 */
import { weekdayOf } from "../../time/calendar-day.ts";
import { commandIn, type CommandAbout } from "./command.ts";
import { findStyleIn, type StyleName } from "./find-style.ts";
import { questionIds, questions, STYLE, type QuestionId } from "./questions.ts";
import { knownWords, readQuestion, takeSize, type Reading } from "./words.ts";

/** What was asked, ready to be answered. */
export type Asked<Style extends StyleName = StyleName> = {
  id: QuestionId;
  /** Always there when the question needs one. */
  style: Style | null;
  size: string | null;
  season: string | null;
  /** 0 is Sunday. */
  weekday: number | null;
  times: Reading["times"];
};

export type Match<Style extends StyleName = StyleName> =
  | ({ kind: "asked" } & Asked<Style>)
  /** The question is clear, and the style is not. */
  | { kind: "which_style"; id: QuestionId; styles: Style[] }
  /** Something to do, and not a question. */
  | { kind: "command"; about: CommandAbout }
  /** The three closest questions, best first. */
  | { kind: "unknown"; nearest: QuestionId[] };

/**
 * OUR LIMIT, set by the questions in match.test.ts: 1 is the same words, 0 is
 * none in common. It lies just above two thirds on purpose. That is one word we
 * know beside one we do not, such as "sales tax", and it is a different question.
 */
export const CLOSE_ENOUGH = 0.67;

const NEAREST_SHOWN = 3;
/**
 * Questions whose answer names the brand of every order, so that "is the Brooks
 * order late" is answered by all of them. Any other answer would leave the
 * brand out without saying so.
 */
const showBrands: readonly QuestionId[] = ["on_the_way", "suppliers"];
/** The style's name and the days, as words beside the others. */
const STYLE_WORD = "{style}";
const wordFor = (time: string) => `{${time}}`;

/**
 * Words that turn a question into another one. They must be in both the
 * question and the wording it is compared with, or in neither: "which sizes are
 * in stock" is one word away from "which sizes are out of stock".
 */
const decisive = [
  "out",
  "slow",
  "late",
  "least",
  "best",
  "should",
  "arrived",
  "paid",
];

/** Answered in dollars or with names, so never to "how many". */
const notCounted: readonly QuestionId[] = [
  "sales",
  "margin",
  "profit",
  "best_styles",
  "worst_styles",
  "cash",
  "suppliers",
  "best_supplier",
];
/** These can look ahead. The others are about days that are over, or now. */
const looksAhead: readonly QuestionId[] = [
  "cash",
  "style_stock",
  "sizes_out",
  "what_to_order",
  "on_the_way",
  "staffing",
  "on_now",
];

/** Words that say less about which question it is than the others do. */
const lightWords = new Map([
  [STYLE_WORD, 0.5],
  ["should", 0.5],
]);
const TIME_WEIGHT = 0.25;

const weightOf = (word: string) =>
  lightWords.get(word) ?? (word.startsWith("{") ? TIME_WEIGHT : 1);
const weigh = (words: readonly string[]) =>
  words.reduce((sum, word) => sum + weightOf(word), 0);

/** The words of each example, once. */
const examples = questionIds.map((id) => ({
  id,
  wordings: [questions[id].ask, ...questions[id].examples].map((example) => {
    const { words, times, isNegated } = readQuestion(
      example.replace(STYLE, " "),
      knownWords,
    );
    return {
      isNegated,
      words: [
        ...words,
        ...times.map(wordFor),
        ...(example.includes(STYLE) ? [STYLE_WORD] : []),
      ],
    };
  }),
}));

const vocabulary = new Set([
  ...knownWords,
  ...examples.flatMap(({ wordings }) => wordings.flatMap(({ words }) => words)),
]);

/** How alike two sets of words are: twice the shared part, over both. */
function likeness(a: readonly string[], b: readonly string[]): number {
  const both = weigh(a) + weigh(b);
  return both === 0 ? 0 : (2 * weigh(a.filter((w) => b.includes(w)))) / both;
}

/**
 * `styles` is the store's own list. `today` is the calendar day in the store,
 * to tell whether "last Thursday" was yesterday.
 */
export function matchQuestion<Style extends StyleName>(
  text: string,
  styles: readonly Style[],
  today: string,
): Match<Style> {
  const about = commandIn(text);
  if (about) return { kind: "command", about };
  const { size, rest } = takeSize(text);
  const found = findStyleIn(rest, styles);
  const reading = readQuestion(
    found.kind === "none" ? rest : found.rest,
    vocabulary,
  );
  const plainWords = [
    ...reading.words,
    ...reading.times.map(wordFor),
    // "Do I have a size 9" is about sizes, also when the size is cut out.
    ...(size && found.kind === "none" ? ["size"] : []),
  ];
  const readings = [
    ...(found.kind === "none" ? [] : [{ words: [...plainWords, STYLE_WORD] }]),
    // "Is the Brooks order late" names a brand, so it can also be a question
    // about all orders. A question that names a style never is.
    ...(found.kind === "none" || (found.kind === "unsure" && found.isOnlyBrand)
      ? [{ words: plainWords, isGeneral: true }]
      : []),
  ];

  const best = rank(readings, reading.isNegated).find(
    ({ id, score, isGeneral }) =>
      score > CLOSE_ENOUGH &&
      questions[id].style !== (isGeneral ? "needs" : "no") &&
      (!isGeneral || found.kind === "none" || showBrands.includes(id)) &&
      speaksAbout(id, reading, today),
  );
  if (!best) {
    const nearest = [...new Set(rank(readings, null).map(({ id }) => id))];
    return { kind: "unknown", nearest: nearest.slice(0, NEAREST_SHOWN) };
  }
  if (found.kind === "unsure" && !best.isGeneral) {
    return { kind: "which_style", id: best.id, styles: found.styles };
  }
  const { season, weekday, times } = reading;
  return {
    kind: "asked",
    id: best.id,
    style: found.kind === "one" ? found.style : null,
    size,
    season,
    weekday,
    times,
  };
}

/**
 * Every question with how close it is, closest first. A tie, and everything
 * with nothing in common, is in the order of `questionIds`.
 */
function rank(
  readings: readonly { words: string[]; isGeneral?: boolean }[],
  /** Only wordings that fit this, "not" for "not". `null`: whatever is near. */
  isNegated: boolean | null,
) {
  return readings
    .flatMap(({ words, isGeneral = false }) =>
      examples.map(({ id, wordings }, place) => ({
        id,
        place,
        isGeneral,
        score: Math.max(
          0,
          ...wordings
            .filter(
              (wording) =>
                isNegated === null ||
                (wording.isNegated === isNegated &&
                  decisive.every(
                    (word) =>
                      words.includes(word) === wording.words.includes(word),
                  )),
            )
            .map((wording) => likeness(words, wording.words)),
        ),
      })),
    )
    .toSorted(
      (a, b) =>
        b.score - a.score ||
        // "Where is the Brooks delivery" means all of them, not one style.
        Number(b.isGeneral) - Number(a.isGeneral) ||
        a.place - b.place,
    );
}

/** Whether a question can speak about what was named: the days, and a count. */
function speaksAbout(
  id: QuestionId,
  { words, times, weekday, isCount, isFuture, isPastShift }: Reading,
  today: string,
): boolean {
  if (isCount && notCounted.includes(id)) return false;
  // How many were sold is only known by style and by whole weeks.
  if (isCount && words.includes("sales") && !words.includes("miss")) {
    return false;
  }
  if (isFuture && !looksAhead.includes(id)) return false;
  // The schedule is answered for the days ahead.
  if (isPastShift && (id === "staffing" || id === "on_now")) return false;
  if (!times.every((time) => questions[id].times.includes(time))) return false;
  // Sales are known for yesterday and not for any other single day. "Compare
  // yesterday with last Tuesday" is fine, because that is what it compares with.
  return (
    id !== "sales" ||
    weekday === null ||
    times.includes("yesterday") ||
    weekday === (weekdayOf(today) + 6) % 7
  );
}
