import { describe, expect, test } from "vitest";
import {
  addShiftEvidenceSchema,
  addShiftMetricsSchema,
  addShiftPayloadSchema,
  markdownPayloadSchema,
  markdownPrices,
  parsePayload,
  parseRecommendationContent,
  reasonsSchema,
  reorderPayloadSchema,
  reorderTotals,
  staffingSuggestionSchema,
} from "@/lib/domain/recommendation-payloads";

// The three recommendations of the demo store, written out by hand from "The
// demo store" in docs/04-phase-1.md.

const reorder = {
  payload: {
    style: "Nike Air Max 90",
    supplier: "Nike",
    unitCostCents: 9000,
    sizes: [
      { size: "8.5", quantity: 2 },
      { size: "9", quantity: 4 },
      { size: "9.5", quantity: 4 },
      { size: "10", quantity: 2 },
    ],
    arrivesOn: "2027-01-09",
  },
  metrics: { chip: { text: "7 requests · High priority", tone: "danger" } },
  evidence: {
    sizes: [
      { size: "8.5", onHand: 0 },
      { size: "9", onHand: 0 },
      { size: "9.5", onHand: 0 },
      { size: "10", onHand: 0 },
    ],
    requests: {
      total: 7,
      days: 10,
      leftWithoutBuying: 4,
      boughtSomethingElse: 3,
      bySize: [
        { size: "8.5", count: 1 },
        { size: "9", count: 3 },
        { size: "9.5", count: 2 },
        { size: "10", count: 1 },
      ],
    },
  },
};

const markdown = {
  payload: {
    style: "Fall Boots",
    percentOff: 25,
    originalPriceCents: 12000,
    units: 31,
  },
  metrics: { chip: { text: "Stale stock · 41 days idle", tone: "warning" } },
  evidence: {
    daysWithoutSale: 41,
    unitsOnShelf: 31,
    // 41 idle days: the last five whole weeks are empty.
    weeklyUnitsSold: [6, 3, 1, 0, 0, 0, 0, 0],
    nextStockInWeeks: 5,
  },
};

const SAM = "11111111-1111-4111-8111-1111111111e4";
const addShift = {
  payload: {
    employeeId: SAM,
    // Saturday 12 to 4 PM in Columbus, in winter.
    startsAt: "2027-01-02T17:00:00.000Z",
    endsAt: "2027-01-02T21:00:00.000Z",
    breakMinutes: 0,
  },
  metrics: {
    chip: { text: "Peak traffic · Sat 12–4 PM", tone: "brown" },
    costCents: 7200,
    employeeName: "Sam Carter",
    weekPaidMinutesAfter: 1200,
    maxWeeklyHours: 24,
  },
  evidence: {
    day: "2027-01-02",
    opensAt: "10:00",
    closesAt: "20:00",
    hours: [
      [10, 6, 4, 2, 2],
      [11, 8, 6, 2, 2],
      [12, 13, 9, 4, 3],
      [13, 14, 10, 4, 3],
      [14, 14, 10, 4, 3],
      [15, 13, 10, 4, 3],
      [16, 11, 8, 3, 4],
      [17, 9, 6, 3, 4],
      [18, 6, 5, 2, 2],
      [19, 4, 3, 1, 2],
    ].map(([hour, expected, baseline, needed, scheduled]) => ({
      time: `${hour}:00`,
      expectedTransactions: expected,
      baselineTransactions: baseline,
      needed,
      scheduled,
    })),
    gap: { startTime: "12:00", endTime: "16:00" },
    aboveNormalPct: 38,
  },
};

describe("the demo store's three recommendations fit their shapes", () => {
  test.each([
    ["reorder", reorder],
    ["markdown", markdown],
    ["add_shift", addShift],
  ] as const)("%s", (kind, row) => {
    const content = parseRecommendationContent({ kind, ...row });
    expect(content).toEqual({ kind, ...row });
  });

  test("a row that holds another kind's payload is refused", () => {
    expect(
      parseRecommendationContent({ kind: "reorder", ...markdown }),
    ).toBeNull();
    expect(
      parseRecommendationContent({
        kind: "add_shift",
        ...addShift,
        payload: reorder.payload,
      }),
    ).toBeNull();
  });

  test("a row with something missing is refused", () => {
    expect(
      parseRecommendationContent({
        kind: "markdown",
        ...markdown,
        metrics: {},
      }),
    ).toBeNull();
    expect(
      parseRecommendationContent({
        kind: "markdown",
        ...markdown,
        evidence: null,
      }),
    ).toBeNull();
  });
});

