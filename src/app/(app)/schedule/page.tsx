import type { Metadata } from "next";
import { redirect } from "next/navigation";
import { Suspense } from "react";
import { getScheduleWeek } from "@/features/schedule/queries";
import { ScheduleBoard } from "@/features/schedule/schedule-board";
import { ScheduleSkeleton } from "@/features/schedule/schedule-skeleton";

export const metadata: Metadata = { title: "Schedule" };

type SearchParams = PageProps<"/schedule">["searchParams"];

export default function SchedulePage({ searchParams }: PageProps<"/schedule">) {
  return (
    <Suspense fallback={<ScheduleSkeleton />}>
      <Week searchParams={searchParams} />
    </Suspense>
  );
}

/** Which week is in the address, and who is asking, are only known per visit. */
async function Week({ searchParams }: { searchParams: SearchParams }) {
  const result = await getScheduleWeek((await searchParams).week);
  if (result.kind === "no_store") return null;
  if (result.kind === "redirect") {
    redirect(
      result.weekStart ? `/schedule?week=${result.weekStart}` : "/schedule",
    );
  }

  const { currency, canManage, input, teamTimeOff, suggestions } = result;
  return (
    <ScheduleBoard
      // A new board for each week, so that nothing chosen in one week (such as
      // the day on a phone) is carried into the next.
      key={input.weekStart}
      currency={currency}
      canManage={canManage}
      input={input}
      teamTimeOff={teamTimeOff}
      suggestions={suggestions}
    />
  );
}
