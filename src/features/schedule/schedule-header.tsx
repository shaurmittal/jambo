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

/**
 * The week picker with the buttons. On a wide screen the two are part of the
 * header's one line, with the status chip between them. On a narrower one they
 * are a line of their own under the title, and on a phone the buttons go below
 * the week.
 */
export function ScheduleToolbar({ children }: { children: ReactNode }) {
  return (
    <div className="flex flex-wrap items-center gap-x-6 gap-y-3 max-lg:order-last max-lg:w-full lg:contents">
      {children}
    </div>
  );
}

/** The buttons for the whole week, on the right. */
export function ScheduleActions({ children }: { children: ReactNode }) {
  return (
    <div className="flex flex-wrap items-center gap-2 md:ml-auto lg:order-last">
      {children}
    </div>
  );
}
