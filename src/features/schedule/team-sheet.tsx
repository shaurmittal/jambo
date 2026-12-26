"use client";

import { UsersIcon } from "lucide-react";
import { useLayoutEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Sheet, SheetContent, SheetTrigger } from "@/components/ui/sheet";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import type { SavedTimeOff } from "@/lib/domain/time-off";
import { TeamForm } from "./team-form";
import { TeamList } from "./team-list";
import { TimeOffPanel } from "./time-off-panel";

/** Which page of the sheet is showing. */
type Page =
  /** `focusOn` is the control the keyboard goes to (see `TeamList`). */
  | { kind: "list"; focusOn?: string }
  | { kind: "add" }
  | { kind: "edit" | "time_off"; employeeId: string };

export type TeamSheetProps = {
  /** The page's data. The team part of it is the same for every week. */
  input: WeekViewInput;
  timeOff: readonly SavedTimeOff[];
  currency: string;
};

/**
 * The Team button and the sheet it opens: who works here, what they earn and
 * when they can work. Only for owners and managers.
 *
 * Its data came with the page, so there is nothing to wait for when it opens.
 */
export function TeamSheet({ input, timeOff, currency }: TeamSheetProps) {
  const [isOpen, setIsOpen] = useState(false);
  const [page, setPage] = useState<Page>({ kind: "list" });
  const isList = page.kind === "list";
  const person =
    "employeeId" in page
      ? input.employees.find(({ id }) => id === page.employeeId)
      : undefined;

  const showList = (focusOn?: string) => setPage({ kind: "list", focusOn });

  // Next.js keeps this page around, hidden, when somebody goes to another one.
  // Without this the sheet would still be open when they come back.
  useLayoutEffect(() => () => setIsOpen(false), []);

  return (
    <Sheet
      open={isOpen}
      onOpenChange={(nextOpen) => {
        if (nextOpen) showList();
        setIsOpen(nextOpen);
      }}
      // A click beside a form would throw away what was typed.
      disablePointerDismissal={!isList}
    >
      <SheetTrigger render={<Button variant="secondary" />}>
        <UsersIcon aria-hidden />
        Team
      </SheetTrigger>
      <SheetContent className="w-full max-w-none gap-0 overflow-hidden sm:w-120">
        {page.kind === "add" || (page.kind === "edit" && person) ? (
          <TeamForm
            person={person ?? null}
            input={input}
            currency={currency}
            onBack={() => showList(person ? `edit ${person.id}` : "add")}
            onSaved={(id) => showList(`edit ${id}`)}
          />
        ) : page.kind === "time_off" && person ? (
          <TimeOffPanel
            person={person}
            timeOff={timeOff.filter(
              ({ employeeId }) => employeeId === person.id,
            )}
            today={input.today}
            onBack={() => showList(`time-off ${person.id}`)}
          />
        ) : (
          <TeamList
            focusOn={isList ? page.focusOn : undefined}
            input={input}
            timeOff={timeOff}
            currency={currency}
            onAdd={() => setPage({ kind: "add" })}
            onEdit={(employeeId) => setPage({ kind: "edit", employeeId })}
            onTimeOff={(employeeId) =>
              setPage({ kind: "time_off", employeeId })
            }
          />
        )}
      </SheetContent>
    </Sheet>
  );
}
