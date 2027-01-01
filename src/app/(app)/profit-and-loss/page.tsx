import type { Metadata } from "next";
import { Suspense } from "react";
import { OwnersOnly } from "@/features/pages/owners-only";
import { PageSkeleton } from "@/features/pages/page-skeleton";
import { PROFIT_TITLE, ProfitPage } from "@/features/profit/profit-page";
import { getProfit } from "@/features/profit/queries";

export const metadata: Metadata = { title: PROFIT_TITLE };

export default function Page() {
  return (
    <Suspense fallback={<PageSkeleton page={PROFIT_TITLE} />}>
      <Profit />
    </Suspense>
  );
}

/** Who is asking is only known per visit. */
async function Profit() {
  const result = await getProfit();
  switch (result.kind) {
    case "no_store":
      return null;
    case "not_allowed":
      return (
        <OwnersOnly
          title={PROFIT_TITLE}
          holds="what the store earns and spends"
        />
      );
    case "profit":
      return <ProfitPage {...result} />;
  }
}
