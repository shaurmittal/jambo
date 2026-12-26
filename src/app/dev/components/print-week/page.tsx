import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { Suspense } from "react";
import { PrintWeek } from "@/features/schedule/print-week";
import { PrintStoreLine } from "@/features/shell/print-store-line";
import { madeUpWeek } from "./made-up-week";

export const metadata: Metadata = { title: "Printed week" };

type SearchParams = PageProps<"/dev/components/print-week">["searchParams"];

/**
 * The printed week with a made-up team of any size, to see how many people fit
 * on one page: `/dev/components/print-week?people=12`. Development only. The
 * week itself only shows in the browser's print preview.
 */
export default function PrintWeekPage({
  searchParams,
}: PageProps<"/dev/components/print-week">) {
  if (process.env.NODE_ENV !== "development") {
    notFound();
  }

  return (
    <main className="p-8 print:p-px">
      <p className="print:hidden">
        Print this page to see the week on paper. Add ?people=20 to the address
        for a bigger team.
      </p>
      <Suspense>
        <Example searchParams={searchParams} />
      </Suspense>
    </main>
  );
}

async function Example({ searchParams }: { searchParams: SearchParams }) {
  const people = Number((await searchParams).people ?? 12);
  return (
    <>
      <PrintStoreLine store={{ name: "Northside Shoes", isDemo: true }} />
      <PrintWeek {...madeUpWeek(Number.isInteger(people) ? people : 12)} />
    </>
  );
}
