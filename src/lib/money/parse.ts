/**
 * Between an amount a person types, such as an hourly rate, and the whole cents
 * that are saved.
 *
 * The cents are read from the digits themselves and never by multiplying a
 * typed amount by 100. A computer cannot hold 1.15 exactly, and 1.15 * 100
 * comes out as 114.99999999999999.
 */

/**
 * The database has no upper limit. This one is here to catch a forgotten
 * decimal point: 2150 instead of 21.50.
 */
export const MAX_HOURLY_RATE_CENTS = 200_00;

export type ParsedRate =
  | { ok: true; cents: number }
  | { ok: false; reason: "missing" | "negative" | "unclear" | "too_high" };

/** A minus sign on either side of the currency sign: "-$5" and "$-5". */
const SIGN_AND_CURRENCY = /^([-−]?)\s*(?:(?:CA)?\$)?\s*([-−]?)\s*/;

/**
 * Reads "21", "21.5", "21.50" and "$21.50". "CA$21.50" works too, because that
 * is how Jambo itself writes Canadian dollars.
 *
 * A comma in front of one or two digits is a decimal comma, as French Canada
 * writes it: "21,50" is 21.50. In front of three digits it could also mean
 * thousands, so "1,250" is refused as unclear and never guessed at.
 */
export function parseHourlyRate(text: string): ParsedRate {
  return parseAmount(text, MAX_HOURLY_RATE_CENTS);
}

/** The same for any amount. More than `maxCents` is refused as too high. */
export function parseAmount(text: string, maxCents: number): ParsedRate {
  const typed = text.trim();
  const [before, minus, otherMinus] = SIGN_AND_CURRENCY.exec(typed) ?? [""];
  const amount = typed.slice(before.length);
  const isNegative = Boolean(minus || otherMinus);
  if (amount === "" && !isNegative) return { ok: false, reason: "missing" };

  const match = /^(\d+)(?:[.,](\d{0,2}))?$/.exec(amount);
  if (!match) return { ok: false, reason: "unclear" };
  if (isNegative) return { ok: false, reason: "negative" };

  const [, dollars, decimals = ""] = match;
  const cents = Number(dollars + decimals.padEnd(2, "0"));
  return cents > maxCents
    ? { ok: false, reason: "too_high" }
    : { ok: true, cents };
}

/** A saved rate as the form shows it, without a currency: 2150 is "21.50". */
export function formatRateInput(cents: number): string {
  if (!Number.isSafeInteger(cents) || cents < 0) {
    throw new Error(`Not a rate in cents: ${cents}`);
  }
  const digits = String(cents).padStart(3, "0");
  return `${digits.slice(0, -2)}.${digits.slice(-2)}`;
}
