import type { ReactNode } from "react";

/** One titled block of the components page. */
export function Section({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  return (
    <section className="flex flex-col gap-4">
      <h2 className="text-title">{title}</h2>
      {children}
    </section>
  );
}

/** A row of examples, with an optional label in front. */
export function Row({
  label,
  children,
}: {
  label?: string;
  children: ReactNode;
}) {
  return (
    <div className="flex flex-wrap items-center gap-3">
      {label && <span className="w-24 section-label">{label}</span>}
      {children}
    </div>
  );
}
