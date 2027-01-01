import { Chip } from "@/components/ui/chip";
import type { StockFacts, StockStatus } from "@/lib/domain/stock";
import { statusWords } from "./stock-words";

const looks = {
  sold_out: "danger",
  sizes_out: "danger",
  slow: "warning",
  overstocked: "warning",
  in_stock: "success",
} as const satisfies Record<StockStatus, string>;

/** Where a style stands, in words. The color only repeats it. */
export function StatusChip({
  facts,
}: {
  facts: Pick<StockFacts, "status" | "sizesOut">;
}) {
  return (
    <Chip dot variant={looks[facts.status]}>
      {statusWords(facts)}
    </Chip>
  );
}
