import type { FloorNow } from "@/lib/domain/floor-now";
import { ListNote, ListPanel, ListRow } from "./list-panel";
import type { Part } from "./part";
import type { ActivityRow } from "./read-parts";

type FloorPanelProps = { floor: Part<FloorNow>; activity: Part<ActivityRow[]> };

/** Who is on shift, and the last things that happened in the store. */
export function FloorPanel({ floor, activity }: FloorPanelProps) {
  return (
    <ListPanel id="floor-now" title="On the floor now">
      {floor.ok ? (
        <ListRow lead={floor.data.who}>{floor.data.text}</ListRow>
      ) : (
        <ListNote>
          Jambo couldn&apos;t load who is on. Reload the page.
        </ListNote>
      )}
      {activity.ok ? (
        activity.data.map(({ id, actor, text, ago, at }) => (
          <ListRow
            key={id}
            lead={actor}
            aside={<time dateTime={at}>{ago}</time>}
          >
            {text}
          </ListRow>
        ))
      ) : (
        <ListNote>
          Jambo couldn&apos;t load what happened today. Reload the page.
        </ListNote>
      )}
    </ListPanel>
  );
}
