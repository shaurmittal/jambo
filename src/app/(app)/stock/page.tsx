import type { Metadata } from "next";
import { Suspense } from "react";
import { OwnersOnly } from "@/features/pages/owners-only";
import { PageSkeleton } from "@/features/pages/page-skeleton";
import { getStock } from "@/features/stock/queries";
import { StockPage } from "@/features/stock/stock-page";

export const metadata: Metadata = { title: "Stock and sizes" };

export default function Page() {
  return (
    <Suspense fallback={<PageSkeleton page="Stock and sizes" />}>
      <Stock />
    </Suspense>
  );
}

/** Who is asking is only known per visit. The filters are the browser's. */
async function Stock() {
  const result = await getStock();
  switch (result.kind) {
    case "no_store":
      return null;
    case "not_allowed":
      return (
        <OwnersOnly title="Stock and sizes" holds="what your stock costs" />
      );
    case "stock":
      return <StockPage {...result} />;
  }
}
