import type { Metadata } from "next";

export const metadata: Metadata = { title: "Today" };

// A stand-in until M6 builds the real page.
export default function TodayPage() {
  return (
    <>
      <h1 className="text-greeting text-ink">Today</h1>
      <p className="mt-1 text-body text-ink-muted">
        This page is being built next.
      </p>
    </>
  );
}
