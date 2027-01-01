import { SparklesIcon } from "lucide-react";
import { cn } from "@/lib/utils";

type QuestionChipsProps = {
  questions: readonly string[];
  /** Asks it at once. */
  onAsk: (question: string) => void;
  /** They stay where the keyboard is, and do nothing. */
  isDisabled?: boolean;
  /** What these are, for screen readers. */
  "aria-label": string;
  className?: string;
};

/** Questions as buttons. Pressing one asks it, with nothing to type. */
export function QuestionChips({
  questions,
  onAsk,
  isDisabled = false,
  "aria-label": label,
  className,
}: QuestionChipsProps) {
  return (
    <ul
      aria-label={label}
      className={cn("flex flex-wrap gap-x-3 gap-y-2.5", className)}
    >
      {questions.map((question) => (
        <li key={question} className="max-w-full">
          <button
            type="button"
            aria-disabled={isDisabled || undefined}
            onClick={() => {
              if (!isDisabled) onAsk(question);
            }}
            className="inline-flex min-h-10 max-w-full items-center gap-2.5 rounded-full border bg-surface px-4 py-2 text-left text-body text-ink shadow-card transition-colors duration-150 ease-out hover:bg-surface-inset aria-disabled:cursor-default aria-disabled:bg-surface-inset aria-disabled:text-ink-muted aria-disabled:shadow-none"
          >
            <SparklesIcon aria-hidden className="size-4 shrink-0 text-brand" />
            <span className="min-w-0 wrap-break-word">{question}</span>
          </button>
        </li>
      ))}
    </ul>
  );
}
