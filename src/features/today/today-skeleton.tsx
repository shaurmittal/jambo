import { Card } from "@/components/ui/card";
import { cn } from "@/lib/utils";
import { HeaderFrame, HeaderTools } from "./today-header";
import { RecommendationsFrame } from "./recommendations-section";

/**
 * Holds the page's shape while it loads, so nothing jumps when it arrives. The
 * boxes are as tall as the real ones.
 */
export function TodaySkeleton() {
  return (
    <div role="status" className="flex flex-col gap-6">
      <span className="sr-only">Loading today…</span>
      <HeaderFrame>
        <div className="flex flex-col gap-1">
          <Bar className="my-1 h-7.5 w-72 max-w-full" />
          <Bar className="my-1 h-3.5 w-96 max-w-full" />
          {/* On a phone that line is two lines. */}
          <Bar className="my-1 h-3.5 w-24 sm:hidden" />
        </div>
        <HeaderTools>
          <Bar className="h-14 w-48" />
          <Bar className="h-10 w-58" />
          <Bar className="h-10 w-27" />
        </HeaderTools>
      </HeaderFrame>
      <div className="grid grid-cols-2 gap-3 md:gap-4 xl:grid-cols-4">
        {[1, 2, 3, 4].map((card) => (
          <Card
            key={card}
            size="sm"
            className="h-32.5 gap-3 max-md:p-4 md:px-5"
          >
            <Bar className="h-3 w-24" />
            <Bar className="h-8 w-28 max-w-full" />
          </Card>
        ))}
      </div>
      <RecommendationsFrame count={null}>
        <div className="grid gap-4 lg:grid-cols-2 xl:grid-cols-3">
          {[1, 2, 3].map((card) => (
            <Card key={card} size="sm" className="h-150 px-5 lg:h-154">
              <Bar className="h-6 w-full" />
              <Bar className="h-64 w-full" />
              <Bar className="h-5 w-3/4" />
              <Bar className="h-16 w-full" />
              <Bar className="mt-auto h-10 w-full" />
            </Card>
          ))}
        </div>
      </RecommendationsFrame>
      <div className="grid gap-4 lg:grid-cols-2">
        <Card className="h-74 lg:h-60" />
        <Card className="h-74 lg:h-60" />
      </div>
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
