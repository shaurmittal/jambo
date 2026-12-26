import { CheckIcon, PencilLineIcon, RefreshCwIcon } from "lucide-react";
import { Chip } from "@/components/ui/chip";
import { weekStatusLabel, type WeekStatus } from "@/lib/domain/schedule-status";

/** Each status has its own icon as well as its own color and words. */
const looks = {
  draft: { variant: "neutral", icon: <PencilLineIcon /> },
  posted: { variant: "success", icon: <CheckIcon /> },
  posted_with_changes: { variant: "warning", icon: <RefreshCwIcon /> },
} as const;

/** Whether the team has this week: "Draft", "Posted" or what changed since. */
export function WeekStatusChip({ status }: { status: WeekStatus }) {
  const { variant, icon } = looks[status.kind];
  return (
    <Chip variant={variant} icon={icon}>
      {weekStatusLabel(status)}
    </Chip>
  );
}
