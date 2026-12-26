/**
 * What a recommendation carries, by kind.
 *
 * A recommendation is data, not code. Three of its columns are free-form JSON
 * in the database, and the shapes here are what the app expects inside them:
 *
 * - `payload`: the exact action to carry out if the owner approves. "Edit"
 *   changes this and nothing else.
 * - `metrics`: what the card shows that cannot be worked out from the payload,
 *   such as the status chip and, for a shift, what it costs.
 * - `evidence`: the facts behind the suggestion, drawn in the card's panels.
 *
 * Everything that reads or writes those columns checks them with these
 * schemas first: the seed, the staffing rule, the Server Actions and the page.
 *
 * Keys are camelCase, also inside the database, so there is one spelling
 * everywhere. The Postgres function `approve_recommendation` reads the
 * `add_shift` payload by these names, so renaming a key there needs a
 * migration too.
 *
 * Numbers that follow from a payload (total pairs, the new price) are never
 * stored. The small functions at the end work them out, so they stay right
 * while the owner edits.
 */
import { z } from "zod";
import { isCalendarDay } from "../time/calendar-day.ts";
import {
  recommendationConfidenceSchema,
  type RecommendationKind,
} from "./recommendation-enums.ts";

// ---------------------------------------------------------------------------
// Small pieces
// ---------------------------------------------------------------------------

/** A calendar day in the store's time zone, such as "2026-12-26". */
const calendarDay = z.string().refine(isCalendarDay, "Not a calendar day.");

/** A moment in time, written in UTC: "2026-12-26T17:00:00.000Z". */
const instant = z.iso.datetime();

/** A time on the store's clock, "10:00". "24:00" is the end of the day. */
const timeOfDay = z
  .string()
  .regex(/^(([01]\d|2[0-3]):[0-5]\d|24:00)$/, "Not a time of day.");

const text = z.string().trim().min(1);
const count = z.number().int().min(0);
const cents = z.number().int().min(0);

/** The chip colors that exist (`Chip` in src/components/ui/chip.tsx). */
export const chipTones = [
  "success",
  "warning",
  "danger",
  "lilac",
  "brown",
  "neutral",
] as const;

/** The status chip at the top right of a card: "Stale stock · 41 days idle". */
const chipSchema = z.object({ text, tone: z.enum(chipTones) });
export type RecommendationChip = z.infer<typeof chipSchema>;

/** Reasons for or against, most important first. Never empty. */
export const reasonsSchema = z.array(text).min(1);

// ---------------------------------------------------------------------------
// Reorder
// ---------------------------------------------------------------------------

export const reorderPayloadSchema = z.object({
  /** "Nike Air Max 90". */
  style: text,
  /** "Nike". */
  supplier: text,
  /** What one pair costs the store. */
  unitCostCents: cents,
  /** How many pairs of each size. A size can be 0, the whole order cannot. */
  sizes: z
    .array(z.object({ size: text, quantity: count }))
    .min(1)
    .refine(
      (sizes) => sizes.some(({ quantity }) => quantity > 0),
      "Order at least one pair, or skip this suggestion.",
    ),
  /** The day the order would arrive if it were placed today. */
  arrivesOn: calendarDay,
});
export type ReorderPayload = z.infer<typeof reorderPayloadSchema>;

export const reorderMetricsSchema = z.object({ chip: chipSchema });
export type ReorderMetrics = z.infer<typeof reorderMetricsSchema>;

export const reorderEvidenceSchema = z.object({
  /** One box per size on the card, with the pairs in stock. */
  sizes: z.array(z.object({ size: text, onHand: count })).min(1),
  /** What customers asked for and could not buy. */
  requests: z.object({
    total: count,
    /** Over how many days they were counted. */
    days: z.number().int().min(1),
    leftWithoutBuying: count,
    boughtSomethingElse: count,
    bySize: z.array(z.object({ size: text, count })),
  }),
});
export type ReorderEvidence = z.infer<typeof reorderEvidenceSchema>;

// ---------------------------------------------------------------------------
// Markdown
// ---------------------------------------------------------------------------

export const MARKDOWN_MIN_PERCENT = 5;
export const MARKDOWN_MAX_PERCENT = 70;
export const MARKDOWN_STEP_PERCENT = 5;

