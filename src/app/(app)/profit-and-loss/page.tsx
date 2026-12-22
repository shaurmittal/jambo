import type { Metadata } from "next";
import { ComingSoon } from "@/features/shell/coming-soon";

export const metadata: Metadata = { title: "Profit and loss" };

export default function ProfitAndLossPage() {
  return (
    <ComingSoon
      title="Profit and loss"
      description="You'll see sales, cost of goods, labor and expenses, and the profit left after them, updated every day."
    />
  );
}
