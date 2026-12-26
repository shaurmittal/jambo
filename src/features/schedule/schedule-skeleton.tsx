import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";
import { ScheduleHeader, ScheduleToolbar } from "./schedule-header";

const fiveCards = [
  "lg:col-span-3",
  "lg:col-span-4",
  "col-span-2 lg:col-span-5",
  "lg:col-span-6",
  "lg:col-span-6",
];

/**
 * Holds the page's shape while the week loads, so nothing jumps when it
 * arrives. The cards and rows are as tall as the real ones.
 */
export function ScheduleSkeleton() {
  return (
    <div role="status" className="flex flex-col gap-6">
      <ScheduleHeader>
        <span className="sr-only">Loading the schedule…</span>
        <ScheduleToolbar>
          <Bar className="h-10 w-85 max-w-full" />
          {/* The buttons take two lines on a phone. */}
          <Bar className="h-22 w-full md:h-10 md:w-113 lg:w-126 xl:ml-auto" />
        </ScheduleToolbar>
      </ScheduleHeader>

      {/* On a phone the days come first and the cards last, as on the page. */}
      <Bar className="h-23 bg-surface md:hidden" />

      <div className="grid grid-cols-2 gap-3 max-md:order-last md:gap-4 lg:grid-cols-12 xl:grid-cols-[0.95fr_1.5fr_1.6fr_0.9fr_0.85fr]">
        {fiveCards.map((span, index) => (
          <Card
            key={index}
            size="sm"
            className={cn(
              "h-25 justify-center gap-3 px-4 py-3.5 lg:h-33 lg:px-5 xl:col-span-1",
              span,
            )}
          >
            <Bar className="h-3 w-16" />
            <Bar className="h-6 w-20" />
          </Card>
        ))}
      </div>

      <Card className="gap-0 py-0">
        {Array.from({ length: 8 }, (_, index) => (
          <div
            key={index}
            className="flex h-20 items-center gap-6 border-b px-4 last:border-b-0"
          >
            <Bar className="h-8 w-28" />
            <Bar className="h-8 min-w-0 flex-1" />
          </div>
        ))}
      </Card>
    </div>
  );
}

function Bar({ className }: { className: string }) {
  return (
    <span
      aria-hidden
      className={cn("block rounded-control bg-surface-inset", className)}
    />
  );
}
