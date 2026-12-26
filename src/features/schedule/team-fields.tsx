import { useId } from "react";
import { useController, useWatch, type UseFormReturn } from "react-hook-form";
import { Field } from "@/components/ui/field";
import { Input } from "@/components/ui/input";
import { SwatchPicker } from "@/components/ui/swatch-picker";
import {
  employeeColors,
  type EmployeeColor,
} from "@/lib/domain/schedule-enums";
import { formatMoney } from "@/lib/money/format";
import { parseHourlyRate } from "@/lib/money/parse";
import { InitialCircle } from "./initial-circle";
import type { EmployeeFormInput } from "./team-schema";

export type EmployeeFormProps = {
  form: UseFormReturn<EmployeeFormInput, unknown, EmployeeFormInput>;
};

/** The names people see for the design tokens. */
const colorNames: Record<EmployeeColor, string> = {
  brand: "Brown",
  mustard: "Mustard",
  lilac: "Lilac",
  success: "Green",
};

/** Who the person is, what they earn and how much they may work. */
export function TeamFields({
  form,
  currency,
}: EmployeeFormProps & { currency: string }) {
  const { register, control, formState } = form;
  const { errors } = formState;
  const colorLabel = useId();
  const color = useController({ control, name: "color" });
  const [fullName, hourlyRate] = useWatch({
    control,
    name: ["fullName", "hourlyRate"],
  });
  const rate = parseHourlyRate(hourlyRate);

  return (
    <>
      <Field label="Full name" error={errors.fullName?.message}>
        {(field) => (
          <Input {...field} autoComplete="off" {...register("fullName")} />
        )}
      </Field>
      <Field label="Role" error={errors.roleTitle?.message}>
        {(field) => (
          <Input
            {...field}
            autoComplete="off"
            placeholder="Sales associate"
            {...register("roleTitle")}
          />
        )}
      </Field>
      <div className="grid grid-cols-2 items-start gap-4">
        <Field
          label="Hourly rate"
          error={errors.hourlyRate?.message}
          // Says how the typed text was read, before it is saved.
          hint={
            rate.ok &&
            `${formatMoney(rate.cents, currency, { cents: "always" })} an hour`
          }
        >
          {(field) => (
            <Input
              {...field}
              inputMode="decimal"
              autoComplete="off"
              placeholder="21.50"
              {...register("hourlyRate")}
            />
          )}
        </Field>
        <Field
          label="Maximum hours a week"
          error={errors.maxWeeklyHours?.message}
        >
          {(field) => (
            <Input
              {...field}
              inputMode="decimal"
              autoComplete="off"
              placeholder="24"
              {...register("maxWeeklyHours")}
            />
          )}
        </Field>
      </div>
      <div className="flex flex-col gap-1.5">
        <p id={colorLabel} className="text-small font-medium">
          Color on the schedule
        </p>
        <SwatchPicker
          aria-labelledby={colorLabel}
          value={color.field.value}
          onValueChange={color.field.onChange}
          options={employeeColors.map((value) => ({
            value,
            label: colorNames[value],
            swatch: (
              <InitialCircle
                name={fullName}
                color={value}
                className="size-7 border border-border-strong"
              />
            ),
          }))}
        />
      </div>
    </>
  );
}
