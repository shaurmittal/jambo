/**
 * What customers asked for and the store could not sell them.
 *
 * WHICH DAYS. A period is the last 7 or 30 FINISHED days, up to yesterday: the
 * same days as the Missed demand card on Today (`kpiRanges`), so both show the
 * same totals. What is written down today is counted apart, as "so far today".
 * The list of requests shows it at once.
 *
 * WHAT A REQUEST IS WORTH. The price of what was asked for. It can be unknown,
 * for something the store does not carry. An unknown amount is counted as
 * unknown and never added up as $0.
 */
import type { DemandOutcome } from "./catalog-enums.ts";
import { kpiRanges, type DailyDemand, type DayRange } from "./kpis.ts";
import { foldText } from "./stock.ts";

// ---------------------------------------------------------------------------
// What goes in
// ---------------------------------------------------------------------------

export type DemandRequest = {
  id: string;
  /** The calendar day in the store. */
  day: string;
  /** The moment, as the database writes it. */
  requestedAt: string;
  /** `null` for something the store does not carry. */
  styleId: string | null;
  styleName: string;
  /** `null` when the customer did not say. */
  size: string | null;
  outcome: DemandOutcome;
  boughtInstead: string | null;
  /** `null` when nobody knows what it would have sold for. */
  valueCents: number | null;
  /** Who wrote it down. */
  loggedBy: string;
};

/** The setting in the address, in the same words as on Today. */
export const demandPeriods = ["week", "month"] as const;
export type DemandPeriod = (typeof demandPeriods)[number];

export const demandPeriodDays = { week: 7, month: 30 } as const;

/** Anything else in the address is the week. */
export function parseDemandPeriod(param: string | null): DemandPeriod {
  return demandPeriods.find((period) => period === param) ?? "week";
}

/** The finished days a period covers. Both ends are included. */
export function demandRange(period: DemandPeriod, today: string): DayRange {
  return kpiRanges(period, today).current;
}

// ---------------------------------------------------------------------------
// Adding up
// ---------------------------------------------------------------------------

export type DemandTotals = {
  requests: number;
  /** What was asked for, at full price. `null` when no amount is known. */
  valueCents: number | null;
  /** How many requests are not in `valueCents`, because nobody knows theirs. */
  withoutValue: number;
  left: number;
  boughtOther: number;
  willWait: number;
  /** The same, for only the people who left, or who bought something else. */
  leftValueCents: number | null;
  boughtOtherValueCents: number | null;
};

/** Adds up exactly the requests it is given. Choose the days first. */
export function demandTotals(requests: readonly DemandRequest[]): DemandTotals {
  const ended = (outcome: DemandOutcome) =>
    requests.filter((request) => request.outcome === outcome);
  const left = ended("left");
  const boughtOther = ended("bought_other");
  return {
    requests: requests.length,
    valueCents: valueOf(requests),
    withoutValue: requests.filter(({ valueCents }) => valueCents === null)
      .length,
    left: left.length,
    boughtOther: boughtOther.length,
    willWait: ended("will_wait").length,
    leftValueCents: valueOf(left),
    boughtOtherValueCents: valueOf(boughtOther),
  };
}

/** No requests are worth $0. Requests without one known amount are not. */
function valueOf(requests: readonly DemandRequest[]): number | null {
  const known = requests.flatMap(({ valueCents }) => valueCents ?? []);
  if (requests.length > 0 && known.length === 0) return null;
  return known.reduce((sum, cents) => sum + cents, 0);
}

type Counted = { name: string; count: number };

export type StyleDemand = {
  /** Unique in the ranking. */
  key: string;
  styleId: string | null;
  name: string;
  totals: DemandTotals;
  /** The sizes asked for, most often first. */
  sizes: Counted[];
  /** What people took instead, most often first. */
  instead: Counted[];
};

/**
 * The styles by how often they were asked for, most first. On a tie the one
 * worth more comes first. Counting and not dollars decides the order, because
 * a count is always known. Something the store does not carry is one entry per
 * name, however it was capitalised.
 */