export const markdownPayloadSchema = z.object({
  /** "Fall Boots". */
  style: text,
  /** 25 means 25% off. */
  percentOff: z
    .number()
    .int()
    .min(MARKDOWN_MIN_PERCENT, "A markdown is at least 5%.")
    .max(MARKDOWN_MAX_PERCENT, "A markdown is at most 70%.")
    .multipleOf(MARKDOWN_STEP_PERCENT, "Choose a markdown in steps of 5%."),
  /** The price before the markdown. */
  originalPriceCents: z.number().int().min(1),
  /** How many are on the shelf. */
  units: z.number().int().min(1),
});
export type MarkdownPayload = z.infer<typeof markdownPayloadSchema>;

export const markdownMetricsSchema = z.object({ chip: chipSchema });
export type MarkdownMetrics = z.infer<typeof markdownMetricsSchema>;

export const markdownEvidenceSchema = z.object({
  daysWithoutSale: count,
  unitsOnShelf: count,
  /** Units sold per week, oldest week first, for the small bars. */
  weeklyUnitsSold: z.array(z.number().min(0)),
  /** "Spring stock arrives in 5 weeks". `null` when nothing is on its way. */
  nextStockInWeeks: z.number().int().min(0).nullable(),
});
export type MarkdownEvidence = z.infer<typeof markdownEvidenceSchema>;

// ---------------------------------------------------------------------------
// Add a shift
// ---------------------------------------------------------------------------

export const addShiftPayloadSchema = z
  .object({
    /** `null` is an open shift that nobody has yet. */
    employeeId: z.uuid().nullable(),
    startsAt: instant,
    endsAt: instant,
    breakMinutes: count,
  })
  .refine(
    ({ startsAt, endsAt }) => Date.parse(endsAt) > Date.parse(startsAt),
    "A shift ends after it starts.",
  );
export type AddShiftPayload = z.infer<typeof addShiftPayloadSchema>;

export const addShiftMetricsSchema = z.object({
  chip: chipSchema,
  /**
   * What the shift costs. This is a person's pay in another form, which is why
   * staff cannot read recommendations. `null` when no pay rate is known.
   */
  costCents: cents.nullable(),
  /** The person's full name, or `null` for an open shift. */
  employeeName: text.nullable(),
  /**
   * The person's paid minutes that week once this shift is added, and their
   * own weekly maximum: "Sam at 20 of 24 hours". Both `null` for an open
   * shift.
   */
  weekPaidMinutesAfter: count.nullable(),
  maxWeeklyHours: z.number().positive().nullable(),
});
export type AddShiftMetrics = z.infer<typeof addShiftMetricsSchema>;

export const addShiftEvidenceSchema = z.object({
  /** The day of the shift, on the store's calendar. */
  day: calendarDay,
  /** When the store opens and closes that day, for the timeline. */
  opensAt: timeOfDay,
  closesAt: timeOfDay,
  /** Every open hour of that day, before the shift is added. */
  hours: z
    .array(
      z.object({
        /** When the hour starts on the store's clock. */
        time: timeOfDay,
        /** `null` means there is no forecast for this hour. */
        expectedTransactions: z.number().min(0).nullable(),
        baselineTransactions: z.number().min(0).nullable(),
        needed: count,
        scheduled: count,
      }),
    )
    .min(1),
  /** The stretch that is short of people. */
  gap: z.object({ startTime: timeOfDay, endTime: timeOfDay }),
  /**
   * How far the day's forecast is above a normal day like it, as a whole
   * percent: 38 means 38% above. `null` when there is nothing to compare with.
   */
  aboveNormalPct: z.number().int().nullable(),
});
export type AddShiftEvidence = z.infer<typeof addShiftEvidenceSchema>;

// ---------------------------------------------------------------------------
// By kind
// ---------------------------------------------------------------------------

/** The three shapes of each kind. A new kind is added here. */
export const recommendationShapes = {
  reorder: {
    payload: reorderPayloadSchema,
    metrics: reorderMetricsSchema,
    evidence: reorderEvidenceSchema,
  },
  markdown: {
    payload: markdownPayloadSchema,
    metrics: markdownMetricsSchema,
    evidence: markdownEvidenceSchema,
  },
  add_shift: {
    payload: addShiftPayloadSchema,
    metrics: addShiftMetricsSchema,
    evidence: addShiftEvidenceSchema,
  },
} as const satisfies Record<
  RecommendationKind,
  { payload: z.ZodType; metrics: z.ZodType; evidence: z.ZodType }
>;

export type PayloadOf<Kind extends RecommendationKind> = z.infer<
  (typeof recommendationShapes)[Kind]["payload"]
>;
export type MetricsOf<Kind extends RecommendationKind> = z.infer<
  (typeof recommendationShapes)[Kind]["metrics"]
