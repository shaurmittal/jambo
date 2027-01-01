"use client";

import { useId, useState } from "react";
import { Field } from "@/components/ui/field";
import { FormError } from "@/components/ui/form-error";
import { Input } from "@/components/ui/input";
import { isSameReorder, parseQuantity } from "@/lib/domain/recommendation-edit";
import {
  reorderPayloadSchema,
  reorderTotals,
  type ReorderPayload,
} from "@/lib/domain/recommendation-payloads";
import { countOf } from "@/lib/domain/recommendation-words";
import { formatMoney } from "@/lib/money/format";
import { formatMonthDay } from "@/lib/time/format";
import { EditFormFrame, LiveTotals, type EditFormProps } from "./edit-form";

/** How many pairs of each size, with the total while it is being typed. */
export function EditReorderForm({
  payload,
  currency,
  onApprove,
  ...frame
}: EditFormProps<ReorderPayload>) {
  const id = useId();
  const [typed, setTyped] = useState(() =>
    payload.sizes.map(({ quantity }) => `${quantity}`),
  );
  const quantities = typed.map(parseQuantity);
  const isUnreadable = quantities.includes(null);
  const next: ReorderPayload = {
    ...payload,
    sizes: payload.sizes.map(({ size }, index) => ({
      size,
      quantity: quantities[index] ?? 0,
    })),
  };
  // The same check the server makes, so an order of nothing is stopped here.
  const check = reorderPayloadSchema.safeParse(next);
  const problem =
    !isUnreadable && !check.success ? check.error.issues[0].message : null;
  const { pairs, costCents } = reorderTotals(next);
  const isChanged = !isSameReorder(payload, next);

  return (
    <EditFormFrame
      {...frame}
      isChanged={isChanged}
      isBlocked={isUnreadable || problem !== null}
      blockedBy={`${id}-problem`}
      onSubmit={() => onApprove(isChanged ? next : undefined)}
    >
      <fieldset className="grid grid-cols-2 items-start gap-4">
        <legend className="mb-3 text-small text-ink-muted">
          Pairs of each size, at {formatMoney(payload.unitCostCents, currency)}{" "}
          a pair
        </legend>
        {payload.sizes.map(({ size }, index) => (
          <Field
            key={size}
            label={`Size ${size}`}
            error={
              quantities[index] === null
                ? "Type a whole number, 0 or more."
                : undefined
            }
          >
            {(field) => (
              <Input
                {...field}
                type="number"
                inputMode="numeric"
                min={0}
                step={1}
                value={typed[index]}
                onChange={({ target }) =>
                  setTyped(typed.with(index, target.value))
                }
                className="tabular-nums"
              />
            )}
          </Field>
        ))}
      </fieldset>
      <LiveTotals>
        {isUnreadable ? (
          <p className="text-ink-muted">
            The total shows once every size has a number.
          </p>
        ) : (
          <>
            <p className="text-title">
              {countOf(pairs, "pair")} · {formatMoney(costCents, currency)}
            </p>
            <p className="text-small text-ink-muted">
              Arrives {formatMonthDay(payload.arrivesOn)}
            </p>
          </>
        )}
      </LiveTotals>
      {problem && <FormError id={`${id}-problem`} message={problem} />}
    </EditFormFrame>
  );
}
