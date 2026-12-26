/** The warnings list: everything the week view flags, with its shift. */
import type { PlannedShift, TeamMember } from "./schedule-types.ts";
import type { ScheduleIssue, WeekView } from "./schedule-view.ts";

export type IssueDetail = {
  issue: ScheduleIssue;
  shift: PlannedShift;
  /** `null` for an open shift. */
  person: TeamMember | null;
};

/**
 * Blocking problems and warnings apart, because a shift with an error has to be
 * put right and one with a warning may stay. Both are in the order of the week.
 */
export function listIssues(view: WeekView): {
  errors: IssueDetail[];
  warnings: IssueDetail[];
} {
  const cells = [
    ...view.openShifts.map((cell) => ({ ...cell, person: null })),
    ...view.rows.flatMap(({ employee, cells }) =>
      cells.map((cell) => ({ ...cell, person: employee })),
    ),
  ];
  const shiftsById = new Map(
    cells.flatMap(({ shifts, person }) =>
      shifts.map(({ shift }) => [shift.id, { shift, person }] as const),
    ),
  );
  const details = view.issues.map((issue) => {
    const found = shiftsById.get(issue.shiftId);
    if (!found) throw new Error(`No shift ${issue.shiftId} in the week view`);
    return { issue, ...found };
  });
  return {
    errors: details.filter(({ issue }) => issue.severity === "error"),
    warnings: details.filter(({ issue }) => issue.severity === "warning"),
  };
}
