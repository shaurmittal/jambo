import { useId, type ReactNode } from "react";

/** One part of the style sheet: a small heading and what belongs to it. */
export function StyleSection({
  title,
  children,
}: {
  title: string;
  children: ReactNode;
}) {
  const id = useId();
  return (
    <section aria-labelledby={id} className="flex flex-col gap-2.5">
      <h3 id={id} className="section-label">
        {title}
      </h3>
      {children}
    </section>
  );
}
