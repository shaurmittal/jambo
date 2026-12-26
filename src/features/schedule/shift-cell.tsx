"use client";

import { useDroppable } from "@dnd-kit/core";
import type { TeamMember } from "@/lib/domain/schedule-types";
import type {
  DayView,
  ShiftView,
  WeekViewInput,
} from "@/lib/domain/schedule-view";
import type { ShiftCell as CellPlace } from "@/lib/domain/shift-move";
import { AddShiftTarget } from "./add-shift-target";
import { DayCell, type DayCellProps } from "./day-cells";
import { MovableShift } from "./movable-shift";
import { ShiftBlock } from "./shift-block";
import { cellKey, type ShiftEditing } from "./shift-editing";
import { TimeOffBlock } from "./time-off-block";

type ShiftCellProps = {
  view: DayView;
  /** `null` for the open-shifts row. */
  person: TeamMember | null;
  shifts: ShiftView[];
  isTimeOff?: boolean;
  /** Whether a new shift can be planned here. */
  canAdd?: boolean;
  settings: WeekViewInput["settings"];
  /** Whether to point out problems. */
  showProblems: boolean;
  /** `null` for people who may only look. */
  editing: ShiftEditing | null;
};

/**
 * One person's shifts of one day. For somebody who can edit, its empty part
 * adds a shift, its shifts can be moved, and others can be dropped on it.
 */
export function ShiftCell({
  view,
  person,
  shifts,
  isTimeOff = false,
  canAdd = true,
  settings,
  showProblems,
  editing,
}: ShiftCellProps) {
  const { day } = view;
  const Block = editing ? MovableShift : ShiftBlock;
  const content = (
    <>
      {isTimeOff && <TimeOffBlock />}
      {shifts.map((shift) => (
        <Block
          key={shift.shift.id}
          view={shift}
          person={person}
          day={day}
          settings={settings}
          showProblems={showProblems}
          onEdit={editing?.onEdit}
        />
      ))}
    </>
  );
  if (!editing) return <DayCell view={view}>{content}</DayCell>;

  return (
    <DropCell
      view={view}
      cell={{ day, employeeId: person && person.id }}
      addTarget={
        canAdd && (
          <AddShiftTarget
            day={day}
            person={person}
            isCellEmpty={shifts.length === 0}
            onAdd={editing.onAdd}
          />
        )
      }
    >
      {content}
    </DropCell>
  );
}

/**
 * Every cell takes a drop, days off too. What is not allowed is refused after
 * the drop, with the reason. A cell that did nothing would leave the owner
 * guessing.
 */
function DropCell({
  cell,
  ...props
}: Omit<DayCellProps, "ref" | "isTarget"> & { cell: CellPlace }) {
  const { setNodeRef, isOver } = useDroppable({
    id: cellKey(cell),
    data: { cell },
  });
  return (
    <DayCell
      {...props}
      ref={setNodeRef}
      isTarget={isOver}
      // When the keyboard brings a shift here, the cell is scrolled clear of
      // the top bar and of the line at the bottom that says what is moving.
      className="scroll-mt-16 scroll-mb-20"
    />
  );
}
