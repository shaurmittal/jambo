/** Finding the style somebody means in a question, from the store's own list. */
import { ignored, isMistypeOf, knownWords, plain, wordsOf } from "./words.ts";

export type StyleName = { id: string; name: string };

export type FoundStyle<Style extends StyleName> =
  | { kind: "none" }
  /** `rest` is the question without the words of the style's name. */
  | { kind: "one"; style: Style; rest: string }
  /** More than one fits, or a different model was named. Ask which. */
  | {
      kind: "unsure";
      styles: Style[];
      rest: string;
      /** Only a word that several names share, such as the brand. */
      isOnlyBrand: boolean;
    };

/**
 * Words that are in style names and in ordinary questions too. One of them
 * alone never names a style: "will it snow" is not about Kids' Snow Boots.
 */
const everyday = new Set(
  "snow rain fall winter summer spring school kid old classic short low light water trail court shoe boot sock kit care spray force max air new balance crew wool up".split(
    " ",
  ),
);

/** How much of a name must be there when no single word of it is enough. */
const ENOUGH_OF_NAME = 0.6;

/**
 * "air max 90", "Nike airmax" misspelled by a letter, or just "samba" are enough
 * when only one style fits. A brand alone fits several, so then it is unsure.
 */
export function findStyleIn<Style extends StyleName>(
  text: string,
  styles: readonly Style[],
): FoundStyle<Style> {
  const names = styles.map((style) => ({ style, words: wordsOf(style.name) }));
  const inNames = new Map<string, number>();
  for (const { words } of names) {
    for (const word of new Set(words)) {
      inNames.set(word, (inNames.get(word) ?? 0) + 1);
    }
  }
  // "Airmax" is "air max".
  const joined = new Map(
    names.flatMap(({ words }) =>
      words.slice(1).map((word, index) => {
        const pair = [words[index], word];
        return [pair.join(""), pair] as const;
      }),
    ),
  );
  const weightOf = (word: string) =>
    (/^(\p{L}{1,2}|\d{1,2})$/u.test(word) ? 0.5 : 1) / (inNames.get(word) ?? 1);

  // "On" is in "Slip-On" and in half of all questions.
  const typed = wordsOf(text)
    .filter((word) => !ignored.has(word))
    .flatMap((word) => joined.get(word) ?? [word]);

  // A word with a meaning of its own is never a mistyped name: "stock" is one
  // letter away from "sock".
  const fits = (word: string, inName: string) =>
    word === inName || (!knownWords.has(word) && isMistypeOf(word, inName));

  const scored = names
    .map(({ style, words }) => {
      const hits = words.filter((name) => typed.some((w) => fits(w, name)));
      const weight = sum(hits.map(weightOf));
      const isTelling = hits.some(
        (word) =>
          inNames.get(word) === 1 &&
          !everyday.has(word) &&
          /^(\p{L}{4,}|\d{3,}.*|\d+\p{L}+.*)$/u.test(word),
      );
      return {
        style,
        words,
        hits,
        weight,
        isEnough:
          isTelling || weight / sum(words.map(weightOf)) >= ENOUGH_OF_NAME,
      };
    })
    .filter(
      ({ hits }) =>
        hits.length > 1 ||
        hits.some((word) => !everyday.has(word) && !/^\d{1,2}$/.test(word)),
    )
    .toSorted((a, b) => b.weight - a.weight || a.words.length - b.words.length);

  const best = scored[0];
  if (!best) return { kind: "none" };
  const alike = scored.filter(
    ({ weight, isEnough }) =>
      Math.abs(weight - best.weight) < 1e-9 && isEnough === best.isEnough,
  );
  const nameWords = alike.flatMap(({ words }) => words);
  // From the text itself and not from `typed`, so that "48%" stays whole.
  const rest = plain(text)
    .split(" ")
    .filter(
      (part) =>
        wordsOf(part).length === 0 ||
        !wordsOf(part)
          .flatMap((w) => joined.get(w) ?? [w])
          .every((w) => nameWords.some((name) => fits(w, name))),
    );
  const styleOf = ({ style }: { style: Style }) => style;

  if (alike.length > 1 || !best.isEnough) {
    return {
      kind: "unsure",
      styles: alike.map(styleOf),
      rest: rest.join(" "),
      isOnlyBrand: !best.isEnough,
    };
  }
  // "Air Max 97" when the store has the 90: say which one it has.
  const model = best.words.find((word) => /^\d+$/.test(word));
  const isOtherModel =
    model !== undefined &&
    !best.hits.includes(model) &&
    rest.some((word) => /^\d{2,}$/.test(word));
  return isOtherModel
    ? {
        kind: "unsure",
        styles: [best.style],
        rest: rest.filter((word) => !/^\d+$/.test(word)).join(" "),
        isOnlyBrand: false,
      }
    : { kind: "one", style: best.style, rest: rest.join(" ") };
}

const sum = (values: readonly number[]) => values.reduce((a, b) => a + b, 0);
