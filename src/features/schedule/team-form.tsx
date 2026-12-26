"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRef } from "react";
import { useForm } from "react-hook-form";
import { Button } from "@/components/ui/button";
import { FormError } from "@/components/ui/form-error";
import {
  availabilityForm,
  openAvailability,
} from "@/lib/domain/availability-form";
import type { TeamMember } from "@/lib/domain/schedule-types";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import { firstName } from "@/lib/domain/shift-messages";
import { formatRateInput } from "@/lib/money/parse";
import { saveEmployee } from "./actions/team";
import { AvailabilityFields } from "./availability-fields";
import { TeamFields } from "./team-fields";
import { TeamPanel, TeamPanelBody } from "./team-panel";
import { employeeFormSchema, type EmployeeFormInput } from "./team-schema";
import { useTeamRequest } from "./use-team-request";

type TeamFormProps = {
  /** `null` adds somebody new. */
  person: TeamMember | null;
  input: WeekViewInput;
  currency: string;
  onBack: () => void;
  onSaved: (id: string) => void;
};

/**
 * Add a person, or change one. After a no from the server the form stays, with
 * everything still in it.
 */
export function TeamForm({
  person,
  input,
  currency,
  onBack,
  onSaved,
}: TeamFormProps) {
  const headingRef = useRef<HTMLHeadingElement>(null);
  const { isBusy, error, clearError, send } = useTeamRequest();
  const form = useForm<EmployeeFormInput, unknown, EmployeeFormInput>({
    // "raw": the server gets what was typed and turns it into cents and hours
    // itself, with the same schema.
    resolver: zodResolver(employeeFormSchema, undefined, { raw: true }),
    defaultValues: startingFields(person, input),
    // Not while a rate is half typed.
    mode: "onTouched",
  });

  return (
    <TeamPanel
      title={person ? `Edit ${person.fullName}` : "Add a person"}
      description={
        person
          ? "Changes count in every week. A new rate changes the cost of past weeks too."
          : "They don't need a login. You can put them on the schedule once they're saved."
      }
      onBack={onBack}
      headingRef={headingRef}
    >
      <form
        noValidate
        onSubmit={form.handleSubmit((typed) =>
          send(
            () =>
              saveEmployee({
                ...typed,
                employeeId: person && person.id,
              }),
            person
              ? `${firstName(typed.fullName)}'s details are saved.`
              : `${firstName(typed.fullName)} is added.`,
            onSaved,
          ),
        )}
        className="flex min-h-0 flex-1 flex-col"
      >
        <TeamPanelBody>
          {/* While it is being sent, nothing here can be changed. */}
          <div
            inert={isBusy}
            onChange={clearError}
            className="flex flex-col gap-5"
          >
            <TeamFields form={form} currency={currency} />
            <AvailabilityFields form={form} weekStart={input.weekStart} />
          </div>
        </TeamPanelBody>
        <div className="flex flex-col gap-3 border-t p-5">
          {error && <FormError message={error} />}
          <div className="flex justify-end gap-2">
            <Button variant="secondary" onClick={onBack}>
              Cancel
            </Button>
            <Button type="submit" disabled={isBusy} focusableWhenDisabled>
              {isBusy ? "Saving…" : person ? "Save changes" : "Add person"}
            </Button>
          </div>
        </div>
      </form>
    </TeamPanel>
  );
}

/** What the fields hold when the form opens. */
function startingFields(
  person: TeamMember | null,
  { rates, availability, openingHours }: WeekViewInput,
): EmployeeFormInput {
  if (!person) {
    return {
      fullName: "",
      roleTitle: "",
      hourlyRate: "",
      maxWeeklyHours: "",
      color: "lilac",
      availability: openAvailability(openingHours),
    };
  }
  const rate = rates?.[person.id];
  return {
    fullName: person.fullName,
    roleTitle: person.roleTitle,
    // Somebody can be on the team without a rate. Then it has to be typed now.
    hourlyRate: rate === undefined ? "" : formatRateInput(rate),
    maxWeeklyHours: String(person.maxWeeklyHours),
    color: person.color,
    availability: availabilityForm(
      availability.filter(({ employeeId }) => employeeId === person.id),
      openingHours,
    ),
  };
}
