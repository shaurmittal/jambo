import { TriangleAlertIcon } from "lucide-react";
import { Chip } from "@/components/ui/chip";
import type { EmployeeRow } from "@/lib/domain/schedule-view";
import { formatHours } from "@/lib/time/format";
import { InitialCircle } from "./initial-circle";

/** Who a row is about, and how full their week is: "37.5 / 40 h". */
export function EmployeeHeading({ row }: { row: EmployeeRow }) {
  const { employee, isDeactivated, isOverMax, weekPaidMinutes } = row;
  const hours = formatHours(weekPaidMinutes);
  const max = employee.maxWeeklyHours;

  return (
    <div className="flex items-start gap-2 min-[1400px]:gap-2.5">
      <InitialCircle
        name={employee.fullName}
        color={employee.color}
        className="size-7 min-[1400px]:size-8"
      />
      <div className="flex min-w-0 flex-col items-start">
        <span className="font-medium text-ink">{employee.fullName}</span>
        <span className="text-caption text-ink-muted">
          {employee.roleTitle}
        </span>
        <span className="mt-0.5 text-caption tabular-nums">
          <span className="sr-only">
            {hours} of {max} hours this week
            {isOverMax && ", over the maximum"}
          </span>
          <span aria-hidden>
            {isOverMax ? (
              <span className="inline-flex items-center gap-1 rounded-full bg-mustard-tint px-1.5 text-mustard-ink">
                <TriangleAlertIcon className="size-3" />
                {hours} / {max} h
              </span>
            ) : (
              <span className="text-ink-muted">
                {hours} / {max} h
              </span>
            )}
          </span>
        </span>
        {isDeactivated && <Chip className="mt-1">Deactivated</Chip>}
      </div>
    </div>
  );
}