describe("reorder", () => {
  test("12 pairs at $90 are $1,080", () => {
    // 2 + 4 + 4 + 2 = 12 pairs, 12 x $90 = $1,080
    expect(reorderTotals(reorder.payload)).toEqual({
      pairs: 12,
      costCents: 108_000,
    });
  });

  test("a size can be set to 0", () => {
    const sizes = [
      { size: "8.5", quantity: 0 },
      { size: "9", quantity: 6 },
    ];
    const payload = { ...reorder.payload, sizes };
    expect(reorderPayloadSchema.safeParse(payload).success).toBe(true);
    // 6 x $90 = $540
    expect(reorderTotals(payload)).toEqual({ pairs: 6, costCents: 54_000 });
  });

  test("an order of nothing is refused, in plain words", () => {
    const sizes = reorder.payload.sizes.map((row) => ({ ...row, quantity: 0 }));
    const parsed = reorderPayloadSchema.safeParse({
      ...reorder.payload,
      sizes,
    });
    expect(parsed.success).toBe(false);
    expect(parsed.error?.issues[0].message).toBe(
      "Order at least one pair, or skip this suggestion.",
    );
  });

  test.each([-1, 1.5, Number.NaN])(
    "a quantity of %s is refused",
    (quantity) => {
      const sizes = [{ size: "9", quantity }];
      expect(
        reorderPayloadSchema.safeParse({ ...reorder.payload, sizes }).success,
      ).toBe(false);
    },
  );

  test("the arrival day must be a real calendar day", () => {
    for (const arrivesOn of ["2027-02-30", "Jan 9", "2027-01-09T00:00:00Z"]) {
      expect(
        reorderPayloadSchema.safeParse({ ...reorder.payload, arrivesOn })
          .success,
        arrivesOn,
      ).toBe(false);
    }
  });
});

describe("markdown", () => {
  test("25% off $120 is $90, giving up $30 a pair and $930 in all", () => {
    expect(markdownPrices(markdown.payload)).toEqual({
      newPriceCents: 9000, // $120 x 0.75
      givenUpPerUnitCents: 3000, // $120 - $90
      givenUpTotalCents: 93_000, // $30 x 31
      backIfAllSellCents: 279_000, // $90 x 31
    });
  });

  test("15% off $120 is $102", () => {
    expect(markdownPrices({ ...markdown.payload, percentOff: 15 })).toEqual({
      newPriceCents: 10_200, // $120 x 0.85
      givenUpPerUnitCents: 1800,
      givenUpTotalCents: 55_800, // $18 x 31
      backIfAllSellCents: 316_200, // $102 x 31
    });
  });

  test("a price that does not divide evenly is rounded to the cent", () => {
    // 15% off $19.99 is $16.9915, which is $16.99.
    // 35% off $0.99 is $0.6435, which is $0.64.
    // 50% off $0.25 is $0.125, and half a cent rounds up to $0.13.
    expect(
      markdownPrices({ percentOff: 15, originalPriceCents: 1999, units: 2 }),
    ).toEqual({
      newPriceCents: 1699,
      givenUpPerUnitCents: 300,
      givenUpTotalCents: 600,
      backIfAllSellCents: 3398,
    });
    expect(
      markdownPrices({ percentOff: 35, originalPriceCents: 99, units: 1 })
        .newPriceCents,
    ).toBe(64);
    expect(
      markdownPrices({ percentOff: 50, originalPriceCents: 25, units: 1 })
        .newPriceCents,
    ).toBe(13);
  });

  test.each([5, 15, 25, 70])("%s% is allowed", (percentOff) => {
    expect(
      markdownPayloadSchema.safeParse({ ...markdown.payload, percentOff })
        .success,
    ).toBe(true);
  });

  test.each([
    [0, "A markdown is at least 5%."],
    [75, "A markdown is at most 70%."],
    [12, "Choose a markdown in steps of 5%."],
  ])("%s% is refused, in plain words", (percentOff, message) => {
    const parsed = markdownPayloadSchema.safeParse({
      ...markdown.payload,
      percentOff,
    });
    expect(parsed.success).toBe(false);
    expect(parsed.error?.issues[0].message).toBe(message);
  });
});

