import type { Metadata } from "next";
import { ComingSoon } from "@/features/shell/coming-soon";

export const metadata: Metadata = { title: "Purchasing" };

export default function PurchasingPage() {
  return (
    <ComingSoon
      title="Purchasing"
      description="You'll follow each purchase order from draft to sent to received."
    />
  );
}
