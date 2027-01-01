import { EmptyState } from "@/components/ui/empty-state";
import { PageHeader } from "./page-header";

type OwnersOnlyProps = {
  title: string;
  /** What the page holds, to finish the sentence: "what stock costs". */
  holds: string;
};

/** What staff see in place of a page that is for owners and managers. */
export function OwnersOnly({ title, holds }: OwnersOnlyProps) {
  return (
    <div className="flex flex-col gap-6">
      <PageHeader title={title} description="For owners and managers." />
      <EmptyState
        className="rounded-card border bg-surface shadow-card"
        message={`This page shows ${holds}, so only an owner or a manager can open it. Your schedule is under Schedule.`}
      />
    </div>
  );
}
