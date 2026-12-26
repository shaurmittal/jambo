import { describe, expect, test } from "vitest";
import { formatMoney, formatMoneyCompact, formatPercent } from "./format";

const NOT_WHOLE_CENTS = [16.5, Number.NaN, Number.POSITIVE_INFINITY];

describe("formatMoney", () => {
  test.each([
    [482_000, "$4,820"],
    [7200, "$72"],
    [1650, "$16.50"],
    [1605, "$16.05"],
    [5, "$0.05"],
    [0, "$0"],
    [-0, "$0"],
    [-7200, "-$72"],
    [-1650, "-$16.50"],
  ])("%d cents is %s", (cents, expected) => {
    expect(formatMoney(cents, "USD")).toBe(expected);
    expect(formatMoney(cents, "USD", { cents: "auto" })).toBe(expected);
  });

  test("cents disappear from $100 up, rounded to the nearest dollar", () => {
    expect(formatMoney(9999, "USD")).toBe("$99.99");
    expect(formatMoney(10_000, "USD")).toBe("$100");
    expect(formatMoney(10_049, "USD")).toBe("$100");
    expect(formatMoney(10_050, "USD")).toBe("$101");
    expect(formatMoney(262_350, "USD")).toBe("$2,624");
    // A refund rounds to the same number of dollars as the sale it undoes.
    expect(formatMoney(-262_350, "USD")).toBe("-$2,624");
  });

  test.each([
    [262_350, "$2,623.50"],
    [50_400, "$504.00"],
    [7200, "$72.00"],
    [0, "$0.00"],
    [-7200, "-$72.00"],
    [123_456_789, "$1,234,567.89"],
  ])('with cents "always", %d cents is %s', (cents, expected) => {
    expect(formatMoney(cents, "USD", { cents: "always" })).toBe(expected);
  });

  test("Canadian dollars carry a country mark", () => {
    expect(formatMoney(482_000, "CAD")).toBe("CA$4,820");
    expect(formatMoney(1650, "CAD")).toBe("CA$16.50");
    expect(formatMoney(-7200, "CAD")).toBe("-CA$72");
  });

  test.each(NOT_WHOLE_CENTS)("refuses %d cents", (cents) => {
    expect(() => formatMoney(cents, "USD")).toThrow(/Not a whole number/);
  });

  test("refuses something that is not a currency code", () => {
    expect(() => formatMoney(7200, "dollars")).toThrow();
  });
});

describe("formatMoneyCompact", () => {
  test.each([
    [930_000, "$9.3k"],
    [460_000, "$4.6k"],
    [1_840_000, "$18.4k"],
    [500_000, "$5k"],
    [95_000, "$950"],
    [1650, "$17"],
    [0, "$0"],
    [-930_000, "-$9.3k"],
    [-40, "$0"],
    [125_000_000, "$1,250k"],
  ])("%d cents is %s", (cents, expected) => {
    expect(formatMoneyCompact(cents, "USD")).toBe(expected);
  });

  test("an amount that rounds up to $1,000 becomes $1k", () => {
    expect(formatMoneyCompact(99_949, "USD")).toBe("$999");
    expect(formatMoneyCompact(99_950, "USD")).toBe("$1k");
    expect(formatMoneyCompact(100_000, "USD")).toBe("$1k");
  });

  test("exactly halfway rounds away from zero", () => {
    expect(formatMoneyCompact(935_000, "USD")).toBe("$9.4k");
    expect(formatMoneyCompact(-935_000, "USD")).toBe("-$9.4k");
    expect(formatMoneyCompact(934_999, "USD")).toBe("$9.3k");
  });

  test("Canadian dollars", () => {
    expect(formatMoneyCompact(930_000, "CAD")).toBe("CA$9.3k");
  });

  test.each(NOT_WHOLE_CENTS)("refuses %d cents", (cents) => {
    expect(() => formatMoneyCompact(cents, "USD")).toThrow(
      /Not a whole number/,
    );
  });
});

describe("formatPercent", () => {
  test("one decimal, and none when it would be zero", () => {
    expect(formatPercent(6.8356)).toBe("6.8%");
    expect(formatPercent(14)).toBe("14%");
    expect(formatPercent(13.98)).toBe("14%");
    expect(formatPercent(0)).toBe("0%");
    expect(formatPercent(-3.25, 2)).toBe("-3.25%");
    expect(formatPercent(-0.01)).toBe("0%");
  });

  test("a chosen number of decimals", () => {
    expect(formatPercent(6.8356, 0)).toBe("7%");
    expect(formatPercent(6.8356, 2)).toBe("6.84%");
  });

  test.each([Number.NaN, Number.POSITIVE_INFINITY])("refuses %d", (value) => {
    // What dividing labor cost by a forecast of $0 gives.
    expect(() => formatPercent(value)).toThrow(/Not a percentage/);
  });
});
