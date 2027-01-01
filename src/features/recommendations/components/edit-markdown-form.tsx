"use client";

import { ArrowRightIcon } from "lucide-react";
import { useState } from "react";
import { Field } from "@/components/ui/field";
import { Select } from "@/components/ui/select";
import { isSameMarkdown } from "@/lib/domain/recommendation-edit";
import {
  MARKDOWN_MAX_PERCENT,
  MARKDOWN_MIN_PERCENT,
  MARKDOWN_STEP_PERCENT,
  markdownPrices,
  type MarkdownPayload,
} from "@/lib/domain/recommendation-payloads";
import { formatMoney } from "@/lib/money/format";
import { EditFormFrame, LiveTotals, type EditFormProps } from "./edit-form";

const percents = Array.from(
  {
    length:
      (MARKDOWN_MAX_PERCENT - MARKDOWN_MIN_PERCENT) / MARKDOWN_STEP_PERCENT + 1,
  },
  (_, index) => MARKDOWN_MIN_PERCENT + index * MARKDOWN_STEP_PERCENT,
);

/** How much off, with the new price and what it gives up. */
export function EditMarkdownForm({
  payload,
  currency,
  onApprove,
  ...frame
}: EditFormProps<MarkdownPayload>) {
  const [percentOff, setPercentOff] = useState(payload.percentOff);
  const next: MarkdownPayload = { ...payload, percentOff };
  const prices = markdownPrices(next);
  const money = (cents: number) => formatMoney(cents, currency);
  const isChanged = !isSameMarkdown(payload, next);

  return (
    <EditFormFrame
      {...frame}
      isChanged={isChanged}
      isBlocked={false}
      onSubmit={() => onApprove(isChanged ? next : undefined)}
    >
      <Field label="Percent off">
        {(field) => (
          <Select
            {...field}
            value={percentOff}
            onChange={({ target }) => setPercentOff(Number(target.value))}
          >
            {percents.map((percent) => (
              <option key={percent} value={percent}>
                {percent}%
              </option>
            ))}
          </Select>
        )}
      </Field>
      <LiveTotals>
        <p className="flex items-center gap-2 text-title">
          <span className="text-ink-muted">
            {money(payload.originalPriceCents)}
          </span>
          <ArrowRightIcon aria-hidden className="size-4 text-ink-muted" />
          <span className="sr-only">becomes</span>
          <span className="text-brand">{money(prices.newPriceCents)}</span>
        </p>
        <p className="text-small text-ink-muted">
          You give up {money(prices.givenUpPerUnitCents)} each,{" "}
          {money(prices.givenUpTotalCents)} in total. If all {payload.units}{" "}
          sell, {money(prices.backIfAllSellCents)} comes back.
        </p>
      </LiveTotals>
    </EditFormFrame>
  );
}
