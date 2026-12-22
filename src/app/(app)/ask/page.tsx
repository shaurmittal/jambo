import type { Metadata } from "next";
import { ComingSoon } from "@/features/shell/coming-soon";

export const metadata: Metadata = { title: "Ask Jambo" };

export default function AskJamboPage() {
  return (
    <ComingSoon
      title="Ask Jambo"
      description="You'll ask about your store in plain words and get answers from your own sales, stock and schedule."
    />
  );
}
