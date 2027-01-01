"use client";

import { UsersRoundIcon } from "lucide-react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import { coverageReport } from "@/lib/domain/coverage-report";
import { checkCoverage } from "./actions/coverage";
import { useRequest } from "./use-request";

/**
 * Looks for hours that are short of people, and has Jambo suggest who could
 * fill them. What it finds shows up in the "Jambo suggests" strip. The toast
 * says what happened, also when the answer is "nothing".
 */
export function CheckCoverageButton({ weekStart }: { weekStart: string }) {
  const { isBusy, send } = useRequest();

  const check = () =>
    send(
      () => checkCoverage({ weekStart }),
      (result) => {
        if (result.ok) toast.success(coverageReport(result));
        else toast.error(result.error);
      },
    );

  return (
    <Button
      variant="secondary"
      disabled={isBusy}
      focusableWhenDisabled
      onClick={check}
    >
      <UsersRoundIcon aria-hidden />
      {isBusy ? "Checking…" : "Check coverage"}
    </Button>
  );
}
