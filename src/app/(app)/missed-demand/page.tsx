import type { Metadata } from "next";
import { ComingSoon } from "@/features/shell/coming-soon";

export const metadata: Metadata = { title: "Missed demand" };

export default function MissedDemandPage() {
  return (
    <ComingSoon
      title="Missed demand"
      description="You'll see what customers asked for and couldn't buy, by style and size, and what it cost you."
    />
  );
}
