import type { Metadata } from "next";

export const metadata: Metadata = { title: "Schedule" };

// A stand-in until M4 builds the real page.
export default function SchedulePage() {
  return (
    <>
      <h1 className="text-greeting text-ink">Schedule</h1>
      <p className="mt-1 text-body text-ink-muted">
        This page is being built next.
      </p>
    </>
  );
}