export function demandByStyle(
  requests: readonly DemandRequest[],
): StyleDemand[] {
  const groups = groupBy(
    requests,
    ({ styleId, styleName }) => styleId ?? `name:${foldText(styleName)}`,
  );
  return [...groups]
    .map(([key, group]) => ({
      key,
      styleId: group[0].styleId,
      name: group[0].styleName,
      totals: demandTotals(group),
      sizes: countNames(group.map(({ size }) => size)),
      instead: countNames(group.map(({ boughtInstead }) => boughtInstead)),
    }))
    .sort(
      (a, b) =>
        b.totals.requests - a.totals.requests ||
        (b.totals.valueCents ?? 0) - (a.totals.valueCents ?? 0) ||
        a.name.localeCompare(b.name),
    );
}

function countNames(names: readonly (string | null)[]): Counted[] {
  const known = names.filter((name) => name !== null);
  return [...groupBy(known, foldText).values()]
    .map((same) => ({ name: same[0], count: same.length }))
    .sort(
      (a, b) =>
        b.count - a.count ||
        // "9.5" before "10".
        a.name.localeCompare(b.name, "en", { numeric: true }),
    );
}

/** `Map.groupBy` does this, but an iPad from before 2024 does not have it. */
function groupBy<Item>(items: readonly Item[], keyOf: (item: Item) => string) {
  const groups = new Map<string, Item[]>();
  for (const item of items) {
    const key = keyOf(item);
    const group = groups.get(key);
    if (group) group.push(item);
    else groups.set(key, [item]);
  }
  return groups;
}

export type DemandView = {
  range: DayRange;
  totals: DemandTotals;
  /** Written down today. In no other number of this view. */
  today: DemandTotals;
  /** Only the finished days, so they add up to `totals`. */
  styles: StyleDemand[];
  /** The period and today, newest first. */
  list: DemandRequest[];
};

/** Everything the page shows for a period. `requests` may hold more days. */
export function buildDemandView(
  requests: readonly DemandRequest[],
  period: DemandPeriod,
  today: string,
): DemandView {
  const range = demandRange(period, today);
  const finished = requests.filter(
    ({ day }) => day >= range.from && day <= range.to,
  );
  const fromToday = requests.filter(({ day }) => day === today);
  return {
    range,
    totals: demandTotals(finished),
    today: demandTotals(fromToday),
    styles: demandByStyle(finished),
    list: [...finished, ...fromToday].sort(
      (a, b) =>
        Date.parse(b.requestedAt) - Date.parse(a.requestedAt) ||
        a.id.localeCompare(b.id),
    ),
  };
}

// ---------------------------------------------------------------------------
// Logging a request
// ---------------------------------------------------------------------------

/**
 * The style somebody means by what they typed, or `null`. Only a whole name
 * counts, so "Samba" never becomes a certain shoe by a guess of ours.
 */
export function findStyle<Style extends { name: string }>(
  styles: readonly Style[],
  typed: string,
): Style | null {
  const wanted = foldText(typed);
  return styles.find(({ name }) => foldText(name) === wanted) ?? null;
}

/**
 * The requests of each finished day, for the Missed demand card on Today. They
 * are counted from the same requests as the Missed demand page, and apart from
 * the sales, so a day whose sales have not come in yet still counts and both
 * pages agree. It reaches back as far as the requests are read: a month.
 *
 * `salesDays` are the days with sales on record. One of those without a request
 * is a real zero. A day with neither is left out, because nobody recorded it.
 */
export function demandByDay(
  requests: readonly DemandRequest[],
  today: string,
  salesDays: readonly string[],
): DailyDemand[] {
  const { from, to } = demandRange("month", today);
  const byDay = groupBy(requests, ({ day }) => day);
  return [...new Set([...salesDays, ...byDay.keys()])]
    .filter((day) => day >= from && day <= to)
    .sort()
    .map((day) => {
      const totals = demandTotals(byDay.get(day) ?? []);
      return {
        day,
        missedCents: totals.valueCents,
        requests: totals.requests,
        withoutPrice: totals.withoutValue,
      };
    });
}
