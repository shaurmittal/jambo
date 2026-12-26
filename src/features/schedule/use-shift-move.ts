"use client";

import {
  KeyboardCode,
  KeyboardSensor,
  MouseSensor,
  TouchSensor,
  useSensor,
  useSensors,
  type Announcements,
  type CollisionDetection,
  type DragEndEvent,
  type DragStartEvent,
  type KeyboardCoordinateGetter,
  type Over,
} from "@dnd-kit/core";
import { useEffect, useRef, useState } from "react";
import { toast } from "sonner";
import type { PlannedShift } from "@/lib/domain/schedule-types";
import type { WeekView, WeekViewInput } from "@/lib/domain/schedule-view";
import {
  dropShift,
  isSameCell,
  moveRows,
  shiftCell,
  stepCell,
  type DropAnswer,
  type MoveDirection,
  type ShiftCell,
} from "@/lib/domain/shift-move";
import { cellsInSight } from "./move-geometry";
import {
  canceledText,
  droppedText,
  overText,
  pickedUpText,
  type MovedBy,
  type MovePlace,
} from "./move-text";
import { cellKey } from "./shift-editing";
import { shiftProblems } from "./shift-text";

/** A press that moves less than this is a click, and opens the dialog. */
const MOUSE = { activationConstraint: { distance: 6 } };
/**
 * On a touch screen a swipe has to scroll the grid, so a shift is picked up by
 * holding it. A finger that moves before the time is up is scrolling.
 */
const TOUCH = { activationConstraint: { delay: 250, tolerance: 8 } };
/** Tab would leave the shift behind in mid-air, so it cancels like Escape. */
const KEYS = {
  start: [KeyboardCode.Space],
  end: [KeyboardCode.Space, KeyboardCode.Enter],
  cancel: [KeyboardCode.Esc, KeyboardCode.Tab],
};
const DIRECTIONS: Partial<Record<string, MoveDirection>> = {
  [KeyboardCode.Left]: "left",
  [KeyboardCode.Right]: "right",
  [KeyboardCode.Up]: "up",
  [KeyboardCode.Down]: "down",
};
const REFUSED_TOAST = "move-refused";

export type Moving = {
  shift: PlannedShift;
  by: MovedBy;
  /** Where the arrow keys have brought it. For a pointer, where it started. */
  cell: ShiftCell;
};

type ShiftMoveOptions = {
  view: WeekView;
  input: WeekViewInput;
  onMove: (shift: PlannedShift) => void;
};

/**
 * Moving a shift with the mouse, a finger or the keyboard, all three through
 * dnd-kit. What a drop does is decided by `dropShift`. This connects the two,
 * and finds the words for it.
 */
