import { CopyIcon } from "lucide-react";
import { ExplainedButton } from "@/components/ui/explained-button";
import { COPY_NEEDS_EMPTY_WEEK } from "@/lib/domain/copy-week";

type CopyWeekButtonProps = {
  /** Copying only fills an empty week. */
  hasShifts: boolean;
  isBusy: boolean;
  onCopy: () => void;
};

/** Fills an empty week with the shifts of the week before. */
export function CopyWeekButton({
  hasShifts,
  isBusy,
  onCopy,
}: CopyWeekButtonProps) {
  return (
    <ExplainedButton
      variant="secondary"
      whyOff={
        hasShifts
          ? {
              title: "Can't copy into this week",
              reason: COPY_NEEDS_EMPTY_WEEK,
            }
          : null
      }
      disabled={isBusy}
      focusableWhenDisabled
      onClick={onCopy}
    >
      <CopyIcon aria-hidden />
      {isBusy ? "Copying…" : "Copy last week"}
    </ExplainedButton>
  );
}
