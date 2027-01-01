import { Field } from "@/components/ui/field";
import { Select } from "@/components/ui/select";
import { byRoleThenName, type WeekViewInput } from "@/lib/domain/schedule-view";
import {
  breakMinutesAllowed,
  quarterHourTimes,
  type ShiftFormValues,
} from "@/lib/domain/shift-form";
import { addDays, weekDays } from "@/lib/time/calendar-day";
import {
  formatDayLong,
  formatDuration,
  formatTimeOfDay,
  formatWeekday,
} from "@/lib/time/format";
import { minutesOfTime } from "@/lib/time/zoned";

const times = quarterHourTimes();
const breaks = times.map(minutesOfTime).filter(breakMinutesAllowed);

/** An open shift has no person, and a list can only hold text. */
const OPEN = "open";

type EditShiftFieldsProps = {
  week: WeekViewInput;
  fields: ShiftFormValues;
  onChange: (change: Partial<ShiftFormValues>) => void;
};

/**
 * The same fields as the shift dialog on the Schedule page, without a note,
 * because a suggestion has none.
 */
export function EditShiftFields({
  week: { employees, weekStart, today },
  fields,
  onChange,
}: EditShiftFieldsProps) {
  const people = employees
    .filter(({ id, isActive }) => isActive || id === fields.employeeId)
    .toSorted(byRoleThenName);
  // A shift cannot be added to a day that is over.
  const days = weekDays(weekStart).filter(
    (day) => day >= today || day === fields.day,
  );
  const endsNextDay = minutesOfTime(fields.end) <= minutesOfTime(fields.start);

  return (
    <>
      <Field label="Employee">
        {(field) => (
          <Select
            {...field}
            value={fields.employeeId ?? OPEN}
            onChange={({ target: { value } }) =>
              onChange({ employeeId: value === OPEN ? null : value })
            }
          >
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
      <Field label="Day">
        {(field) => (
          <Select
            {...field}
            value={fields.day}
            onChange={({ target }) => onChange({ day: target.value })}
          >
            {days.map((day) => (
              <option key={day} value={day}>
                {formatDayLong(day)}
              </option>
            ))}
          </Select>
        )}
      </Field>
      <div className="grid grid-cols-2 items-start gap-4">
        <Field label="Start">
          {(field) => (
            <Select
              {...field}
              value={fields.start}
              onChange={({ target }) => onChange({ start: target.value })}
            >
              <TimeOptions />
            </Select>
          )}
        </Field>
        <Field
          label="End"
          hint={
            endsNextDay && `Next day, ${formatWeekday(addDays(fields.day, 1))}`
          }
        >
          {(field) => (
            <Select
              {...field}
              value={fields.end}
              onChange={({ target }) => onChange({ end: target.value })}
            >
              <TimeOptions />
            </Select>
          )}
        </Field>
        <Field label="Break">
          {(field) => (
            <Select
              {...field}
              value={fields.breakMinutes}
              onChange={({ target }) =>
                onChange({ breakMinutes: Number(target.value) })
              }
            >
              {breaks.map((minutes) => (
                <option key={minutes} value={minutes}>
                  {minutes === 0 ? "No break" : formatDuration(minutes)}
                </option>
              ))}
            </Select>
          )}
        </Field>
      </div>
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