>;
export type EvidenceOf<Kind extends RecommendationKind> = z.infer<
  (typeof recommendationShapes)[Kind]["evidence"]
>;

/** A recommendation's kind with its three checked JSON columns. */
export type RecommendationContent = {
  [Kind in RecommendationKind]: {
    kind: Kind;
    payload: PayloadOf<Kind>;
    metrics: MetricsOf<Kind>;
    evidence: EvidenceOf<Kind>;
  };
}[RecommendationKind];

/**
 * Checks the three JSON columns of a recommendation against its kind. `null`
 * means the row does not hold what its kind promises, and must not be shown
 * or carried out.
 */
export function parseRecommendationContent(row: {
  kind: RecommendationKind;
  payload: unknown;
  metrics: unknown;
  evidence: unknown;
}): RecommendationContent | null {
  const shapes = recommendationShapes[row.kind];
  const payload = shapes.payload.safeParse(row.payload);
  const metrics = shapes.metrics.safeParse(row.metrics);
  const evidence = shapes.evidence.safeParse(row.evidence);
  if (!payload.success || !metrics.success || !evidence.success) return null;
  // The three were checked against the same kind, which TypeScript cannot
  // follow through the lookup above.
  return {
    kind: row.kind,
    payload: payload.data,
    metrics: metrics.data,
    evidence: evidence.data,
  } as RecommendationContent;
}

/**
 * Checks a payload alone, for example the one the owner changed in the Edit
 * dialog. The answer is zod's: `success`, then `data` or `error`.
 */
export function parsePayload<Kind extends RecommendationKind>(
  kind: Kind,
  payload: unknown,
) {
  return recommendationShapes[kind].payload.safeParse(
    payload,
  ) as z.ZodSafeParseResult<PayloadOf<Kind>>;
}

// ---------------------------------------------------------------------------
// A staffing suggestion on its way into the database
// ---------------------------------------------------------------------------

/**
 * One suggestion as the staffing rule hands it to the Postgres function
 * `save_staffing_suggestions`, which reads these exact names. The function
 * fills in the rest: the store, the kind, the category and "made by rules".
 */
export const staffingSuggestionSchema = z.object({
  title: text,
  summary: text,
  metrics: addShiftMetricsSchema,
  reasonsFor: reasonsSchema,
  reasonsAgainst: reasonsSchema,
  evidence: addShiftEvidenceSchema,
  payload: addShiftPayloadSchema,
  impactCents: cents,
  confidence: recommendationConfidenceSchema,
  /** The day the suggestion was made, on the store's calendar. */
  forDate: calendarDay,
  /** The shift's start: after it, the suggestion is no longer offered. */
  expiresAt: instant,
  dedupeKey: text,
  generatorVersion: text,
});
export type StaffingSuggestion = z.infer<typeof staffingSuggestionSchema>;

// ---------------------------------------------------------------------------
// Numbers that follow from a payload
// ---------------------------------------------------------------------------

/** The size of a reorder: "12 pairs · $1,080". */
export function reorderTotals(
  payload: Pick<ReorderPayload, "sizes" | "unitCostCents">,
): { pairs: number; costCents: number } {
  const pairs = payload.sizes.reduce((sum, { quantity }) => sum + quantity, 0);
  return { pairs, costCents: pairs * payload.unitCostCents };
}

/**
 * What a markdown does to the price and to the money: "$120 → $90", "$30 a
 * pair, $930 in total", "up to $2,790 back".
 *
 * The new price is rounded to the cent, half a cent up. Everything else is
 * worked out from that rounded price, so the figures always agree with each
 * other.
 */
export function markdownPrices(
  payload: Pick<MarkdownPayload, "percentOff" | "originalPriceCents" | "units">,
): {
  newPriceCents: number;
  givenUpPerUnitCents: number;
  givenUpTotalCents: number;
  /** What comes back if every unit sells at the new price. */
  backIfAllSellCents: number;
} {
  const { percentOff, originalPriceCents, units } = payload;
  // Whole numbers until the one division, so no fraction drifts.
  const newPriceCents = Math.round(
    (originalPriceCents * (100 - percentOff)) / 100,
  );
  const givenUpPerUnitCents = originalPriceCents - newPriceCents;
  return {
    newPriceCents,
    givenUpPerUnitCents,
    givenUpTotalCents: givenUpPerUnitCents * units,
    backIfAllSellCents: newPriceCents * units,
  };
}
