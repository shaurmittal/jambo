import type { Metadata } from "next";
import { ComingSoon } from "@/features/shell/coming-soon";

export const metadata: Metadata = { title: "Stock and sizes" };

export default function StockPage() {
  return (
    <ComingSoon
      title="Stock and sizes"
      description="You'll search for any style and see how many you have in each size."
    />
  );
}
