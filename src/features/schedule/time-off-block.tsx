/** Fills a day somebody has off. The stripes tell it apart from a shift. */
export function TimeOffBlock() {
  return (
    <div
      data-slot="time-off-block"
      className="flex min-h-12 items-center justify-center rounded-control border bg-hatch px-2 py-1.5"
    >
      {/* The words get a plain background, so the stripes never run behind
          them. */}
      <span className="rounded-full bg-surface-inset px-2 py-0.5 text-caption text-ink-muted">
        Time off
      </span>
    </div>
  );
}
