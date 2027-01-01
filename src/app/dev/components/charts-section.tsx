import { BarList } from "@/components/charts/bar-list";
import { MiniBars } from "@/components/charts/mini-bars";
import { Sparkline } from "@/components/charts/sparkline";
import { TargetBar } from "@/components/charts/target-bar";
import { TrafficLine } from "@/components/charts/traffic-line";
import { Section } from "./section";

const line = [41, 44, 40, 46, 52, 49, 45, 43, 47, 44, 50, 55, 51, 58];
const hours = [6, 8, 13, 14, 14, 13, 11, 9, 6, 4].map((value, index) => ({
  time: `${10 + index}:00`,
  value,
}));

/** Every chart, with made-up numbers. */
export function ChartsSection() {
  return (
    <Section title="Charts">
      <div className="grid gap-4 rounded-card border bg-surface p-6 sm:grid-cols-3">
        <Sparkline
          aria-label="Example, going up"
          values={line}
          tone="success"
        />
        <Sparkline aria-label="Example in brown" values={line} tone="brand" />
        <Sparkline
          aria-label="Example, neutral, with a gap"
          values={[...line.slice(0, 6), null, ...line.slice(7).reverse()]}
          tone="neutral"
        />
        <MiniBars
          aria-label="Example with the highest bar picked out"
          values={[4, 7, 10, 5, 8, 0, 4, 14, 9, 3]}
          highlightIndex={7}
        />
        <MiniBars
          aria-label="Example of sales fading to zero"
          values={[6, 3, 1, 0, 0, 0, 0, 0]}
          tone="solid"
        />
        <MiniBars aria-label="Example of only zeros" values={[0, 0, 0, 0]} />
        <TargetBar
          aria-label="Example below the target"
          value={46}
          target={48}
          tone="warning"
        />
        <TargetBar
          aria-label="Example above the target"
          value={51}
          target={48}
          tone="success"
        />
        <TargetBar
          aria-label="Example of labor against sales"
          value={9}
          target={14}
          max={30}
          tone="neutral"
        />
      </div>
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="rounded-panel border bg-surface-inset p-4">
          <TrafficLine aria-label="Example peaking at 1pm" hours={hours} />
        </div>
        <div className="rounded-card border bg-surface p-6">
          <BarList
            aria-label="Example ranking"
            items={[
              { id: "a", label: "First", value: 9, valueText: "9 requests" },
              {
                id: "b",
                label: "Second, with a second line",
                value: 5,
                valueText: "5 requests",
                detail: "More about it",
              },
              { id: "c", label: "Third", value: 0, valueText: "0 requests" },
            ]}
          />
        </div>
      </div>
    </Section>
  );
}
