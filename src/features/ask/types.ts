import type { Answer } from "@/lib/domain/ask/answers/answer";

/** What Jambo says back. */
export type Reply =
  | { kind: "answer"; answer: Answer }
  /** No question was close enough, or it is not clear which style. */
  | {
      kind: "cannot";
      text: string;
      /** Questions to ask instead, as buttons. */
      instead: string[];
      /** Where to do what Jambo does not do from here. */
      link?: { href: string; label: string };
    };

export type AskInput = { text: string };
export type AskResult =
  { ok: true; reply: Reply } | { ok: false; error: string };
