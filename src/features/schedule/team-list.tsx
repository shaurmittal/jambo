"use client";

import { PlusIcon } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { Button } from "@/components/ui/button";
import { EmptyState } from "@/components/ui/empty-state";
import { FormError } from "@/components/ui/form-error";
import type { TeamMember } from "@/lib/domain/schedule-types";
import { byRoleThenName } from "@/lib/domain/schedule-view";
import { firstName } from "@/lib/domain/shift-messages";
import { setEmployeeActive } from "./actions/team";
import { DeactivateDialog } from "./deactivate-dialog";
import { TeamPanel, TeamPanelBody } from "./team-panel";
import { TeamPerson } from "./team-person";
import type { TeamSheetProps } from "./team-sheet";
import { useTeamRequest } from "./use-team-request";

type TeamListProps = TeamSheetProps & {
  /**
   * The `data-team-control` that gets the keyboard, for example the Edit
   * button somebody came back from. It can be gone, and then the heading does.
   */
  focusOn: string | undefined;
  onAdd: () => void;
  onEdit: (employeeId: string) => void;
  onTimeOff: (employeeId: string) => void;
};

/** Everybody in the store: who works here now, and below them who left. */
export function TeamList({
  input,
  timeOff,
  currency,
  focusOn,
  onAdd,
  onEdit,
  onTimeOff,
}: TeamListProps) {
  const listRef = useRef<HTMLDivElement>(null);
  const headingRef = useRef<HTMLHeadingElement>(null);
  const reactivation = useTeamRequest();
  const [reactivatingId, setReactivatingId] = useState<string | null>(null);
  // The person is kept after closing, so the dialog does not go blank while it
  // fades.
  const [leaving, setLeaving] = useState<TeamMember | null>(null);
  const [isAsking, setIsAsking] = useState(false);
  // An object, so that going to the same button twice counts as a change.
  const [focus, setFocus] = useState(focusOn && { control: focusOn });

  const people = input.employees.toSorted(byRoleThenName);
  const active = people.filter(({ isActive }) => isActive);
  const deactivated = people.filter(({ isActive }) => !isActive);

  useEffect(() => {
    if (focus) placeFor(focus.control)?.focus();
  }, [focus]);

  /** The first of these controls that is there, or else the heading. */
  function placeFor(...controls: string[]): HTMLElement | null {
    for (const control of controls) {
      const found = listRef.current?.querySelector<HTMLElement>(
        `[data-team-control="${control}"]`,
      );
      if (found) return found;
    }
    return headingRef.current;
  }

  const personProps = (person: TeamMember) => ({
    person,
    rateCents: input.rates?.[person.id] ?? null,
    currency,
    timeOffCount: timeOff.filter(({ employeeId }) => employeeId === person.id)
      .length,
    onEdit: () => onEdit(person.id),
  });

  function reactivate(person: TeamMember) {
    setReactivatingId(person.id);
    reactivation.send(
      () => setEmployeeActive({ employeeId: person.id, isActive: true }),
      `${firstName(person.fullName)} is active again.`,
      () => setFocus({ control: `edit ${person.id}` }),
    );
  }

  return (
    <TeamPanel
      title="Team"
      description="Everyone you can put on the schedule. Only owners and managers see this list and the pay in it."
      headingRef={headingRef}
    >
      {people.length === 0 ? (
        <EmptyState
          title="Add your first person"
          message="Then you can plan shifts for them. They don't need a login."
          action={
            <Button onClick={onAdd}>
              <PlusIcon aria-hidden />
              Add person
            </Button>
          }
        />
      ) : (
        <TeamPanelBody>
          <div ref={listRef} className="flex flex-col gap-5">
            <Button
              className="self-start"
              data-team-control="add"
              onClick={onAdd}
            >
              <PlusIcon aria-hidden />
              Add person
            </Button>
            {active.length === 0 ? (
              <p className="text-body text-ink-muted">
                Nobody is active. Add somebody, or reactivate a person below.
              </p>
            ) : (
              <ul aria-label="Active" className="flex flex-col divide-y">
                {active.map((person) => (
                  <TeamPerson
                    key={person.id}
                    {...personProps(person)}
                    onTimeOff={() => onTimeOff(person.id)}
                    onDeactivate={() => {
                      setLeaving(person);
                      setIsAsking(true);
                    }}
                  />
                ))}
              </ul>
            )}
            {deactivated.length > 0 && (
              <section
                aria-labelledby="team-deactivated"
                className="flex flex-col"
              >
                <h3 id="team-deactivated" className="section-label">
                  Deactivated
                </h3>
                <ul className="flex flex-col divide-y">
                  {deactivated.map((person) => (
                    <TeamPerson
                      key={person.id}
                      {...personProps(person)}
                      isReactivating={
                        reactivation.isBusy && reactivatingId === person.id
                      }
                      onReactivate={() => reactivate(person)}
                    >
                      {reactivation.error && reactivatingId === person.id && (
                        <FormError message={reactivation.error} />
                      )}
                    </TeamPerson>
                  ))}
                </ul>
              </section>
            )}
          </div>
        </TeamPanelBody>
      )}
      {leaving && (
        <DeactivateDialog
          person={leaving}
          isOpen={isAsking}
          onClose={() => setIsAsking(false)}
          // By now the person is in the other group, or, after a "Keep", still
          // where they were. The dialog moves the keyboard without scrolling,
          // and the other group is at the bottom.
          finalFocus={() => {
            const place = placeFor(
              `reactivate ${leaving.id}`,
              `deactivate ${leaving.id}`,
            );
            place?.scrollIntoView({ block: "nearest" });
            return place;
          }}
        />
      )}
    </TeamPanel>
  );
}
