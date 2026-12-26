"use client";

import { DndContext, DragOverlay } from "@dnd-kit/core";
import {
  useId,
  useLayoutEffect,
  useRef,
  type ReactNode,
  type RefObject,
} from "react";
import type { PlannedShift } from "@/lib/domain/schedule-types";
import type { WeekView, WeekViewInput } from "@/lib/domain/schedule-view";
import { paidMinutes, shiftDay } from "@/lib/domain/shifts";
import { carryToCell } from "./move-geometry";
import { MoveStatus } from "./move-status";
import { MOVE_INSTRUCTIONS } from "./move-text";
import { ShiftBlock } from "./shift-block";
import { useShiftMove } from "./use-shift-move";

type ShiftMoverProps = {
  view: WeekView;
  input: WeekViewInput;
  /** Saves a shift in its new place. */
  onMove: (shift: PlannedShift) => void;
  /** The grid, with `MovableShift`s in `DropCell`s. */
  children: ReactNode;
};

/** Lets the shifts in the grid be moved. Staff get the grid without it. */
export function ShiftMover({ view, input, onMove, children }: ShiftMoverProps) {
  // Without an id of its own, dnd-kit counts, and the server and the browser
  // do not count alike.
  const id = useId();
  const gridRef = useRef<HTMLDivElement>(null);
  const keepFocusOn = useKeepFocus(gridRef, input);
  const { moving, isCarried, movingPlace, personOf, dndProps } = useShiftMove({
    view,
    input,
    onMove(shift) {
      if (moving?.by === "keyboard") keepFocusOn(shift.id);
      onMove(shift);
    },
  });
  const { announcements, ...handlers } = dndProps;
  const { settings } = input;

  return (
    <DndContext
      id={id}
      {...handlers}
      accessibility={{
        announcements,
        screenReaderInstructions: { draggable: MOVE_INSTRUCTIONS },
        // `useKeepFocus` does this, also when the server says no later.
        restoreFocus: false,
      }}
    >
      <div ref={gridRef}>{children}</div>
      {/* No flight back at the end: the shift is in its new cell at once. */}
      <DragOverlay
        dropAnimation={null}
        modifiers={[carryToCell]}
        transition={(event) =>
          event instanceof KeyboardEvent
            ? "transform 150ms ease-out"
            : undefined
        }
      >
        {moving && isCarried && (
          <div aria-hidden className="cursor-grabbing">
            <ShiftBlock
              view={{
                shift: moving.shift,
                paidMinutes: paidMinutes(moving.shift),
                errors: [],
                warnings: [],
              }}
              person={personOf(moving.shift.employeeId)}
              day={shiftDay(moving.shift, settings.timeZone)}
              settings={settings}
              showProblems={false}
              look="lifted"
            />
          </div>
        )}
      </DragOverlay>
      {moving?.by === "keyboard" && movingPlace && (
        <MoveStatus
          shift={moving.shift}
          person={personOf(moving.shift.employeeId)}
          place={movingPlace}
          timeZone={settings.timeZone}
        />
      )}
    </DndContext>
  );
}

/**
 * Keeps the keyboard on a shift that changes cells. The browser drops the focus
 * when the block leaves its old cell, and again if the server says no and the
 * block goes back.
 */
function useKeepFocus(
  gridRef: RefObject<HTMLElement | null>,
  input: WeekViewInput,
) {
  const shiftId = useRef<string | null>(null);

  useLayoutEffect(() => {
    if (shiftId.current === null) return;
    const block = gridRef.current?.querySelector<HTMLElement>(
      `[data-shift-id="${shiftId.current}"]`,
    );
    const { activeElement } = document;
    if (activeElement === document.body) block?.focus();
    // The person went on to something else, so leave them there.
    else if (activeElement !== block) shiftId.current = null;
  }, [gridRef, input]);

  return (id: string) => {
    shiftId.current = id;
  };
}
