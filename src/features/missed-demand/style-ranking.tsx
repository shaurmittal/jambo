"use client";

import Link from "next/link";
import { BarList } from "@/components/charts/bar-list";
import { Card } from "@/components/ui/card";
import type { StyleDemand } from "@/lib/domain/missed-demand";
import { stockHref } from "@/lib/domain/stock";
import {
  countedWords,
  outcomeWords,
  requestsWords,
  valueWords,
} from "./demand-words";
import { ShowMore, useShowMore } from "./show-more";

/** How many are shown before "Show more", and how many each press adds. */
const PAGE = 8;

/** The styles asked for most, with the sizes and what people took instead. */
export function StyleRanking({
  styles,
  currency,
}: {
  styles: readonly StyleDemand[];
  currency: string;
}) {
  const { limit, firstNew, firstNewRef, showMore } =
    useShowMore<HTMLSpanElement>(PAGE, styles.length);
  return (
    <Card role="region" aria-labelledby="asked-most" className="gap-5">
      <h2 id="asked-most" className="px-(--card-spacing) section-label">
        Asked for most
      </h2>
      {styles.length === 0 ? (
        <p className="px-(--card-spacing) text-ink-muted">
          Nothing was written down in these days.
        </p>
      ) : (
        <BarList
          aria-label="Styles by number of requests"
          className="gap-5 px-(--card-spacing)"
          items={styles.slice(0, limit).map((style, index) => ({
            id: style.key,
            label: (
              <span
                ref={index === firstNew ? firstNewRef : undefined}
                tabIndex={index === firstNew ? -1 : undefined}
                className="rounded-sm"
              >
                <StyleName styleId={style.styleId} name={style.name} />
              </span>
            ),
            value: style.totals.requests,
            valueText: requestsWords(style.totals.requests),
            detail: <Details style={style} currency={currency} />,
          }))}
        />
      )}
      <ShowMore shown={limit} total={styles.length} onShowMore={showMore} />
    </Card>
  );
}

function StyleName({ styleId, name }: Pick<StyleDemand, "styleId" | "name">) {
  if (styleId === null) {
    return (
      <>
        <span className="font-semibold">{name}</span>{" "}
        <span className="text-small text-ink-muted">
          not in your stock list
        </span>
      </>
    );
  }
  return (
    <Link
      href={stockHref({ styleId })}
      className="rounded-sm font-semibold underline-offset-4 hover:underline"
    >
      {name}
    </Link>
  );
}

function Details({
  style: { totals, sizes, instead },
  currency,
}: {
  style: StyleDemand;
  currency: string;
}) {
  return (
    <span className="flex flex-col gap-0.5">
      {sizes.length > 0 && <span>Sizes: {countedWords(sizes)}</span>}
      <span>
        {valueWords(totals, currency)} · {outcomeWords(totals)}
      </span>
      {instead.length > 0 && <span>Took instead: {countedWords(instead)}</span>}
    </span>
  );
}
