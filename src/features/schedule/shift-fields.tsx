import { useId, type ReactNode } from "react";
import { useController, type UseFormReturn } from "react-hook-form";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import type { PlannedShift, TeamMember } from "@/lib/domain/schedule-types";
import { breakMinutesAllowed, quarterHourTimes } from "@/lib/domain/shift-form";
import { paidMinutes } from "@/lib/domain/shifts";
import { addDays, weekDays } from "@/lib/time/calendar-day";
import {
  formatDayLong,
  formatDuration,
  formatHours,
  formatTimeOfDay,
  formatWeekday,
} from "@/lib/time/format";
import { minutesOfTime } from "@/lib/time/zoned";
import type { ShiftFormInput, ShiftFormOutput } from "./schema";

const times = quarterHourTimes();
/** The same steps as the times. Longer breaks than the form takes are left out. */
const breaks = times.map(minutesOfTime).filter(breakMinutesAllowed);

/** An open shift has no person, and a list can only hold text. */
const OPEN = "open";

type ShiftFieldsProps = {
  form: UseFormReturn<ShiftFormInput, unknown, ShiftFormOutput>;
  people: readonly TeamMember[];
  weekStart: string;
  /** The shift the fields describe right now. */
  typed: PlannedShift;
  endsNextDay: boolean;
  onTimesChange: () => void;
  onBreakChange: () => void;
};

export function ShiftFields({
  form,
  people,
  weekStart,
  typed,
  endsNextDay,
  onTimesChange,
  onBreakChange,
}: ShiftFieldsProps) {
  const { register, getValues, formState } = form;
  const { errors } = formState;
  const employee = useController({ control: form.control, name: "employeeId" });
  // Missing until somebody is chosen, whatever the form's type says.
  const employeeId: string | null | undefined = employee.field.value;

  return (
    <>
      <Field label="Employee" error={errors.employeeId?.message}>
        {(field) => (
          <Select
            {...field}
            ref={employee.field.ref}
            name={employee.field.name}
            onBlur={employee.field.onBlur}
            value={employeeId === null ? OPEN : (employeeId ?? "")}
            onChange={({ target: { value } }) =>
              employee.field.onChange(value === OPEN ? null : value)
            }
          >
            {employeeId === undefined && (
              <option value="" disabled>
                Choose a person
              </option>
            )}
            {people.map(({ id, fullName, isActive }) => (
              <option key={id} value={id}>
                {fullName}
                {!isActive && " (deactivated)"}
              </option>
            ))}
            <option value={OPEN}>Open shift</option>
          </Select>
        )}
      </Field>

      <Field label="Day" error={errors.day?.message}>
        {(field) => (
          <Select {...field} {...register("day", { onChange: onTimesChange })}>
            {weekDays(weekStart).map((day) => (
              <option key={day} value={day}>
                {formatDayLong(day)}
              </option>
            ))}
          </Select>
        )}
      </Field>

      <div className="grid grid-cols-2 items-start gap-4">
        <Field label="Start" error={errors.start?.message}>
          {(field) => (
            <Select
              {...field}
              {...register("start", { onChange: onTimesChange })}
            >
              <TimeOptions />
            </Select>
          )}
        </Field>
        <Field
          label="End"
          error={errors.end?.message}
          hint={
            endsNextDay &&
            `Next day, ${formatWeekday(addDays(getValues("day"), 1))}`
          }
        >
          {(field) => (
            <Select
              {...field}
              {...register("end", { onChange: onTimesChange })}
            >
              <TimeOptions />
            </Select>
          )}
        </Field>
        <Field label="Break" error={errors.breakMinutes?.message}>
          {(field) => (
            <Select
              {...field}
              {...register("breakMinutes", {
                valueAsNumber: true,
                onChange: onBreakChange,
              })}
            >
              {breaks.map((minutes) => (
                <option key={minutes} value={minutes}>
                  {minutes === 0 ? "No break" : formatDuration(minutes)}
                </option>
              ))}
            </Select>
          )}
        </Field>
        <div className="flex flex-col gap-1.5">
          <p className="text-small font-medium">Paid hours</p>
          <p
            role="status"
            aria-label="Paid hours"
            className="flex h-10 items-center text-title tabular-nums"
          >
            {formatHours(paidMinutes(typed))} h
          </p>
        </div>
      </div>

      <Field label="Note (optional)" error={errors.note?.message}>
        {(field) => <Textarea {...field} rows={2} {...register("note")} />}
      </Field>
    </>
  );
}

function TimeOptions() {
  return times.map((time) => (
    <option key={time} value={time}>
      {formatTimeOfDay(time)}
    </option>
  ));
}

type FieldAttributes = {
  id: string;
  "aria-invalid": true | undefined;
  "aria-describedby": string | undefined;
};

/** A label, a control, and what there is to say about it. */
function Field({
  label,
  hint,
  error,
  children,
}: {
  label: string;
  hint?: ReactNode;
  error?: string;
  children: (attributes: FieldAttributes) => ReactNode;
}) {
  const id = useId();
  const message = error ?? hint;
  return (
    <div className="flex min-w-0 flex-col gap-1.5">
      <Label htmlFor={id}>{label}</Label>
      {children({
        id,
        "aria-invalid": error ? true : undefined,
        "aria-describedby": message ? `${id}-message` : undefined,
      })}
      {/* Always there, so that a screen reader says a new message. */}
      <p
        id={`${id}-message`}
        aria-live="polite"
        className={
          error
            ? "text-small text-danger empty:hidden"
            : "text-small text-ink-muted empty:hidden"
        }
      >
        {message}
      </p>
    </div>
  );
}
