import type { Metadata } from "next";
import { Suspense } from "react";
import { DemandPage } from "@/features/missed-demand/demand-page";
import { getDemand } from "@/features/missed-demand/queries";
import { OwnersOnly } from "@/features/pages/owners-only";
import { PageSkeleton } from "@/features/pages/page-skeleton";

export const metadata: Metadata = { title: "Missed demand" };

export default function Page() {
  return (
    <Suspense fallback={<PageSkeleton page="Missed demand" />}>
      <Demand />
    </Suspense>
  );
}

/** Who is asking is only known per visit. The period is the browser's. */
async function Demand() {
  const result = await getDemand();
  switch (result.kind) {
    case "no_store":
      return null;
    case "not_allowed":
      return (
        <OwnersOnly
          title="Missed demand"
          holds="what the store could not sell and what it was worth"
        />
      );
    case "demand":
      return <DemandPage {...result} />;
  }
}
