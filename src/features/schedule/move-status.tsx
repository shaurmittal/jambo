import type { PlannedShift, TeamMember } from "@/lib/domain/schedule-types";
import { cellName, movingText, type MovePlace } from "./move-text";

/**
 * What the keyboard is moving, where it is now, and the keys. It stays at the
 * bottom of the window, so it is in view however far the grid has scrolled and
 * nothing on the page shifts when it appears.
 *
 * Screen readers get the same news from the announcements, so not from here.
 */
export function MoveStatus({
  shift,
  person,
  place,
  timeZone,
}: {
  shift: PlannedShift;
  person: TeamMember | null;
  place: MovePlace;
  timeZone: string;
}) {
  return (
    <div
      aria-hidden
      data-slot="move-status"
      className="pointer-events-none fixed inset-x-4 bottom-4 z-50 flex justify-center"
    >
      <div className="flex flex-wrap items-center gap-x-4 gap-y-1 rounded-panel bg-ink px-4 py-2.5 text-small text-surface shadow-popover">
        <p>
          <span className="font-medium">
            {movingText(shift, person, timeZone)}
          </span>
          {" → "}
          {cellName(place.day, place.person)}
        </p>
        <p className="flex items-center gap-3 text-caption">
          <span>
            <Key>Arrows</Key> move
          </span>
          <span>
            <Key>Space</Key> drop
          </span>
          <span>
            <Key>Esc</Key> cancel
          </span>
        </p>
      </div>
    </div>
  );
}

function Key({ children }: { children: string }) {
  return (
    <kbd className="rounded-md border border-surface px-1.5 py-0.5 font-sans">
      {children}
    </kbd>
  );
}
