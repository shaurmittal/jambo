import { BearMark } from "@/components/bear-mark";
import { Button } from "@/components/ui/button";
import { AnswerCard } from "./answer-card";
import { QuestionChips } from "./question-chips";
import type { AskResult } from "./types";

export type Turn = {
  id: number;
  question: string;
  /** `null` while Jambo is looking. */
  result: AskResult | null;
};

type ConversationProps = {
  turns: readonly Turn[];
  onAsk: (question: string) => void;
  onRetry: (turn: Turn) => void;
};

/**
 * The questions and answers so far. It is a log: a screen reader reads out what
 * is added at the end, without the keyboard moving there.
 */
export function Conversation({ turns, onAsk, onRetry }: ConversationProps) {
  return (
    <div role="log" aria-label="Your questions and Jambo's answers">
      <ol className="flex flex-col gap-8">
        {turns.map((turn) => (
          <li
            key={turn.id}
            id={`turn-${turn.id}`}
            className="flex scroll-mt-20 flex-col gap-4"
          >
            <p className="max-w-[85%] self-end rounded-card border bg-surface-inset px-4 py-2.5 wrap-break-word whitespace-pre-wrap">
              <span className="sr-only">You asked: </span>
              {turn.question}
            </p>
            <div className="flex items-start gap-3">
              <BearMark size={28} className="mt-3 max-sm:hidden" />
              <div className="min-w-0 flex-1 rounded-card border bg-surface p-5 shadow-card">
                <span className="sr-only">Jambo: </span>
                <TurnResult turn={turn} onAsk={onAsk} onRetry={onRetry} />
              </div>
            </div>
          </li>
        ))}
      </ol>
    </div>
  );
}

function TurnResult({
  turn,
  onAsk,
  onRetry,
}: Omit<ConversationProps, "turns"> & { turn: Turn }) {
  const { result } = turn;
  if (result === null) {
    return <p className="text-ink-muted">Looking at your numbers…</p>;
  }
  if (!result.ok) {
    return (
      <div className="flex flex-col items-start gap-3">
        <p>{result.error}</p>
        <Button variant="secondary" size="sm" onClick={() => onRetry(turn)}>
          Ask again
        </Button>
      </div>
    );
  }
  const { reply } = result;
  if (reply.kind === "answer") return <AnswerCard answer={reply.answer} />;
  return (
    <div className="flex flex-col gap-4">
      <p>{reply.text}</p>
      <QuestionChips
        aria-label="Questions to ask instead"
        questions={reply.instead}
        onAsk={onAsk}
      />
    </div>
  );
}
