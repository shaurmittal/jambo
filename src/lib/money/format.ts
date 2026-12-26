/**
 * Turning money and percentages into the text people read.
 *
 * Money is always a whole number of cents, because a computer cannot hold most
 * amounts such as 0.10 exactly, and the small errors add up. Dollars only exist
 * here, on the way to the screen.
 *
 * The currency is always passed in, as a code such as "USD" or "CAD".
 *
 * In the "en-US" style used here, Canadian dollars read "CA$4,820", so they
 * cannot be mistaken for US dollars. A store in Canada may prefer a plain "$"
 * for its own money. That is `currencyDisplay: "narrowSymbol"` in
 * `moneyFormatter`, and it would make the two currencies look the same.
 */

// Building a formatter is slow and a page formats many amounts, so each kind is
// built once and kept.
const moneyFormatters = new Map<string, Intl.NumberFormat>();

function moneyFormatter(
  currency: string,
  minDecimals: number,
  maxDecimals: number,
): Intl.NumberFormat {
  const key = `${currency} ${minDecimals} ${maxDecimals}`;
  let formatter = moneyFormatters.get(key);
  if (!formatter) {
    // Something that cannot be a currency code throws here.
    formatter = new Intl.NumberFormat("en-US", {
      style: "currency",
      currency,
      minimumFractionDigits: minDecimals,
      maximumFractionDigits: maxDecimals,
      signDisplay: "negative", // Never write "-$0".
    });
    moneyFormatters.set(key, formatter);
  }
  return formatter;
}

function assertWholeCents(cents: number): void {
  if (!Number.isSafeInteger(cents)) {
    throw new Error(`Not a whole number of cents: ${cents}`);
  }
}

/**
 * An amount of money.
 *
 * - `cents: "auto"` (the default) is for reading at a glance. From $100 up it
 *   rounds to the dollar ("$4,820"). Below that it shows cents only when there
 *   are some ("$72", "$16.50").
 * - `cents: "always"` is for amounts that must match another record to the cent,
 *   such as labor cost against payroll ("$504.00").
 */
export function formatMoney(
  cents: number,
  currency: string,
  options: { cents?: "auto" | "always" } = {},
): string {
  assertWholeCents(cents);
  const hideCents =
    options.cents !== "always" &&
    (Math.abs(cents) >= 100_00 || cents % 100 === 0);
  const decimals = hideCents ? 0 : 2;
  return moneyFormatter(currency, decimals, decimals).format(cents / 100);
}

/**
 * The short form for KPI cards and the forecast row: "$9.3k". Below $1,000 it
 * is whole dollars: "$950".
 */
export function formatMoneyCompact(cents: number, currency: string): string {
  assertWholeCents(cents);
  // Round the size of the amount and put the sign back after, so that -$9,350
  // and $9,350 round to the same number.
  const sign = cents < 0 ? -1 : 1;
  const size = Math.abs(cents);

  const dollars = Math.round(size / 100);
  if (dollars < 1000) {
    return moneyFormatter(currency, 0, 0).format(sign * dollars);
  }
  // Round to a tenth of a thousand (that is $100, or 10,000 cents) while this
  // is still a count of cents. 9.35 has no exact form in a computer, so
  // rounding it after dividing could go either way.
  const thousands = Math.round(size / 100_00) / 10;
  return `${moneyFormatter(currency, 0, 1).format(sign * thousands)}k`;
}

const percentFormatters = new Map<number, Intl.NumberFormat>();

/**
 * A percentage with at most `digits` decimals: 6.8356 is "6.8%" and 14 is
 * "14%". The value is already a percentage, so pass 14 for 14%, not 0.14.
 */
export function formatPercent(value: number, digits = 1): string {
  // Dividing by zero gives Infinity or NaN. The caller has to decide what to
  // say when there is nothing to compare with, such as a forecast of $0.
  if (!Number.isFinite(value)) throw new Error(`Not a percentage: ${value}`);
  let formatter = percentFormatters.get(digits);
  if (!formatter) {
    formatter = new Intl.NumberFormat("en-US", {
      maximumFractionDigits: digits,
      signDisplay: "negative", // Never write "-0%".
    });
    percentFormatters.set(digits, formatter);
  }
  return `${formatter.format(value)}%`;
}
