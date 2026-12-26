"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useEffect, useRef, useState } from "react";
import { useForm } from "react-hook-form";
import { Button } from "@/components/ui/button";
import { Field } from "@/components/ui/field";
import { FormError } from "@/components/ui/form-error";
import { Input } from "@/components/ui/input";
import type { TeamMember } from "@/lib/domain/schedule-types";
import { firstName } from "@/lib/domain/shift-messages";
import type { SavedTimeOff } from "@/lib/domain/time-off";
import { LAST_DAY } from "@/lib/domain/week-param";
import { formatDayRange } from "@/lib/time/format";
import { addTimeOff, removeTimeOff } from "./actions/team";
import { TeamPanel, TeamPanelBody } from "./team-panel";
import { timeOffFormSchema, type TimeOffFormInput } from "./team-schema";
import { useTeamRequest } from "./use-team-request";

type TimeOffPanelProps = {
  person: TeamMember;
  /** This person's, the earliest first. */
  timeOff: readonly SavedTimeOff[];
  /** The calendar day it is now in the store. */
  today: string;
  onBack: () => void;
};

/** One person's current and upcoming days off: the list, and adding to it. */
export function TimeOffPanel({
  person,
  timeOff,
  today,
  onBack,
}: TimeOffPanelProps) {
  const headingRef = useRef<HTMLHeadingElement>(null);
  const name = firstName(person.fullName);
  const removal = useTeamRequest();
  const [removingId, setRemovingId] = useState<string | null>(null);

  // The button that was pressed goes with the days it was about, so the
  // keyboard needs a new place. Also when somebody else removed them first.
  const isRemoved =
    removingId !== null && !timeOff.some(({ id }) => id === removingId);
  useEffect(() => {
    if (isRemoved) headingRef.current?.focus();
  }, [isRemoved]);

  function remove(id: string) {
    setRemovingId(id);
    removal.send(() => removeTimeOff({ timeOffId: id }), "Time off removed.");
  }

  return (
    <TeamPanel
      title={`Time off for ${person.fullName}`}
      description={`${name} can't get new shifts on these days. A shift that is already there stays, marked “Reassign or delete”.`}
      onBack={onBack}
      headingRef={headingRef}
    >
      <TeamPanelBody>
        <section
          aria-labelledby="time-off-list"
          className="flex flex-col gap-2"
        >
          <h3 id="time-off-list" className="section-label">
            Now and coming up
          </h3>
          {timeOff.length === 0 ? (
            <p className="text-body text-ink-muted">
              {name} has no time off coming up. Add some below.
            </p>
          ) : (
            <ul className="flex flex-col divide-y">
              {timeOff.map(({ id, startsOn, endsOn, reason }) => {
                const days = formatDayRange(startsOn, endsOn);
                const isRemoving = removal.isBusy && removingId === id;
                const action = isRemoving ? "Removing…" : "Remove";
                return (
                  <li
                    key={id}
                    className="flex items-center justify-between gap-3 py-3"
                  >
                    <div className="min-w-0">
                      <p className="font-medium tabular-nums">{days}</p>
                      {reason && (
                        <p className="text-small wrap-anywhere text-ink-muted">
                          {reason}
                        </p>
                      )}
                    </div>
                    <Button
                      variant="secondary"
                      size="sm"
                      disabled={removal.isBusy}
                      focusableWhenDisabled
                      aria-label={`${action} ${days}`}
                      onClick={() => remove(id)}
                    >
                      {action}
                    </Button>
                  </li>
                );
              })}
            </ul>
          )}
          {/* Below the list, because the days it is about can be gone from it. */}
          {removal.error && <FormError message={removal.error} />}
        </section>
        <AddTimeOffForm employeeId={person.id} today={today} />
      </TeamPanelBody>
    </TeamPanel>
  );
}

function AddTimeOffForm({
  employeeId,
  today,
}: {
  employeeId: string;
  today: string;
}) {
  const { isBusy, error, clearError, send } = useTeamRequest();
  const [timeOffId, setTimeOffId] = useState(() => crypto.randomUUID());
  const form = useForm<TimeOffFormInput>({
    resolver: zodResolver(timeOffFormSchema(today), undefined, { raw: true }),
    defaultValues: { startsOn: "", endsOn: "", reason: "" },
    mode: "onTouched",
  });
  const { register, getValues, setValue } = form;
  const { errors } = form.formState;

  /** Most time off is one day, so the last day follows until it is chosen. */
  function fillLastDay() {
    const { startsOn, endsOn } = getValues();
    if (startsOn && !endsOn) setValue("endsOn", startsOn);
  }

  // Without a "max", Chrome lets a year have six digits, and "2026" followed by
  // the month becomes one long year.
  return (
    <form
      noValidate
      aria-labelledby="time-off-add"
      onSubmit={form.handleSubmit((typed) =>
        send(
          () => addTimeOff({ ...typed, timeOffId, employeeId }),
          "Time off added.",
          () => {
            form.reset();
            // The next days off are something new.
            setTimeOffId(crypto.randomUUID());
          },
        ),
      )}
      className="flex flex-col gap-4 rounded-panel border p-4"
    >
      <h3 id="time-off-add" className="font-medium">
        Add time off
      </h3>
      <div inert={isBusy} onChange={clearError} className="flex flex-col gap-4">
        <div className="grid items-start gap-4 sm:grid-cols-2">
          <Field label="First day off" error={errors.startsOn?.message}>
            {(field) => (
              <Input
                {...field}
                type="date"
                max={LAST_DAY}
                {...register("startsOn", {
                  onBlur: fillLastDay,
                  deps: "endsOn",
                })}
              />
            )}
          </Field>
          <Field label="Last day off" error={errors.endsOn?.message}>
            {(field) => (
              <Input
                {...field}
                type="date"
                min={today}
                max={LAST_DAY}
                {...register("endsOn")}
              />
            )}
          </Field>
        </div>
        <Field label="Reason (optional)" error={errors.reason?.message}>
          {(field) => (
            <Input {...field} autoComplete="off" {...register("reason")} />
          )}
        </Field>
      </div>
      {error && <FormError message={error} />}
      <Button
        type="submit"
        className="self-end"
        disabled={isBusy}
        focusableWhenDisabled
      >
        {isBusy ? "Adding…" : "Add time off"}
      </Button>
    </form>
  );
}
