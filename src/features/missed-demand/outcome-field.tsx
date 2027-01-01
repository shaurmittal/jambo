import { useId } from "react";
import type { UseFormRegisterReturn } from "react-hook-form";
import { FormError } from "@/components/ui/form-error";
import { demandOutcomes } from "@/lib/domain/catalog-enums";
import { outcomeNames } from "./demand-words";

type OutcomeFieldProps = {
  register: UseFormRegisterReturn;
  error?: string;
};

/**
 * What became of the customer: three of the browser's own radio buttons. None
 * is chosen at the start, because a guess of ours would end up in the numbers.
 */
export function OutcomeField({ register, error }: OutcomeFieldProps) {
  const errorId = useId();
  return (
    <fieldset
      aria-describedby={error ? errorId : undefined}
      className="flex flex-col gap-1.5"
    >
      <legend className="mb-1.5 text-small font-medium">What happened?</legend>
      <div className="flex flex-col divide-y overflow-hidden rounded-control border border-border-strong">
        {demandOutcomes.map((outcome) => (
          <label
            key={outcome}
            className="flex min-h-10 items-center gap-3 px-3 py-2 has-checked:bg-surface-inset"
          >
            <input
              type="radio"
              value={outcome}
              className="size-4 shrink-0 accent-ink"
              {...register}
            />
            {outcomeNames[outcome]}
          </label>
        ))}
      </div>
      {error && <FormError id={errorId} message={error} />}
    </fieldset>
  );
}
