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
 * The week picker with the buttons, on a line of their own under the title and
 * the status chip. All of it does not fit on one line next to the longest chip
 * ("Posted · 1 unposted change"), and the page would jump whenever an edit
 * makes the chip longer. Where the line is too narrow, the buttons go below the
 * week.
 */
export function ScheduleToolbar({ children }: { children: ReactNode }) {
  return (
    <div className="order-last flex w-full flex-wrap items-center gap-x-6 gap-y-3">
      {children}
    </div>
  );
}

/**
 * The buttons for the whole week, on the right where they fit next to the week
 * picker. On a phone they fill the width.
 */
export function ScheduleActions({ children }: { children: ReactNode }) {
  return (
    <div className="flex flex-wrap items-center gap-2 max-md:w-full xl:ml-auto max-md:[&>button]:grow">
      {children}
    </div>
  );
}
