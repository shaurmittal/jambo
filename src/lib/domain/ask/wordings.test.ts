import { describe, expect, test } from "vitest";
import { matchQuestion } from "./match";
import { questionIds } from "./questions";
import {
  allWordings,
  askWording,
  dayAsked,
  demandPeriod,
  isAboutToday,
  openingWordings,
  salesPeriod,
  wordingsForStyles,
} from "./wordings";

/** A Friday. */
const TODAY = "2027-01-01";
const styles = [{ id: "a", name: "Nike Air Max 90" }];

test("every button asks a question Jambo can answer", () => {
  const buttons = [
    ...allWordings("Nike Air Max 90"),
    ...openingWordings(TODAY, "Nike Air Max 90"),
  ];
  expect(buttons).toHaveLength(questionIds.length + 4);
  for (const text of buttons) {
    expect(matchQuestion(text, styles, TODAY), text).toMatchObject({
      kind: "asked",
    });
  }
});

test("the first button names the weekday yesterday is compared with", () => {
  expect(openingWordings(TODAY, null)[0]).toBe(
    "Compare yesterday's sales to last Thursday",
  );
});

test("a store without styles gets no button with a hole in it", () => {
  expect(askWording("style_stock", null)).toBeNull();
  expect(allWordings(null).join()).not.toContain("{");
});

test("an unclear style gives one button for each, four at most", () => {
  const five = [1, 2, 3, 4, 5].map((n) => ({ name: `Vans ${n}` }));
  expect(wordingsForStyles("sizes_asked", five)).toHaveLength(4);
  expect(wordingsForStyles("what_to_order", five)[0]).toBe(
    "How many Vans 1 do I have?",
  );
});

describe("which days", () => {
  test("sales", () => {
    expect(salesPeriod({ times: [] })).toBe("today");
    expect(salesPeriod({ times: ["week"] })).toBe("week");
    expect(salesPeriod({ times: ["week", "month"] })).toBe("month");
    expect(isAboutToday({ times: ["today"] })).toBe(true);
    expect(isAboutToday({ times: ["today", "yesterday"] })).toBe(false);
  });

  test("requests", () => {
    expect(demandPeriod({ times: [] }, "month")).toBe("month");
    expect(demandPeriod({ times: ["week"] }, "month")).toBe("week");
  });

  test("the schedule: the next day with that name, today included", () => {
    expect(dayAsked({ times: ["weekday"], weekday: 6 }, TODAY)).toBe(
      "2027-01-02",
    );
    expect(dayAsked({ times: ["weekday"], weekday: 5 }, TODAY)).toBe(TODAY);
    expect(dayAsked({ times: ["weekday"], weekday: 4 }, TODAY)).toBe(
      "2027-01-07",
    );
    expect(dayAsked({ times: ["tomorrow"], weekday: null }, TODAY)).toBe(
      "2027-01-02",
    );
    expect(dayAsked({ times: [], weekday: null }, TODAY)).toBe(TODAY);
  });
});
