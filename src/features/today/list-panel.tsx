import type { ReactNode } from "react";
import { Card } from "@/components/ui/card";

/** A card with a small heading and a list of lines. */
export function ListPanel({
  id,
  title,
  children,
}: {
  id: string;
  title: string;
  children: ReactNode;
}) {
  return (
    <Card className="gap-4" role="region" aria-labelledby={id}>
      <h2 id={id} className="px-(--card-spacing) section-label">
        {title}
      </h2>
      <ul className="flex flex-col gap-3.5 px-(--card-spacing)">{children}</ul>
    </Card>
  );
}

type ListRowProps = {
  /** The bold first words. */
  lead?: string | null;
  children: ReactNode;
  /** Something short at the end of the line, such as a time. */
  aside?: ReactNode;
};

export function ListRow({ lead, children, aside }: ListRowProps) {
  return (
    <li className="flex items-baseline justify-between gap-4">
      <p className="min-w-0">
        {lead && <strong className="font-semibold">{lead} </strong>}
        {children}
      </p>
      {aside && (
        <span className="shrink-0 text-small text-ink-subtle">{aside}</span>
      )}
    </li>
  );
}

/** A line about the panel itself: it is empty, or it could not be read. */
export function ListNote({ children }: { children: ReactNode }) {
  return <li className="text-ink-muted">{children}</li>;
}
