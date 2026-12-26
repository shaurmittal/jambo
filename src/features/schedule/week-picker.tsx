import { ChevronLeftIcon, ChevronRightIcon } from "lucide-react";
import Link from "next/link";
import { buttonVariants } from "@/components/ui/button";
import { nextWeek, previousWeek } from "@/lib/domain/week-param";
import { formatWeekRange, formatWeekRangeLong } from "@/lib/time/format";
import { cn } from "@/lib/utils";

/**
 * Moves between weeks. These are links and not buttons, because the week is in
 * the address: each one can be opened in a new tab, and Back works.
 */
export function WeekPicker({ weekStart }: { weekStart: string }) {
  // `cn` settles which of the button's two border colors wins.
  const arrow = cn(buttonVariants({ variant: "secondary", size: "icon" }));
  return (
    <nav
      aria-label="Week"
      // On narrow screens the status chip stays beside the title and this goes
      // on a line of its own.
      className="flex flex-wrap items-center gap-2 max-lg:order-last max-lg:w-full"
    >
      <Link
        href={`/schedule?week=${previousWeek(weekStart)}`}
        aria-label="Previous week"
        className={arrow}
      >
        <ChevronLeftIcon aria-hidden />
      </Link>
      <p className="min-w-32 text-center text-title text-ink tabular-nums">
        <span aria-hidden>{formatWeekRange(weekStart)}</span>
        <span className="sr-only">{formatWeekRangeLong(weekStart)}</span>
      </p>
      <Link
        href={`/schedule?week=${nextWeek(weekStart)}`}
        aria-label="Next week"
        className={arrow}
      >
        <ChevronRightIcon aria-hidden />
      </Link>
      <Link
        href="/schedule"
        className={cn(buttonVariants({ variant: "secondary" }))}
      >
        This week
      </Link>
    </nav>
  );
}
