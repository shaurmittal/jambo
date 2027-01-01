import type { Metadata } from "next";
import { Suspense } from "react";
import { getToday } from "@/features/today/queries";
import { TodayForStaff, TodayPage } from "@/features/today/today-page";
import { TodaySkeleton } from "@/features/today/today-skeleton";

export const metadata: Metadata = { title: "Today" };

type SearchParams = PageProps<"/today">["searchParams"];

export default function Page({ searchParams }: PageProps<"/today">) {
  return (
    <Suspense fallback={<TodaySkeleton />}>
      <Today searchParams={searchParams} />
    </Suspense>
  );
}

/** The period is in the address, and who is asking is only known per visit. */
async function Today({ searchParams }: { searchParams: SearchParams }) {
  const result = await getToday((await searchParams).period);
  switch (result.kind) {
    case "no_store":
      return null;
    case "not_allowed":
      return <TodayForStaff greeting={result.greeting} />;
    case "today":
      return <TodayPage {...result} />;
  }
}
