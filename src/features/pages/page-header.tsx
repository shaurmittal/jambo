import type { ReactNode } from "react";

type PageHeaderProps = {
  title: string;
  /** One plain sentence on what the page answers. */
  description: ReactNode;
  /** The page's one control, such as a period or a button. */
  children?: ReactNode;
};

/** The top of every page but Today and Schedule, which have their own. */
export function PageHeader({ title, description, children }: PageHeaderProps) {
  return (
    <header className="flex flex-wrap items-start justify-between gap-x-6 gap-y-4">
      <div className="min-w-0">
        <h1 className="text-greeting text-ink">{title}</h1>
        <p className="mt-1 max-w-2xl text-body text-ink-muted">{description}</p>
      </div>
      {children}
    </header>
  );
}
