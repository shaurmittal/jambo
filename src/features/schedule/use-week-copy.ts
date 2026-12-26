"use client";

import { useState } from "react";
import { toast } from "sonner";
import type { NoticeKind } from "@/components/ui/notice";
import { weekCopyReport } from "@/lib/domain/copy-report";
import type { WeekViewInput } from "@/lib/domain/schedule-view";
import { copyLastWeek } from "./actions/week";
import { useRequest } from "./use-request";

export type CopyNotice = { kind: NoticeKind; text: string };

/**
 * "Copy last week". Nothing is shown before the server has answered, because
 * only the server knows what was copied and what was skipped. The report then
 * stays until it is dismissed or the page goes to another week.
 */
export function useWeekCopy({
  weekStart,
  employees,
}: Pick<WeekViewInput, "weekStart" | "employees">) {
  const { isBusy, send } = useRequest();
  const [notice, setNotice] = useState<CopyNotice | null>(null);

  function copy() {
    const isSent = send(
      () => copyLastWeek({ weekStart }),
      (result, isOnPage) => {
        if (result.ok) {
          setNotice({
            kind: result.copied > 0 ? "success" : "warning",
            text: weekCopyReport(result, employees),
          });
        } else if (isOnPage) {
          setNotice({ kind: "danger", text: result.error });
        } else {
          toast.error(result.error);
        }
      },
    );
    if (isSent) setNotice(null);
  }

  return { isBusy, notice, copy, dismiss: () => setNotice(null) };
}
