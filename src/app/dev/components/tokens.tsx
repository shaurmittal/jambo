import { cn } from "@/lib/utils";

// Class names are written out in full because Tailwind only creates the
// classes it can find as whole words in the code.
const colors = [
  { name: "bg", className: "bg-bg" },
  { name: "surface", className: "bg-surface" },
  { name: "surface-inset", className: "bg-surface-inset" },
  { name: "border", className: "bg-border" },
  { name: "border-strong", className: "bg-border-strong" },
  { name: "ink", className: "bg-ink" },
  { name: "ink-muted", className: "bg-ink-muted" },
  { name: "ink-subtle", className: "bg-ink-subtle" },
  { name: "brand", className: "bg-brand" },
  { name: "brand-tint", className: "bg-brand-tint" },
  { name: "brand-ink", className: "bg-brand-ink" },
  { name: "mustard", className: "bg-mustard" },
  { name: "mustard-tint", className: "bg-mustard-tint" },
  { name: "mustard-ink", className: "bg-mustard-ink" },
  { name: "lilac", className: "bg-lilac" },
  { name: "lilac-tint", className: "bg-lilac-tint" },
  { name: "lilac-ink", className: "bg-lilac-ink" },
  { name: "success", className: "bg-success" },
  { name: "success-tint", className: "bg-success-tint" },
  { name: "success-ink", className: "bg-success-ink" },
  { name: "danger", className: "bg-danger" },
  { name: "danger-tint", className: "bg-danger-tint" },
  { name: "danger-ink", className: "bg-danger-ink" },
];

export function ColorSwatches() {
  return (
    <ul className="grid grid-cols-2 gap-3 sm:grid-cols-4 lg:grid-cols-6">
      {colors.map(({ name, className }) => (
        <li key={name} className="flex flex-col gap-1">
          <div className={cn("h-14 rounded-panel border", className)} />
          <span className="text-caption text-ink-muted">{name}</span>
        </li>
      ))}
    </ul>
  );
}

const textSizes = [
  {
    name: "text-greeting",
    className: "text-greeting",
    sample: "Good morning, Maya.",
  },
  { name: "text-kpi", className: "text-kpi tabular-nums", sample: "$4,820" },
  {
    name: "text-title",
    className: "text-title",
    sample: "Reorder Nike Air Max 90",
  },
  {
    name: "text-body",
    className: "text-body",
    sample: "Saturday forecast traffic is 38% above normal.",
  },
  {
    name: "text-small",
    className: "text-small",
    sample: "12 pairs · $1,080 · arrives Jan 6",
  },
  {
    name: "text-label",
    className: "text-label uppercase",
    sample: "On the floor now",
  },
  { name: "text-chip", className: "text-chip", sample: "+8% vs last Tue" },
  { name: "text-caption", className: "text-caption", sample: "10am to 8pm" },
];

export function TextSpecimens() {
  return (
    <dl className="flex flex-col gap-4">
      {textSizes.map(({ name, className, sample }) => (
        <div
          key={name}
          className="flex flex-col gap-1 sm:flex-row sm:items-baseline"
        >
          <dt className="w-36 shrink-0 text-caption text-ink-muted">{name}</dt>
          <dd className={className}>{sample}</dd>
        </div>
      ))}
    </dl>
  );
}
