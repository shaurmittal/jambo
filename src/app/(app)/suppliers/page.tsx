import type { Metadata } from "next";
import { Suspense } from "react";
import { OwnersOnly } from "@/features/pages/owners-only";
import { PageSkeleton } from "@/features/pages/page-skeleton";
import { getSuppliers } from "@/features/suppliers/queries";
import { SuppliersPage } from "@/features/suppliers/suppliers-page";

export const metadata: Metadata = { title: "Suppliers" };

export default function Page() {
  return (
    <Suspense fallback={<PageSkeleton page="Suppliers" />}>
      <Suppliers />
    </Suspense>
  );
}

/** Who is asking is only known per visit. */
async function Suppliers() {
  const result = await getSuppliers();
  switch (result.kind) {
    case "no_store":
      return null;
    case "not_allowed":
      return (
        <OwnersOnly title="Suppliers" holds="what the store owes and to whom" />
      );
    case "suppliers":
      return <SuppliersPage {...result} />;
  }
}
