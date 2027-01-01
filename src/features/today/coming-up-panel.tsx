import Link from "next/link";
import { ListNote, ListPanel, ListRow } from "./list-panel";
import type { TodayData } from "./queries";

/** What is ahead, and what still has to be done for it. */
export function ComingUpPanel({ rows, isIncomplete }: TodayData["comingUp"]) {
  return (
    <ListPanel id="coming-up" title="Coming up">
      {rows.map(({ id, lead, text, scheduleWeek }) => (
        <ListRow key={id} lead={lead}>
          {text}
          {scheduleWeek && (
            <>
              {" "}
              <Link
                href={`/schedule?week=${scheduleWeek}`}
                className="rounded-sm font-medium text-brand underline-offset-4 hover:underline"
              >
                Plan next week
              </Link>
            </>
          )}
        </ListRow>
      ))}
      {isIncomplete ? (
        <ListNote>
          Jambo couldn&apos;t load all of this. Reload the page.
        </ListNote>
      ) : (
        rows.length === 0 && (
          <ListNote>Nothing out of the ordinary in the next 7 days.</ListNote>
        )
      )}
    </ListPanel>
  );
}
