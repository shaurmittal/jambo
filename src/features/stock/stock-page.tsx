import { EmptyState } from "@/components/ui/empty-state";
import { PageHeader } from "@/features/pages/page-header";
import {
  OVERSTOCKED_WEEKS,
  RECENT_DAYS,
  SLOW_AFTER_DAYS,
} from "@/lib/domain/stock";
import type { StockData } from "./queries";
import { StockBrowser } from "./stock-browser";
import { StockCards } from "./stock-cards";

/** The whole Stock and sizes page, for an owner or a manager. */
export function StockPage({ items, today, currency }: StockData) {
  return (
    <div className="flex flex-col gap-6">
      <PageHeader
        title="Stock and sizes"
        description="What you have, in which sizes, and what is stuck."
      />
      {items.length === 0 ? (
        <EmptyState
          className="rounded-card border bg-surface shadow-card"
          title="No styles yet"
          message="Your styles and sizes show up here once Jambo has your store's stock list."
        />
      ) : (
        <>
          <StockCards styles={items} today={today} currency={currency} />
          <StockBrowser items={items} today={today} currency={currency} />
          <p className="max-w-3xl text-small text-ink-muted">
            Weeks of stock go by what sold in the last {RECENT_DAYS} days. Slow
            means no sale in more than {SLOW_AFTER_DAYS} days. Overstocked means
            more than {OVERSTOCKED_WEEKS} weeks of stock. Jambo only reads your
            stock: it can&apos;t change a count or a price yet.
          </p>
        </>
      )}
    </div>
  );
}
