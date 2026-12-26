import { TriangleAlertIcon } from "lucide-react";
import type { ComponentProps, Ref } from "react";
import { BearMark } from "@/components/bear-mark";
import { InfoPopover } from "@/components/ui/info-popover";
import type {
  PlannedShift,
  StoreScheduleSettings,
  TeamMember,
} from "@/lib/domain/schedule-types";
import type { ShiftView } from "@/lib/domain/schedule-view";
import { formatHours, formatTimeRange } from "@/lib/time/format";
import { cn } from "@/lib/utils";
import { describeShift, shiftProblems } from "./shift-text";

export type ShiftBlockProps = {
  view: ShiftView;
  /** `null` for an open shift. */
  person: TeamMember | null;
  /** The day the shift belongs to, such as "2026-12-26". */
  day: string;
  settings: StoreScheduleSettings;
  /** Whether to point out what is wrong, for people who can put it right. */
  showProblems: boolean;
  /** Opens the shift for editing. Left out for people who may not. */
  onEdit?: (shift: PlannedShift, day: string) => void;
  /**
   * While a shift is being moved there are two of it: "moving" is the empty
   * spot it came from, and "lifted" is the one that follows the pointer.
   */
  look?: "resting" | "moving" | "lifted";
  /** What `MovableShift` adds so the block can be picked up. */
  blockRef?: Ref<HTMLDivElement>;
  buttonProps?: ComponentProps<"button">;
};

/**
 * One shift. What each part means:
 *
 * - Fill: lilac is a normal shift, mustard with the bear came from Jambo, and
 *   no fill with the word "Open" has nobody in it.
 * - Edge: dashed (with the word "Draft") has not been posted to the team.
 *   Solid has.
 * - Neither, with a dashed edge and the word "Moving": it was picked up here.
 * - A triangle: something to look at. The sentences open from it.
 *
 * So no two kinds differ by color alone. For somebody who may edit it, the
 * whole block is a button. That button lies over the block and does not hold
 * the triangle, which sits on top of it: a button cannot hold another button.
 */
export function ShiftBlock({
  view,
  person,
  day,
  settings,
  showProblems,
  onEdit,
  look = "resting",
  blockRef,
  buttonProps,
}: ShiftBlockProps) {
  const { shift, paidMinutes } = view;
  const { timeZone } = settings;
  const isOpen = person === null;
  const isDraft = shift.status === "draft";
  const isMoving = look === "moving";
  const isFromJambo = shift.source === "jambo";
  const problems = showProblems ? shiftProblems(view, person, settings) : null;
  const hasErrors = problems !== null && problems.errors.length > 0;
  const hasWarnings = problems !== null && problems.warnings.length > 0;
  const description = describeShift(view, person, day, timeZone);

  return (
    <div
      ref={blockRef}
      data-slot="shift-block"
      className={cn(
        "relative flex flex-col gap-1 rounded-control border px-1.5 py-1.5 tabular-nums",
        isMoving ? "text-ink-muted" : "text-ink",
        isMoving
          ? "bg-surface-inset"
          : isOpen
            ? "bg-surface"
            : isFromJambo
              ? "bg-mustard"
              : "bg-lilac",
        isOpen || isDraft || isMoving
          ? "border-dashed border-ink-muted"
          : isFromJambo
            ? "border-mustard-ink/35"
            : "border-lilac-ink/35",
        onEdit && "transition-colors duration-150 ease-out hover:border-ink",
        look === "lifted" && "border-ink shadow-popover",
      )}
    >
      {onEdit && (
        <button
          type="button"
          {...buttonProps}
          data-shift-id={shift.id}
          onClick={() => onEdit(shift, day)}
          className={cn(
            "absolute -inset-px rounded-control",
            // Somebody came here from the warnings list. See `pointOut`.
            "data-pointed-out:outline-2 data-pointed-out:outline-offset-2 data-pointed-out:outline-ink",
            buttonProps?.className,
          )}
        >
          <span className="sr-only">Edit shift: {description}</span>
        </button>
      )}
      <div>
        {!onEdit && <p className="sr-only">{description}</p>}
        <div aria-hidden>
          {isOpen && <p className="text-caption font-semibold">Open</p>}
          <p className="text-chip">
            {formatTimeRange(shift.startsAt, shift.endsAt, timeZone)}
          </p>
        </div>
        {/* The marks share the second line, because the times often need the
            whole first one. */}
        <div className="flex flex-wrap items-center gap-1">
          <p aria-hidden className="text-caption whitespace-nowrap">
            {isMoving
              ? "Moving"
              : `${formatHours(paidMinutes)} h${isDraft ? " · Draft" : ""}`}
          </p>
          <div className="ml-auto flex items-center gap-1">
            {isFromJambo && <BearMark size={16} className="shrink-0" />}
            {hasWarnings && !hasErrors && (
              <WarningButton problems={problems.warnings} />
            )}
          </div>
        </div>
      </div>
      {hasErrors && (
        <ErrorButton problems={[...problems.errors, ...problems.warnings]} />
      )}
    </div>
  );
}

/** The triangle in the corner. The shift is allowed, but worth a look. */
function WarningButton({ problems }: { problems: string[] }) {
  const title =
    problems.length === 1 ? "Warning" : `${problems.length} warnings`;
  return (
    <InfoPopover
      title={title}
      content={<ProblemList problems={problems} />}
      trigger={
        <button
          type="button"
          aria-label={`${title}: ${problems.join(" ")}`}
          className="relative -mr-1 -mb-1 flex size-6 shrink-0 items-center justify-center rounded-full bg-mustard-tint text-mustard-ink"
        />
      }
    >
      <TriangleAlertIcon aria-hidden className="size-3.5" />
    </InfoPopover>
  );
}

/** For a shift that cannot stand, such as one of a person who has left. */
function ErrorButton({ problems }: { problems: string[] }) {
  return (
    <InfoPopover
      title="Reassign or delete"
      content={<ProblemList problems={problems} />}
      trigger={
        <button
          type="button"
          aria-label={`Reassign or delete: ${problems.join(" ")}`}
          className="relative flex min-h-6 items-center gap-1 rounded-md bg-danger-tint px-1.5 py-0.5 text-left text-caption font-medium text-danger-ink"
        />
      }
    >
      <TriangleAlertIcon aria-hidden className="size-3.5 shrink-0" />
      Reassign or delete
    </InfoPopover>
  );
}

function ProblemList({ problems }: { problems: string[] }) {
  return (
    <ul className="flex flex-col gap-2 text-small">
      {problems.map((problem) => (
        <li key={problem}>{problem}</li>
      ))}
    </ul>
  );
}
