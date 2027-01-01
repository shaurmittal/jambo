import type { Metadata } from "next";
import { Suspense } from "react";
import { AskPage } from "@/features/ask/ask-page";
import { AskSkeleton } from "@/features/ask/ask-skeleton";
import { getAsk } from "@/features/ask/queries";
import { OwnersOnly } from "@/features/pages/owners-only";

export const metadata: Metadata = { title: "Ask Jambo" };

type SearchParams = PageProps<"/ask">["searchParams"];

export default function Page({ searchParams }: PageProps<"/ask">) {
  return (
    <Suspense fallback={<AskSkeleton />}>
      <Ask searchParams={searchParams} />
    </Suspense>
  );
}

/** `?q=` asks a question on arrival, so that other pages can link to one. */
async function Ask({ searchParams }: { searchParams: SearchParams }) {
  const { q } = await searchParams;
  const result = await getAsk(q);
  switch (result.kind) {
    case "no_store":
      return null;
    case "not_allowed":
      return (
        <OwnersOnly
          title="Ask Jambo"
          holds="what the store sells, earns and pays"
        />
      );
    case "ask":
      // Another question in the address starts a new conversation.
      return <AskPage key={String(q)} {...result} />;
  }
}
