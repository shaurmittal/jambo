import "server-only";
import { unstable_rethrow } from "next/navigation";
import { readPending } from "@/features/recommendations/read-pending";
import type { StyleName } from "@/lib/domain/ask/find-style";
import { matchQuestion } from "@/lib/domain/ask/match";
import { nearestWordings, wordingsForStyles } from "@/lib/domain/ask/wordings";
import type { QuestionId } from "@/lib/domain/ask/questions";
import { answerQuestion, type AskReader } from "./answer-question";
import { commandReplies } from "./command-replies";
import { readStyleNames } from "./read-stock";
import { askSchema } from "./schema";
import type { AskResult, Reply } from "./types";

/**
 * Checks one typed question and answers it. Call it only for an owner or a
 * manager. The text goes no further than this file: it is not sent to the
 * database, not stored and not logged.
 */
export async function ask(
  text: unknown,
  reader: AskReader,
): Promise<AskResult> {
  const parsed = askSchema.safeParse({ text });
  if (!parsed.success) {
    return { ok: false, error: parsed.error.issues[0].message };
  }
  try {
    return { ok: true, reply: await replyTo(parsed.data.text, reader) };
  } catch (error) {
    // Next.js uses errors of its own, for example to send somebody to sign in.
    unstable_rethrow(error);
    // Only the code and the message, and never the question: what an owner
    // types is not ours to keep.
    const { code, message } = error as { code?: string; message?: string };
    console.error("Answering a question failed:", code, message);
    return {
      ok: false,
      error: "Jambo couldn't look that up. Try again in a minute.",
    };
  }
}

async function replyTo(text: string, reader: AskReader): Promise<Reply> {
  const styles = await readStyleNames(reader);
  const wordings = async (ids: readonly QuestionId[]) =>
    nearestWordings(ids, await readExampleStyle(reader, styles));
  const match = matchQuestion(text, styles, reader.today);
  switch (match.kind) {
    case "asked":
      return { kind: "answer", answer: await answerQuestion(match, reader) };
    case "which_style":
      return {
        kind: "cannot",
        text:
          match.styles.length === 1
            ? "That exact style isn't in your stock list. Did you mean this one?"
            : "More than one style fits that. Which one do you mean?",
        instead: wordingsForStyles(match.id, match.styles),
      };
    case "command": {
      const { questions, ...words } = commandReplies[match.about];
      return { kind: "cannot", ...words, instead: await wordings(questions) };
    }
    case "unknown":
      return {
        kind: "cannot",
        text: "Jambo can't answer that yet. Here is something you could ask instead:",
        instead: await wordings(match.nearest),
      };
  }
}

/**
 * A style to put in an example question: the one Jambo suggests to reorder,
 * because that is where the owner has something to look at, or else any.
 */
export async function readExampleStyle(
  reader: AskReader,
  styles: readonly StyleName[],
): Promise<string | null> {
  for (const one of await readPending(reader)) {
    if (one.kind === "reorder") return one.payload.style;
  }
  return styles[0]?.name ?? null;
}
