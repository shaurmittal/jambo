import type { Verdict } from "@/lib/domain/profit";
import { cn } from "@/lib/utils";
import { verdictWords } from "./profit-words";

/**
 * How much a number changed, and whether that is good: "+$120 (+4%) worse".
 * The word says it, and the color only repeats it.
 */
export function ChangeNote({
  text,
  verdict,
}: {
  text: string;
  verdict: Verdict | null;
}) {
  const word = verdictWords(verdict);
  return (
    <span className="inline-flex flex-wrap gap-x-1.5 tabular-nums">
      <span>{text}</span>
      {word && (
        <span
          className={cn(
            "font-medium",
            verdict === "better" ? "text-success" : "text-danger",
          )}
        >
          {word}
        </span>
      )}
    </span>
  );
}