export function useShiftMove({ view, input, onMove }: ShiftMoveOptions) {
  const { timeZone } = input.settings;
  const [moving, setMoving] = useState<Moving | null>(null);
  // The keyboard goes from cell to cell, not from point to point. This is the
  // cell it is on, for keys that come faster than the page is drawn.
  const keyboardCell = useRef<ShiftCell | null>(null);
  const lastSaidCell = useRef<ShiftCell | null>(null);

  const shiftOf = (id: string | number) =>
    input.shifts.find((shift) => shift.id === id);
  const personOf = (employeeId: string | null) =>
    input.employees.find(({ id }) => id === employeeId) ?? null;
  const placeOf = (cell: ShiftCell | null): MovePlace | null =>
    cell && { day: cell.day, person: personOf(cell.employeeId) };

  const cellUnder = (over: Over | null): ShiftCell | null => {
    if (keyboardCell.current) return keyboardCell.current;
    const data: { cell?: ShiftCell } | undefined = over?.data.current;
    return data?.cell ?? null;
  };
  const answerFor = (
    shift: PlannedShift,
    cell: ShiftCell | null,
  ): DropAnswer =>
    cell ? dropShift(shift, cell, input) : { kind: "unchanged" };

  /**
   * Takes an arrow key to the next cell and scrolls that into view.
   *
   * It gives dnd-kit no coordinates back. With coordinates, dnd-kit scrolls by
   * its own guess of what is out of view. It does not know about the names and
   * the top bar that lie over the grid, and it left the shift beside its cell.
   */
  const coordinateGetter: KeyboardCoordinateGetter = (event, { context }) => {
    const direction = DIRECTIONS[event.code];
    const from = keyboardCell.current;
    if (!direction || !from) return;
    // At the edge too, or the key would scroll the page instead.
    event.preventDefault();
    const cell = stepCell(from, direction, moveRows(view));
    const node = cell && context.droppableContainers.getNodeFor(cellKey(cell));
    if (!cell || !node) return;
    keyboardCell.current = cell;
    setMoving((now) => now && { ...now, cell });
    // Instant, because the next key can come before a smooth scroll is done.
    node.scrollIntoView({
      behavior: "instant",
      block: "nearest",
      inline: "nearest",
    });
  };

  const sensors = useSensors(
    useSensor(MouseSensor, MOUSE),
    useSensor(TouchSensor, TOUCH),
    useSensor(KeyboardSensor, { keyboardCodes: KEYS, coordinateGetter }),
  );

  /** With the keyboard the cell is known. Only a pointer has to be looked up. */
  const collisionDetection: CollisionDetection = (args) =>
    moving?.by === "keyboard"
      ? [{ id: cellKey(moving.cell) }]
      : cellsInSight(args);

  function onDragStart({ active, activatorEvent }: DragStartEvent) {
    const shift = shiftOf(active.id);
    if (!shift) return;
    const by = activatorEvent instanceof KeyboardEvent ? "keyboard" : "pointer";
    const cell = shiftCell(shift, timeZone);
    keyboardCell.current = by === "keyboard" ? cell : null;
    lastSaidCell.current = cell;
    toast.dismiss(REFUSED_TOAST);
    setMoving({ shift, by, cell });
  }

  function onDragEnd({ active, over }: DragEndEvent) {
    setMoving(null);
    const shift = shiftOf(active.id);
    if (!shift) return;
    const cell = cellUnder(over);
    const answer = answerFor(shift, cell);
    if (answer.kind === "moved") onMove(answer.shift);
    if (answer.kind === "refused" && cell) {
      const { errors } = shiftProblems(
        { errors: answer.errors, warnings: [] },
        personOf(cell.employeeId),
        input.settings,
      );
      toast.error(errors.join(" "), { id: REFUSED_TOAST });
    }
  }

  // dnd-kit calls these right after the functions above, for screen readers.
  const announcements: Announcements = {
    onDragStart({ active }) {
      const shift = shiftOf(active.id);
      if (!shift) return;
      const by = keyboardCell.current ? "keyboard" : "pointer";
      return pickedUpText(shift, personOf(shift.employeeId), by, timeZone);
    },
    onDragOver({ over }) {
      const cell = cellUnder(over);
      const said = lastSaidCell.current;
      // Picking up already said where the shift is. Saying it again would cut
      // that sentence off.
      if (cell && said && isSameCell(cell, said)) return;
      lastSaidCell.current = cell;
      return overText(placeOf(cell));
    },
    onDragEnd({ active, over }) {
      const shift = shiftOf(active.id);
      if (!shift) return;
      const cell = cellUnder(over);
      return droppedText(answerFor(shift, cell), placeOf(cell), input);
    },
    onDragCancel({ active }) {
      const shift = shiftOf(active.id);
      return shift && canceledText(shift, personOf(shift.employeeId), timeZone);
    },
  };

  useCancelOnPress(moving?.by === "keyboard");

  return {
    /** What is being moved right now, or `null`. */
    moving,
    /**
     * Whether to draw the shift that is carried. In the cell it came from, the
     * keyboard has not carried it anywhere yet.
     */
    isCarried:
      moving !== null &&
      (moving.by === "pointer" ||
        !isSameCell(moving.cell, shiftCell(moving.shift, timeZone))),
    movingPlace: moving && placeOf(moving.cell),
    personOf,
    dndProps: {
      sensors,
      collisionDetection,
      onDragStart,
      onDragEnd,
      onDragCancel: () => setMoving(null),
      announcements,
    },
  };
}

/**
 * A mouse press anywhere ends a move with the keyboard, before whatever was
 * pressed does its work. dnd-kit has no function for this, only the key.
 */
function useCancelOnPress(isOn: boolean) {
  useEffect(() => {
    if (!isOn) return;
    const cancel = () => {
      document.dispatchEvent(
        new KeyboardEvent("keydown", { code: KeyboardCode.Esc }),
      );
    };
    window.addEventListener("pointerdown", cancel, true);
    return () => window.removeEventListener("pointerdown", cancel, true);
  }, [isOn]);
}
