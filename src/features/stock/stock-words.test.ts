import { expect, test } from "vitest";
import { countOfMany, lastsWords, statusWords, unitWords } from "./stock-words";

const TODAY = "2027-01-02";
const facts = { isSoldOut: false, isNew: false, weeksOfStock: null };

test.each([
  [{ ...facts, weeksOfStock: 0.8 }, "Under a week of stock"],
  [{ ...facts, weeksOfStock: 1 }, "1 week of stock"],
  [{ ...facts, weeksOfStock: 6.5 }, "6.5 weeks of stock"],
  [{ ...facts, isSoldOut: true, weeksOfStock: 0 }, "None left"],
  [{ ...facts, isNew: true }, "Too new to say how long it lasts"],
  [facts, "No sale in 41 days"],
])("how long it lasts: %j", (given, words) => {
  expect(lastsWords(given, "2026-11-22", TODAY)).toBe(words);
});

test("a style without a pace still says what is known", () => {
  expect(lastsWords(facts, null, TODAY)).toBe("No sale yet");
  expect(lastsWords(facts, TODAY, TODAY)).toBe("First sale in weeks today");
});

test("counts pairs of shoes, and items of anything else", () => {
  expect(unitWords(1, "boots")).toBe("1 pair");
  expect(unitWords(480, "accessories")).toBe("480 items");
  expect(countOfMany(1240, "pair")).toBe("1,240 pairs");
});

test("the chip says how many sizes are out", () => {
  expect(statusWords({ status: "sizes_out", sizesOut: ["9"] })).toBe(
    "1 size out",
  );
  expect(statusWords({ status: "slow", sizesOut: ["9"] })).toBe("Slow");
});
