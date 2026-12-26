/**
 * Finding a shift that is on screen.
 *
 * The page holds the grid and the phone view at once and hides one of them, so
 * a shift can be there twice and only the one that is on screen counts.
 */

/** The first of these places that is on screen, by CSS selector. */
export function findOnScreen(
  board: HTMLElement | null,
  places: readonly string[],
): HTMLElement | null {
  for (const place of places) {
    const found = [...(board?.querySelectorAll<HTMLElement>(place) ?? [])];
    const visible = found.find((el) => el.getClientRects().length > 0);
    if (visible) return visible;
  }
  return null;
}

/** The button of one shift. See `ShiftBlock`. */
export const shiftPlace = (shiftId: string) => `[data-shift-id="${shiftId}"]`;

/**
 * Brings a shift into view and gives it a ring until the keyboard leaves it.
 * The browser only draws its own ring for people who use the keyboard, and
 * somebody who clicked on a warning wants to see which shift it was about.
 *
 * It does not move the keyboard itself: the caller hands the shift to the panel
 * that is closing, which does.
 */
export function pointOut(shift: HTMLElement) {
  shift.scrollIntoView({ block: "center", inline: "center" });
  shift.dataset.pointedOut = "";
  shift.addEventListener("blur", () => delete shift.dataset.pointedOut, {
    once: true,
  });
}
