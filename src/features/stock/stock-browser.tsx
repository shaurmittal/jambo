"use client";

import { useRef } from "react";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/empty-state";
import { Notice } from "@/components/ui/notice";
import { useAddress } from "@/features/pages/use-address";
import { styleCategories } from "@/lib/domain/catalog-enums";
import { countOf } from "@/lib/domain/recommendation-words";
import { chooseStock, readStockAddress, stockHref } from "@/lib/domain/stock";
import type { StockData } from "./queries";
import { StockRow } from "./stock-row";
import { StockToolbar } from "./stock-toolbar";
import { StyleSheet } from "./style-sheet";

/**
 * The list with its search and filters, and the sheet of one style. All of it
 * works on rows that are already here, and the address keeps every choice.
 */
export function StockBrowser({ items, today, currency }: StockData) {
  const [address, choose] = useAddress(readStockAddress, stockHref);
  const searchRef = useRef<HTMLInputElement>(null);
  /** For a button that goes away when it is pressed: the keyboard moves on. */
  const chooseAndGoToSearch = (change: Parameters<typeof choose>[0]) => {
    choose(change);
    searchRef.current?.focus();
  };
  const { styleId, show } = address;
  const shown = chooseStock(items, address, today);
  const open = items.find(({ id }) => id === styleId) ?? null;
  const categories = styleCategories.filter((category) =>
    items.some((item) => item.category === category),
  );

  return (
    <section aria-labelledby="styles" className="flex flex-col gap-4">
      <h2 id="styles" className="sr-only">
        Styles
      </h2>
      <StockToolbar
        choice={address}
        categories={categories}
        searchRef={searchRef}
        onChange={choose}
      />
      {/* Always there, so that a screen reader says what appears in it. */}
      <div role="status" className="flex flex-col gap-3 empty:hidden">
        {styleId !== null && !open && (
          <Notice
            kind="warning"
            onDismiss={() => chooseAndGoToSearch({ styleId: null })}
          >
            The style in this link isn&apos;t in your stock list. It may have
            been removed. Here is everything else.
          </Notice>
        )}
        <p className="text-small text-ink-muted">
          {countOf(shown.length, "style")}
          {shown.length > 1 &&
            (show === "slow" || show === "overstocked"
              ? ", most money tied up first"
              : ", the soonest to run out first")}
        </p>
      </div>
      {shown.length === 0 ? (
        <EmptyState
          className="rounded-card border bg-surface shadow-card"
          title="No style matches"
          message="Try another word, or look at all styles again."
          action={
            <Button
              variant="secondary"
              onClick={() =>
                chooseAndGoToSearch({ query: "", show: "all", category: null })
              }
            >
              Show all styles
            </Button>
          }
        />
      ) : (
        <ul
          aria-labelledby="styles"
          className="flex flex-col divide-y overflow-hidden rounded-card border bg-surface shadow-card"
        >
          {shown.map((item) => (
            <StockRow
              key={item.id}
              item={item}
              today={today}
              onOpen={() => choose({ styleId: item.id })}
            />
          ))}
        </ul>
      )}
      <StyleSheet
        item={open}
        today={today}
        currency={currency}
        onClose={() => choose({ styleId: null })}
      />
    </section>
  );
}
