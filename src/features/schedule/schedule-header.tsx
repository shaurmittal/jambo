import type { ReactNode } from "react";

/**
 * The top line of the page. The title is the same for everyone and shows at
 * once. The rest of the line arrives with the week.
 */
export function ScheduleHeader({ children }: { children: ReactNode }) {
  return (
    <header className="flex flex-wrap items-center gap-x-6 gap-y-3">
      <h1 className="text-greeting text-ink">Schedule</h1>
      {children}
    </header>
  );
}
