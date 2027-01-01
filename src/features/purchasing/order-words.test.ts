import { expect, test } from "vitest";
import type { PurchaseOrder } from "@/lib/domain/purchasing";
import { timingWords, toComeWords, whenWords } from "./order-words";

test.each([
  [0, "today"],
  [1, "tomorrow"],
  [13, "in 13 days"],
  [14, "in 2 weeks"],
  [35, "in 5 weeks"],
])("%i days ahead is %s", (days, words) => {
  expect(whenWords(days)).toBe(words);
});

test.each([
  [{ kind: "expected", daysLeft: 0 } as const, "Due today", "warning"],
  [{ kind: "expected", daysLeft: 1 } as const, "Tomorrow", "neutral"],
  [{ kind: "late", daysLate: 1 } as const, "1 day late", "danger"],
  [{ kind: "arrived", daysLate: 4 } as const, "4 days late", "warning"],
  [{ kind: "arrived", daysLate: 0 } as const, "On the day", "success"],
  [{ kind: "arrived", daysLate: -1 } as const, "1 day early", "success"],
])("%o reads %s", (timing, text, tone) => {
  expect(timingWords(timing)).toEqual({ text, tone });
});

test("what is to come counts pairs, and items when it is not all shoes", () => {
  const order = (category: "running" | "accessories") =>
    ({
      lines: [
        {
          style: "A",
          category,
          size: "9",
          quantity: 5,
          receivedQuantity: 4,
          unitCostCents: 1,
        },
      ],
    }) as unknown as PurchaseOrder;
  expect(toComeWords([order("running")])).toBe("1 pair to come");
  expect(toComeWords([order("running"), order("accessories")])).toBe(
    "2 items to come",
  );
});
