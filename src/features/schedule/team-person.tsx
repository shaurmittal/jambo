import type { ReactNode } from "react";
import { Button } from "@/components/ui/button";
import { Chip } from "@/components/ui/chip";
import type { TeamMember } from "@/lib/domain/schedule-types";
import { formatMoney } from "@/lib/money/format";
import { InitialCircle } from "./initial-circle";

type TeamPersonProps = {
  person: TeamMember;
  /** `null` when nobody has typed in their pay yet. */
  rateCents: number | null;
  currency: string;
  timeOffCount: number;
  onEdit: () => void;
  onTimeOff?: () => void;
  onDeactivate?: () => void;
  onReactivate?: () => void;
  isReactivating?: boolean;
  /** Something to say about this person, below their buttons. */
  children?: ReactNode;
};

/** One person in the team list, with what can be done. */
export function TeamPerson({
  person,
  rateCents,
  currency,
  timeOffCount,
  onEdit,
  onTimeOff,
  onDeactivate,
  onReactivate,
  isReactivating = false,
  children,
}: TeamPersonProps) {
  const { id, fullName, roleTitle, color, isActive, maxWeeklyHours } = person;

  return (
    <li className="flex gap-3 py-4 first:pt-3 last:pb-0">
      <InitialCircle name={fullName} color={color} className="size-9" />
      <div className="flex min-w-0 flex-1 flex-col gap-2.5">
        <div className="flex flex-wrap items-start justify-between gap-x-4 gap-y-1">
          <div className="min-w-0">
            <p className="font-medium wrap-anywhere">{fullName}</p>
            <p className="text-small wrap-anywhere text-ink-muted">
              {roleTitle}
            </p>
            {!isActive && <Chip className="mt-1.5">Deactivated</Chip>}
          </div>
          <div className="text-small tabular-nums sm:text-right">
            <p>
              {rateCents === null
                ? "No rate yet"
                : `${formatMoney(rateCents, currency, { cents: "always" })} / h`}
            </p>
            <p className="text-ink-muted">Up to {maxWeeklyHours} h a week</p>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <PersonButton
            control={`edit ${id}`}
            text="Edit"
            whose={fullName}
            onClick={onEdit}
          />
          {onTimeOff && (
            <PersonButton
              control={`time-off ${id}`}
              text={
                timeOffCount > 0 ? `Time off (${timeOffCount})` : "Time off"
              }
              whose={`for ${fullName}`}
              onClick={onTimeOff}
            />
          )}
          {onDeactivate && (
            <PersonButton
              control={`deactivate ${id}`}
              text="Deactivate"
              whose={fullName}
              onClick={onDeactivate}
            />
          )}
          {onReactivate && (
            <PersonButton
              control={`reactivate ${id}`}
              text={isReactivating ? "Reactivating…" : "Reactivate"}
              whose={fullName}
              onClick={onReactivate}
              disabled={isReactivating}
            />
          )}
        </div>
        {children}
      </div>
    </li>
  );
}

function PersonButton({
  control,
  text,
  whose,
  ...props
}: {
  /** How `TeamList` finds this button again, to put the keyboard on it. */
  control: string;
  text: string;
  /** Tells a screen reader which of the many "Edit" buttons this is. */
  whose: string;
  disabled?: boolean;
  onClick: () => void;
}) {
  return (
    <Button
      variant="secondary"
      size="sm"
      focusableWhenDisabled
      data-team-control={control}
      aria-label={`${text} ${whose}`}
      {...props}
    >
      {text}
    </Button>
  );
}
