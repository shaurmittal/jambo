"use client";

import { useId, useState } from "react";
import { ShiftNotices } from "@/features/schedule/shift-notices";
import { shiftProblems } from "@/features/schedule/shift-text";
import { isSameShift, shiftTotals } from "@/lib/domain/recommendation-edit";
import type { AddShiftPayload } from "@/lib/domain/recommendation-payloads";
import { hoursWords, weekHoursWords } from "@/lib/domain/recommendation-words";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import { checkShiftInWeek } from "@/lib/domain/shift-edit";
import {
  formFromShift,
  shiftFromForm,
  type ShiftFormValues,
} from "@/lib/domain/shift-form";
import { formatMoney } from "@/lib/money/format";
import { EditFormFrame, LiveTotals, type EditFormProps } from "./edit-form";
import { EditShiftFields } from "./edit-shift-fields";

/** No shift on the schedule has this id, so the checks compare with them all. */
const NEW_SHIFT = "suggested";

/**
 * Who, which day and when. The checks are the ones of the Schedule page, run on
 * the same week, so a shift that is fine here is fine there.
 */
export function EditShiftForm({
  payload,
  week,
  currency,
  onApprove,
  ...frame
}: EditFormProps<AddShiftPayload> & { week: WeekViewInput }) {
  const id = useId();
  const { settings, employees } = week;
  const { timeZone } = settings;
  const [fields, setFields] = useState<ShiftFormValues>(() => {
    const { employeeId, day, start, end, breakMinutes } = formFromShift(
      {
        id: NEW_SHIFT,
        employeeId: payload.employeeId,
        startsAt: new Date(payload.startsAt),
        endsAt: new Date(payload.endsAt),
        breakMinutes: payload.breakMinutes,
      },
      timeZone,
    );
    return { employeeId, day, start, end, breakMinutes };
  });

  const shift = shiftFromForm(NEW_SHIFT, fields, timeZone);
  const person = employees.find(({ id }) => id === fields.employeeId) ?? null;
  const problems = shiftProblems(
    checkShiftInWeek(shift, week),
    person,
    settings,
  );
  const totals = shiftTotals(shift, week);
  const next: AddShiftPayload = {
    employeeId: fields.employeeId,
    startsAt: shift.startsAt.toISOString(),
    endsAt: shift.endsAt.toISOString(),
    breakMinutes: fields.breakMinutes,
  };
  const isChanged = !isSameShift(payload, next);

  return (
    <EditFormFrame
      {...frame}
      isChanged={isChanged}
      isBlocked={problems.errors.length > 0}
      blockedBy={`${id}-notices`}
      onSubmit={() => onApprove(isChanged ? next : undefined)}
    >
      <EditShiftFields
        week={week}
        fields={fields}
        onChange={(change) => setFields({ ...fields, ...change })}
      />
      <LiveTotals>
        <p className="text-title">
          {hoursWords(totals.paidMinutes)}
          {totals.costCents !== null &&
            ` · ${formatMoney(totals.costCents, currency)}`}
        </p>
        <p className="text-small text-ink-muted">
          {person
            ? `${weekHoursWords(person.fullName, totals.weekPaidMinutesAfter, person.maxWeeklyHours)} that week`
            : "Nobody has this shift yet. The cost is at your team's average rate."}
        </p>
      </LiveTotals>
      <ShiftNotices id={`${id}-notices`} problems={problems} isSuggestion />
    </EditFormFrame>
  );
}
