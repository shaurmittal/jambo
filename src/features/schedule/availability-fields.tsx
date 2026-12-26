import { XIcon } from "lucide-react";
import { useId } from "react";
import { useFieldArray, useWatch } from "react-hook-form";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Select } from "@/components/ui/select";
import { isWindowEnd, isWindowStart } from "@/lib/domain/availability-form";
import { quarterHourTimes } from "@/lib/domain/shift-form";
import { weekDays, weekdayOf } from "@/lib/time/calendar-day";
import { formatTimeOfDay, formatWeekday } from "@/lib/time/format";
import type { EmployeeFormProps } from "./team-fields";

const quarterHours = [...quarterHourTimes(), "24:00"];
const startTimes = quarterHours.filter(isWindowStart);
const endTimes = quarterHours.filter(isWindowEnd);

/** When somebody can work: one choice for each day, in the store's order. */
export function AvailabilityFields({
  form,
  weekStart,
}: EmployeeFormProps & { weekStart: string }) {
  return (
    <fieldset className="flex flex-col">
      <legend className="text-small font-medium">Weekly availability</legend>
      <p className="mt-0.5 mb-2 text-small text-ink-muted">
        In the store&apos;s own time. You can still plan a shift outside it,
        with a warning.
      </p>
      <div className="flex flex-col divide-y">
        {weekDays(weekStart).map((day) => (
          <DayFields
            key={day}
            form={form}
            weekday={weekdayOf(day)}
            name={formatWeekday(day)}
          />
        ))}
      </div>
    </fieldset>
  );
}

function DayFields({
  form,
  weekday,
  name,
}: EmployeeFormProps & { weekday: number; name: string }) {
  const id = useId();
  const { control, register } = form;
  const path = `availability.${weekday}` as const;
  const kind = useWatch({ control, name: `${path}.kind` });
  // Somebody can have several stretches in one day. All of them are shown, so
  // none is saved or dropped without the owner seeing it.
  const windows = useFieldArray({ control, name: `${path}.windows` });

  return (
    <div className="grid grid-cols-[6.5rem_1fr] items-center gap-x-3 gap-y-2 py-2">
      <Label htmlFor={id}>{name}</Label>
      <Select id={id} {...register(`${path}.kind`)}>
        <option value="off">Unavailable</option>
        <option value="all_day">All day</option>
        <option value="hours">From … to …</option>
      </Select>
      {kind === "hours" &&
        windows.fields.map((window, index) => (
          <WindowFields
            key={window.id}
            form={form}
            weekday={weekday}
            index={index}
            dayName={name}
            onRemove={
              windows.fields.length > 1
                ? () => {
                    windows.remove(index);
                    // Its button is gone, so the keyboard goes to the day.
                    form.setFocus(`${path}.kind`);
                  }
                : undefined
            }
          />
        ))}
    </div>
  );
}

/** One stretch of a day, from one time to another. */
function WindowFields({
  form,
  weekday,
  index,
  dayName,
  onRemove,
}: EmployeeFormProps & {
  weekday: number;
  index: number;
  dayName: string;
  onRemove?: () => void;
}) {
  const id = useId();
  const { control, register, formState } = form;
  const path = `availability.${weekday}.windows.${index}` as const;
  const [from, to] = useWatch({
    control,
    name: [`${path}.from`, `${path}.to`],
  });
  const errors = formState.errors.availability?.[weekday]?.windows?.[index];
  const message = errors?.from?.message ?? errors?.to?.message;
  // "Monday, from", and "Monday, from (2)" for a second stretch.
  const which = index === 0 ? "" : ` (${index + 1})`;

  const attributes = (hasError: boolean) => ({
    "aria-invalid": hasError || undefined,
    "aria-describedby": message ? id : undefined,
  });

  return (
    <div className="col-span-2 flex flex-col gap-1.5 sm:col-span-1 sm:col-start-2">
      <div className="flex items-center gap-2">
        <div className="min-w-0 flex-1">
          <Select
            aria-label={`${dayName}, from${which}`}
            {...attributes(Boolean(errors?.from))}
            {...register(`${path}.from`, { deps: `${path}.to` })}
          >
            <TimeOptions times={startTimes} saved={from} />
          </Select>
        </div>
        <span aria-hidden className="text-small text-ink-muted">
          to
        </span>
        <div className="min-w-0 flex-1">
          <Select
            aria-label={`${dayName}, to${which}`}
            {...attributes(Boolean(errors?.to))}
            {...register(`${path}.to`)}
          >
            <TimeOptions times={endTimes} saved={to} />
          </Select>
        </div>
        {onRemove && (
          <Button
            variant="ghost"
            size="icon-sm"
            aria-label={`Remove these hours from ${dayName}${which}`}
            onClick={onRemove}
          >
            <XIcon aria-hidden />
          </Button>
        )}
      </div>
      <p
        id={id}
        aria-live="polite"
        className="text-small text-danger empty:hidden"
      >
        {message}
      </p>
    </div>
  );
}

/**
 * The times to choose from. A saved time that is not on a quarter hour is
 * listed too. Without that, the list would show another time than the saved
 * one, and saving would change it silently.
 */
function TimeOptions({
  times,
  saved,
}: {
  times: readonly string[];
  saved: string;
}) {
  const all = times.includes(saved) ? times : [saved, ...times];
  return all.map((time) => (
    <option key={time} value={time}>
      {time === "24:00" ? "Midnight" : formatTimeOfDay(time)}
    </option>
  ));
}
