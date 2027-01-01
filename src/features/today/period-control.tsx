"use client";

import { useRouter } from "next/navigation";
import { startTransition, useOptimistic } from "react";
import { SegmentedControl } from "@/components/ui/segmented-control";
import { parseKpiPeriod, type KpiPeriod } from "@/lib/domain/kpis";

const options: { value: KpiPeriod; label: string }[] = [
  { value: "today", label: "Today" },
  { value: "week", label: "Week" },
  { value: "month", label: "Month" },
];

/**
 * Which days the numbers cover. It is in the address, so a reload keeps it. The
 * choice shows at once and the numbers follow when the server has them.
 */
export function PeriodControl({ period }: { period: KpiPeriod }) {
  const router = useRouter();
  const [shown, setShown] = useOptimistic(period);
  return (
    <SegmentedControl
      aria-label="Period for the numbers"
      // Narrower on a phone, where the Ask button stands next to it.
      className="max-sm:*:px-3"
      options={options}
      value={shown}
      onValueChange={(value) => {
        const next = parseKpiPeriod(value);
        startTransition(() => {
          setShown(next);
          // Replace, so that Back leaves the page and not only the period.
          router.replace(
            next === "today" ? "/today" : `/today?period=${next}`,
            {
              scroll: false,
            },
          );
        });
      }}
    />
  );
}
