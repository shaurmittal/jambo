import { PlusIcon } from "lucide-react";
import type { TeamMember } from "@/lib/domain/schedule-types";
import { formatDayLong } from "@/lib/time/format";
import { cn } from "@/lib/utils";
import { cellKey } from "./shift-editing";

type AddShiftTargetProps = {
  day: string;
  /** `null` for the open-shifts row. */
  person: TeamMember | null;
  /** With shifts in the cell there is no room for the plus sign. */
  isCellEmpty: boolean;
  onAdd: (day: string, employeeId: string | null) => void;
};

/**
 * The empty part of a cell in the grid. It is one button as big as the whole
 * cell, and the shifts lie on top of it.
 */
export function AddShiftTarget({
  day,
  person,
  isCellEmpty,
  onAdd,
}: AddShiftTargetProps) {
  const what = person ? `Add shift for ${person.fullName}` : "Add open shift";
  return (
    <button
      type="button"
      aria-label={`${what}, ${formatDayLong(day)}`}
      data-add-target={cellKey({
        day,
        employeeId: person && person.id,
      })}
      onClick={() => onAdd(day, person && person.id)}
      // The ring goes inside, or the next cell would cover part of it.
      className="group absolute inset-0 flex items-center justify-center -outline-offset-2 transition-colors duration-150 ease-out hover:bg-surface-inset"
    >
      <PlusIcon
        aria-hidden
        className={cn(
          "size-5 text-ink-muted opacity-0 transition-opacity duration-150 ease-out",
          // There is no hover on a touch screen, so the sign always shows.
          isCellEmpty &&
            "group-hover:opacity-100 group-focus-visible:opacity-100 pointer-coarse:opacity-100",
        )}
      />
    </button>
  );
}
