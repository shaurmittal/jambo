/**
 * What the decision buttons may send. The dialogs check with these while
 * somebody types, and the Server Actions check again, because anybody can send
 * a request without using a dialog.
 */
import { z } from "zod";
import { skipReasons } from "@/lib/domain/recommendation-enums";

/** The same limit as the database's. */
export const SKIP_NOTE_MAX_LENGTH = 200;

const recommendationId = z.uuid("Jambo can't tell which suggestion this is.");
const CHOOSE_ONE = "Choose a suggestion.";

/**
 * The payload stays unchecked here: what it must look like depends on the kind,
 * and only the saved recommendation says which kind it is.
 */
export const approveSchema = z.object(
  { recommendationId, payload: z.unknown().optional() },
  CHOOSE_ONE,
);

export const skipSchema = z
  .object(
    {
      recommendationId,
      reason: z.enum(skipReasons, "Choose one of the reasons.").optional(),
      note: z
        .string("Write the reason as text.")
        .trim()
        .max(
          SKIP_NOTE_MAX_LENGTH,
          `Keep the reason under ${SKIP_NOTE_MAX_LENGTH} letters.`,
        )
        .optional(),
    },
    CHOOSE_ONE,
  )
  // The note belongs to "Other". One typed before another reason was picked is
  // not what the owner meant to say.
  .transform(({ note, ...rest }) => ({
    ...rest,
    note: rest.reason === "other" && note ? note : undefined,
  }));

export const undoSchema = z.object({ recommendationId }, CHOOSE_ONE);
