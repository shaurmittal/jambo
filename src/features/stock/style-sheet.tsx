"use client";

import { useRef, useState, type RefObject } from "react";
import { ProductTile } from "@/components/illustrations/product-tile";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
} from "@/components/ui/sheet";
import { stockFacts } from "@/lib/domain/stock";
import type { StockItem } from "./queries";
import { StatusChip } from "./status-chip";
import { rowButtonId } from "./stock-row";
import { categoryNames, lastsWords, unitWords } from "./stock-words";
import { StyleDemand, StyleOrders, StyleSuggestions } from "./style-links";
import { StylePrice, StyleSales, StyleSizes } from "./style-numbers";

type StyleSheetProps = {
  /** The style to show, or `null` while the sheet is closed. */
  item: StockItem | null;
  today: string;
  currency: string;
  onClose: () => void;
};

/** Everything about one style, beside the list. Escape closes it. */
export function StyleSheet({
  item,
  today,
  currency,
  onClose,
}: StyleSheetProps) {
  // The style stays in the sheet while it slides away.
  const [last, setLast] = useState(item);
  if (item && item !== last) setLast(item);
  const shown = item ?? last;
  const titleRef = useRef<HTMLHeadingElement>(null);

  return (
    <Sheet
      open={item !== null}
      onOpenChange={(isOpen) => {
        if (!isOpen) onClose();
      }}
    >
      <SheetContent
        className="w-120"
        // At the top. The first thing to press can be a link at the very bottom,
        // and the sheet would open scrolled down to it.
        initialFocus={titleRef}
        // The sheet can be opened by a link, so no button of ours opened it. The
        // row is where the person was, or where they would look next.
        finalFocus={() =>
          (shown && document.getElementById(rowButtonId(shown.id))) ?? true
        }
      >
        {shown && (
          <StyleDetails
            item={shown}
            today={today}
            currency={currency}
            titleRef={titleRef}
          />
        )}
      </SheetContent>
    </Sheet>
  );
}

function StyleDetails({
  item,
  today,
  currency,
  titleRef,
}: {
  item: StockItem;
  today: string;
  currency: string;
  titleRef: RefObject<HTMLHeadingElement | null>;
}) {
  const { name, supplier, category, lastSoldOn } = item;
  const facts = stockFacts(item, today);
  return (
    <>
      <SheetHeader className="pb-0">
        <div className="flex items-center gap-4">
          <ProductTile
            style={name}
            category={category}
            size="sm"
            className="size-16 shrink-0 rounded-panel border"
          />
          <div className="min-w-0">
            <SheetTitle
              ref={titleRef}
              tabIndex={-1}
              className="wrap-break-word outline-none"
            >
              {name}
            </SheetTitle>
            <SheetDescription>
              {supplier} · {categoryNames[category]}
            </SheetDescription>
          </div>
        </div>
      </SheetHeader>
      <div className="flex flex-col gap-6 px-5 pb-6">
        <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
          <p>
            <strong className="font-semibold tabular-nums">
              {unitWords(facts.onHand, category)}
            </strong>
            <span className="text-ink-muted tabular-nums">
              {" · "}
              {lastsWords(facts, lastSoldOn, today)}
            </span>
          </p>
          <StatusChip facts={facts} />
        </div>
        <StyleSuggestions suggestions={item.suggestions} />
        <StyleSizes item={item} />
        <StyleSales weeks={item.weeks} />
        <StylePrice item={item} facts={facts} currency={currency} />
        <StyleOrders orders={item.orders} category={category} today={today} />
        <StyleDemand requests={item.requests} />
      </div>
    </>
  );
}
