import { ArrowRightIcon } from "lucide-react";
import Link from "next/link";
import type { Answer } from "@/lib/domain/ask/answers/answer";
import { cn } from "@/lib/utils";

const linkLook =
  "inline-flex items-center gap-1.5 font-medium text-brand underline-offset-4 hover:underline";

/** More numbers than this go in two columns, where there is room. */
const ONE_COLUMN = 6;

/** What Jambo says, the numbers behind it, and where to see them. */
export function AnswerCard({ answer }: { answer: Answer }) {
  const { text, numbers, unknown, source, link, suggestion } = answer;
  return (
    <div className="flex flex-col gap-4">
      <p>{text}</p>
      {numbers.length > 0 && (
        <dl
          className={cn(
            "grid gap-x-8 rounded-panel border bg-surface-inset px-4 py-1",
            numbers.length > ONE_COLUMN && "sm:grid-cols-2",
          )}
        >
          {numbers.map(({ label, value }) => (
            <div
              key={label}
              className="flex items-baseline justify-between gap-4 py-2"
            >
              <dt className="min-w-0 wrap-break-word text-ink-muted">
                {label}
              </dt>
              <dd className="max-w-[65%] text-right font-medium wrap-break-word tabular-nums">
                {value}
              </dd>
            </div>
          ))}
        </dl>
      )}
      {suggestion && (
        <p>
          Waiting for your decision:{" "}
          <Link href={suggestion.href} className={linkLook}>
            {suggestion.title}
          </Link>
        </p>
      )}
      <div className="flex flex-col gap-1 text-small text-ink-muted">
        {unknown && <p>{unknown}</p>}
        <p>{source}</p>
      </div>
      <PageLink {...link} />
    </div>
  );
}

/** To the page an answer is about. */
export function PageLink({ href, label }: Answer["link"]) {
  return (
    <Link href={href} className={cn(linkLook, "w-fit")}>
      {label}
      <ArrowRightIcon aria-hidden className="size-4" />
    </Link>
  );
}
