"use client";

import { useDraggable } from "@dnd-kit/core";
import type { KeyboardEvent } from "react";
import { ShiftBlock, type ShiftBlockProps } from "./shift-block";

/**
 * A shift that can be dragged, or picked up with Space. A click or Enter still
 * opens it for editing. Only inside `ShiftMover`.
 */
export function MovableShift(props: ShiftBlockProps) {
  const { setNodeRef, setActivatorNodeRef, listeners, attributes, isDragging } =
    useDraggable({ id: props.view.shift.id });

  function onKeyDown(event: KeyboardEvent) {
    // A key that is held down repeats. Without this, holding Space would pick
    // the shift up and drop it again, over and over, and a held Enter that
    // dropped it would then open the dialog.
    if (event.repeat && (event.code === "Space" || event.code === "Enter")) {
      event.preventDefault();
      event.nativeEvent.stopImmediatePropagation();
      return;
    }
    // While the shift is being moved, Enter drops it. It must never open the
    // dialog then, not even in the instant before dnd-kit starts to listen.
    if (isDragging) event.preventDefault();
    listeners?.onKeyDown(event);
  }

  return (
    <ShiftBlock
      {...props}
      look={isDragging ? "moving" : "resting"}
      blockRef={setNodeRef}
      buttonProps={{
        ...listeners,
        ref: setActivatorNodeRef,
        "aria-describedby": attributes["aria-describedby"],
        onKeyDown,
        // Firefox presses a button when Space comes up, whatever happened when
        // it went down.
        onKeyUp: (event) => {
          if (event.code === "Space") event.preventDefault();
        },
        // Holding a finger on a shift picks it up, so no menu or selection.
        className:
          "cursor-grab touch-manipulation select-none [-webkit-touch-callout:none]",
      }}
    />
  );
}
