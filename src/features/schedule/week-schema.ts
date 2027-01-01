/**
 * What the two buttons for a whole week may send: which week. As in
 * `schema.ts`, anybody can send a request without using the page, so the day is
 * checked again on the server.
 */
import { z } from "zod";
import type { WeekCopySkip } from "@/lib/domain/copy-week";
import type { CoverageCheck } from "@/lib/domain/coverage-report";
import { isWeekStart } from "@/lib/domain/week-param";

/** The page always sends a right week, so this only shows if it broke. */
export const UNKNOWN_WEEK =
  "Jambo can't tell which week this is. Reload the page, then try again.";

/** The first day of a week depends on the store: Monday for some, Sunday for others. */
export const weekSchema = (weekStartsOn: number) =>
  z.object(
    {
      weekStart: z
        .string(UNKNOWN_WEEK)
        .refine((day) => isWeekStart(day, weekStartsOn), UNKNOWN_WEEK),
    },
    UNKNOWN_WEEK,
  );

export type WeekInput = z.input<ReturnType<typeof weekSchema>>;

/**
 * What `copyLastWeek` answers. `skipped` has one entry for each shift that was
 * left out. It never holds pay or cost.
 */
export type CopyWeekResult =
  | { ok: true; copied: number; skipped: WeekCopySkip[] }
  | { ok: false; error: string };

export type PostWeekResult = { ok: true } | { ok: false; error: string };

/** What `checkCoverage` answers. The suggestions come with the page's data. */
export type CheckCoverageResult =
  ({ ok: true } & CoverageCheck) | { ok: false; error: string };
