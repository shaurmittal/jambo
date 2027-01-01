import { z } from "zod";

/** Long enough for any one question, and short enough to stop a pasted page. */
export const MAX_QUESTION_LENGTH = 500;

export const askSchema = z.object({
  text: z
    .string()
    .trim()
    .min(1, "Type a question first.")
    .max(
      MAX_QUESTION_LENGTH,
      "That's too long for Jambo. Ask one thing, in a sentence.",
    ),
});
