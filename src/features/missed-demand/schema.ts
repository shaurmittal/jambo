/**
 * What "Log a request" may send. The form and the Server Action check with the
 * same rules, and every rule has a sentence of its own.
 *
 * The form sends what was typed. What the request is worth and who wrote it down
 * are decided on the server and are not in here.
 */
import { z } from "zod";
import { demandOutcomes } from "@/lib/domain/catalog-enums";
import { parseAmount, type ParsedRate } from "@/lib/money/parse";

// The same limits as the database's.
export const STYLE_MAX_LENGTH = 120;
export const SIZE_MAX_LENGTH = 20;
/** Far more than a pair of shoes. It is here to catch a forgotten decimal point. */
export const MAX_AMOUNT_CENTS = 5_000_00;

const amountMessages: Record<
  Extract<ParsedRate, { ok: false }>["reason"],
  string
> = {
  missing: "Type an amount, such as 120, or leave it empty.",
  negative: "A price can't be below zero.",
  unclear: "Type the price as an amount, such as 120 or 89.50.",
  too_high: `Type a price of ${MAX_AMOUNT_CENTS / 100} or less.`,
};

/** Text such as "89.50" goes in and 8950 comes out. Empty is "not known". */
const amountCents = z
  .string("Type the price as an amount.")
  .trim()
  .transform((text, context): number | null => {
    if (text === "") return null;
    const parsed = parseAmount(text, MAX_AMOUNT_CENTS);
    if (parsed.ok && parsed.cents > 0) return parsed.cents;
    context.addIssue({
      code: "custom",
      message: parsed.ok
        ? "Leave the price empty if you don't know it."
        : amountMessages[parsed.reason],
    });
    return z.NEVER;
  });

const CHOOSE_OUTCOME = "Choose what happened.";

/** `null` is the form before one of the three is picked. It cannot be sent. */
const outcome = z
  .enum(demandOutcomes, CHOOSE_OUTCOME)
  .nullable()
  .transform((picked, context) => {
    if (picked !== null) return picked;
    context.addIssue({ code: "custom", message: CHOOSE_OUTCOME });
    return z.NEVER;
  });

export const requestFormSchema = z.object(
  {
    asked: z
      .string("Write what they asked for.")
      .trim()
      .min(1, "Write what they asked for.")
      .max(STYLE_MAX_LENGTH, `Keep it under ${STYLE_MAX_LENGTH} letters.`),
    size: z
      .string("Write the size as text.")
      .trim()
      .max(SIZE_MAX_LENGTH, `Keep the size under ${SIZE_MAX_LENGTH} letters.`),
    outcome,
    boughtInstead: z
      .string("Write what they took as text.")
      .trim()
      .max(STYLE_MAX_LENGTH, `Keep it under ${STYLE_MAX_LENGTH} letters.`),
    amount: amountCents,
  },
  "Fill in the request.",
);

export const logRequestSchema = requestFormSchema
  .extend({
    /** The browser makes it up, so a second press cannot count it twice. */
    requestId: z.uuid("Jambo can't tell which request this is."),
    /** The style from the catalogue, or `null` for something else. */
    styleId: z.uuid("Jambo can't tell which style this is.").nullable(),
  })
  .transform(({ size, outcome, boughtInstead, ...rest }) => ({
    ...rest,
    size: size || null,
    outcome,
    // Typed before another answer was picked, it is not what they meant to say.
    boughtInstead: (outcome === "bought_other" && boughtInstead) || null,
  }));

export type RequestFormInput = z.input<typeof requestFormSchema>;
export type LogRequestInput = z.input<typeof logRequestSchema>;

export type LogRequestResult =
  { ok: true; id: string } | { ok: false; error: string };
