"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useId, useState } from "react";
import { useForm, useWatch } from "react-hook-form";
import { Button } from "@/components/ui/button";
import { DialogFooter } from "@/components/ui/dialog";
import { Field } from "@/components/ui/field";
import { FormError } from "@/components/ui/form-error";
import { Input } from "@/components/ui/input";
import { useTeamRequest } from "@/features/schedule/use-team-request";
import { findStyle } from "@/lib/domain/missed-demand";
import { formatMoney } from "@/lib/money/format";
import { logRequest } from "./actions";
import { OutcomeField } from "./outcome-field";
import type { AskableStyle } from "./queries";
import { requestFormSchema, type RequestFormInput } from "./schema";

type LogRequestFormProps = {
  styles: readonly AskableStyle[];
  currency: string;
  onClose: () => void;
};

/**
 * What they asked for is one field for both a style from the catalogue and free
 * text. The browser offers the styles while somebody types. A whole name is the
 * style itself, with its price. Anything else is kept as it was typed.
 */
export function LogRequestForm({
  styles,
  currency,
  onClose,
}: LogRequestFormProps) {
  const listId = useId();
  const [requestId] = useState(() => crypto.randomUUID());
  const { isBusy, error, clearError, send } = useTeamRequest();
  const form = useForm<RequestFormInput, unknown, RequestFormInput>({
    // "raw": the server gets what was typed and reads it with the same schema.
    resolver: zodResolver(requestFormSchema, undefined, { raw: true }),
    defaultValues: {
      asked: "",
      size: "",
      outcome: null,
      boughtInstead: "",
      amount: "",
    },
    mode: "onTouched",
  });
  const { register, control, handleSubmit, formState } = form;
  const { errors } = formState;
  const [asked, outcome] = useWatch({ control, name: ["asked", "outcome"] });
  const style = findStyle(styles, asked);

  return (
    <form
      noValidate
      onSubmit={handleSubmit((typed) =>
        send(
          () =>
            logRequest({
              ...typed,
              // Hidden, so what is left in it is not meant to count.
              amount: style ? "" : typed.amount,
              requestId,
              styleId: style && style.id,
            }),
          "Request saved.",
          onClose,
        ),
      )}
      className="flex flex-col gap-5"
    >
      {/* While it is being sent, nothing here can be changed. */}
      <div inert={isBusy} onChange={clearError} className="flex flex-col gap-4">
        <Field
          label="What did they ask for?"
          error={errors.asked?.message}
          hint={
            style
              ? `In your stock list at ${formatMoney(style.priceCents, currency)}.`
              : asked.trim()
                ? "Not in your stock list. It is saved as you typed it."
                : "A style from your stock list, or anything else."
          }
        >
          {(field) => (
            <Input
              {...field}
              list={`${listId}-styles`}
              autoComplete="off"
              {...register("asked")}
            />
          )}
        </Field>
        <div className="grid items-start gap-4 sm:grid-cols-2">
          <Field label="Size (optional)" error={errors.size?.message}>
            {(field) => (
              <Input
                {...field}
                list={style ? `${listId}-sizes` : undefined}
                autoComplete="off"
                {...register("size")}
              />
            )}
          </Field>
          {/* The price of a style from the list is known already. */}
          {!style && (
            <Field
              label="Price (optional)"
              error={errors.amount?.message}
              hint="Only if you know it."
            >
              {(field) => (
                <Input
                  {...field}
                  inputMode="decimal"
                  autoComplete="off"
                  {...register("amount")}
                />
              )}
            </Field>
          )}
        </div>
        <OutcomeField
          register={register("outcome")}
          error={errors.outcome?.message}
        />
        {outcome === "bought_other" && (
          <Field
            label="What did they take instead? (optional)"
            error={errors.boughtInstead?.message}
          >
            {(field) => (
              <Input
                {...field}
                list={`${listId}-styles`}
                autoComplete="off"
                {...register("boughtInstead")}
              />
            )}
          </Field>
        )}
        <datalist id={`${listId}-styles`}>
          {styles.map(({ id, name }) => (
            <option key={id} value={name} />
          ))}
        </datalist>
        <datalist id={`${listId}-sizes`}>
          {style?.sizes.map((size) => (
            <option key={size} value={size} />
          ))}
        </datalist>
      </div>
      {error && <FormError message={error} />}
      <DialogFooter>
        <Button variant="secondary" onClick={onClose}>
          Cancel
        </Button>
        <Button type="submit" disabled={isBusy} focusableWhenDisabled>
          {isBusy ? "Saving…" : "Save request"}
        </Button>
      </DialogFooter>
    </form>
  );
}
