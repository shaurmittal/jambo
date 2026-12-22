import type { Metadata } from "next";
import { ComingSoon } from "@/features/shell/coming-soon";

export const metadata: Metadata = { title: "Suppliers" };

export default function SuppliersPage() {
  return (
    <ComingSoon
      title="Suppliers"
      description="You'll see whether a supplier's offer, such as a volume discount, is worth taking."
    />
  );
}
