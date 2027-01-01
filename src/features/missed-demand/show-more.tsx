import { Button } from "@/components/ui/button";

type ShowMoreProps = {
  shown: number;
  total: number;
  onShowMore: () => void;
};

/** Under a list that is cut short. Nothing at all once everything is shown. */
export function ShowMore({ shown, total, onShowMore }: ShowMoreProps) {
  if (shown >= total) return null;
  return (
    <div className="flex flex-wrap items-center gap-3 px-(--card-spacing)">
      <Button variant="secondary" size="sm" onClick={onShowMore}>
        Show more
      </Button>
      <span className="text-small text-ink-muted tabular-nums">
        {shown} of {total} shown
      </span>
    </div>
  );
}