describe("add a shift", () => {
  test("an open shift has no employee", () => {
    expect(
      addShiftPayloadSchema.safeParse({ ...addShift.payload, employeeId: null })
        .success,
    ).toBe(true);
    expect(
      addShiftMetricsSchema.safeParse({
        ...addShift.metrics,
        employeeName: null,
        weekPaidMinutesAfter: null,
        maxWeeklyHours: null,
      }).success,
    ).toBe(true);
  });

  test("the cost may be unknown, but never negative", () => {
    const withCost = (costCents: unknown) =>
      addShiftMetricsSchema.safeParse({ ...addShift.metrics, costCents })
        .success;
    expect(withCost(null)).toBe(true);
    expect(withCost(-1)).toBe(false);
    expect(withCost(72.5)).toBe(false);
  });

  test("the shift must end after it starts", () => {
    const { startsAt, endsAt } = addShift.payload;
    for (const times of [
      { startsAt: endsAt, endsAt: startsAt },
      { startsAt, endsAt: startsAt },
    ]) {
      expect(
        addShiftPayloadSchema.safeParse({ ...addShift.payload, ...times })
          .success,
      ).toBe(false);
    }
  });

  test("times must be instants in UTC, not clock times", () => {
    for (const startsAt of ["2027-01-02 12:00", "12:00", "2027-01-02"]) {
      expect(
        addShiftPayloadSchema.safeParse({ ...addShift.payload, startsAt })
          .success,
        startsAt,
      ).toBe(false);
    }
  });

  test("the employee must be an id", () => {
    expect(
      addShiftPayloadSchema.safeParse({
        ...addShift.payload,
        employeeId: "sam",
      }).success,
    ).toBe(false);
  });

  test("an hour without a forecast is allowed in the evidence", () => {
    const hours = addShift.evidence.hours.map((hour) => ({
      ...hour,
      expectedTransactions: null,
      baselineTransactions: null,
    }));
    expect(
      addShiftEvidenceSchema.safeParse({
        ...addShift.evidence,
        hours,
        aboveNormalPct: null,
      }).success,
    ).toBe(true);
  });
});

describe("checking a payload alone", () => {
  test("gives the payload back when it fits its kind", () => {
    const parsed = parsePayload("markdown", {
      ...markdown.payload,
      percentOff: 15,
    });
    expect(parsed.success).toBe(true);
    expect(parsed.data?.percentOff).toBe(15);
  });

  test("refuses another kind's payload", () => {
    expect(parsePayload("add_shift", markdown.payload).success).toBe(false);
  });

  test("drops keys the kind does not have", () => {
    const parsed = parsePayload("markdown", {
      ...markdown.payload,
      note: "x",
    });
    expect(parsed.data).toEqual(markdown.payload);
  });
});

describe("reasons", () => {
  test("at least one, and none of them empty", () => {
    expect(reasonsSchema.safeParse(["Adds $72 in labor."]).success).toBe(true);
    expect(reasonsSchema.safeParse([]).success).toBe(false);
    expect(reasonsSchema.safeParse(["  "]).success).toBe(false);
  });
});

describe("a staffing suggestion on its way into the database", () => {
  const suggestion = {
    title: "Add Sam on Saturday, 12 to 4 PM",
    summary: "Add Sam Carter on Saturday from 12 to 4 PM.",
    metrics: addShift.metrics,
    reasonsFor: ["Saturday's forecast is 38% above a normal Saturday."],
    reasonsAgainst: ["Adds $72 in labor."],
    evidence: addShift.evidence,
    payload: addShift.payload,
    impactCents: 7200,
    confidence: "early",
    forDate: "2026-12-27",
    expiresAt: addShift.payload.startsAt,
    dedupeKey: "add_shift:2027-01-02:12:00:16:00",
    generatorVersion: "staffing-rules-0",
  };

  test("fits", () => {
    expect(staffingSuggestionSchema.parse(suggestion)).toEqual(suggestion);
  });

  test("is refused without a reason against", () => {
    expect(
      staffingSuggestionSchema.safeParse({ ...suggestion, reasonsAgainst: [] })
        .success,
    ).toBe(false);
  });
});
