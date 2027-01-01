import type { Metadata } from "next";
import { Suspense } from "react";
import { OwnersOnly } from "@/features/pages/owners-only";
import { PageSkeleton } from "@/features/pages/page-skeleton";
import { PurchasingPage } from "@/features/purchasing/purchasing-page";
import { getPurchasing } from "@/features/purchasing/queries";

export const metadata: Metadata = { title: "Purchasing" };

type SearchParams = PageProps<"/purchasing">["searchParams"];

export default function Page({ searchParams }: PageProps<"/purchasing">) {
  return (
    <Suspense fallback={<PageSkeleton page="Purchasing" />}>
      <Purchasing searchParams={searchParams} />
    </Suspense>
  );
}

/** The supplier is in the address, and who is asking is only known per visit. */
async function Purchasing({ searchParams }: { searchParams: SearchParams }) {
  const result = await getPurchasing((await searchParams).supplier);
  switch (result.kind) {
    case "no_store":
      return null;
    case "not_allowed":
      return <OwnersOnly title="Purchasing" holds="what stock costs" />;
    case "purchasing":
      return <PurchasingPage {...result} />;
  }
}
