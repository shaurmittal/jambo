/** Where things are on the screen while a shift is being moved. */
import {
  pointerWithin,
  type CollisionDetection,
  type Modifier,
} from "@dnd-kit/core";

/**
 * The cell under the pointer. When the grid is wider than its card, some days
 * lie hidden under the names or past the edge of the card, and dnd-kit does not
 * know that. Nobody means to drop a shift on a day they cannot see.
 */
export const cellsInSight: CollisionDetection = (args) => {
  const hits = pointerWithin(args);
  const { pointerCoordinates, droppableContainers } = args;
  const cell = droppableContainers.find(({ id }) => id === hits[0]?.id)?.node
    .current;
  const names = cell?.closest("tr")?.querySelector("th");
  const card = cell?.closest('[role="region"]');
  if (!pointerCoordinates || !names || !card) return [];
  const { x } = pointerCoordinates;
  const isInSight =
    x >= names.getBoundingClientRect().right &&
    x <= card.getBoundingClientRect().right;
  return isInSight ? hits : [];
};

/** The padding of a cell, so a carried shift lines up with the ones in it. */
const CELL_PADDING = 6;

/** Puts the shift the keyboard carries in the cell it is on. */
export const carryToCell: Modifier = ({
  activatorEvent,
  draggingNodeRect,
  over,
  transform,
}) => {
  // On the server nothing is being moved, and there is no `KeyboardEvent`.
  if (!draggingNodeRect || !over) return transform;
  if (!(activatorEvent instanceof KeyboardEvent)) return transform;
  return {
    ...transform,
    x: over.rect.left + CELL_PADDING - draggingNodeRect.left,
    y: over.rect.top + CELL_PADDING - draggingNodeRect.top,
  };
};
