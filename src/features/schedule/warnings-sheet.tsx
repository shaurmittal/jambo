"use client";

import {
  ChevronRightIcon,
  OctagonXIcon,
  TriangleAlertIcon,
} from "lucide-react";
import {
  useLayoutEffect,
  useRef,
  useState,
  type ReactNode,
  type RefObject,
} from "react";
import { EmptyState } from "@/components/ui/empty-state";
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";
import { listIssues, type IssueDetail } from "@/lib/domain/schedule-issues";
import type { StoreScheduleSettings } from "@/lib/domain/schedule-types";
import type { ScheduleIssue, WeekView } from "@/lib/domain/schedule-view";
import { formatDayMedium, formatTimeRange } from "@/lib/time/format";
import { cn } from "@/lib/utils";
import { findOnScreen, pointOut, shiftPlace } from "./find-shift";
import { issueSentence } from "./shift-text";

type WarningsSheetProps = {
  view: WeekView;
  settings: StoreScheduleSettings;
  /** Shows a day in the phone view, where only one is on screen. */
  onShowDay: (day: string) => void;
  /** Holds the grid and the phone view: where the shifts are. */
  boardRef: RefObject<HTMLElement | null>;
};

/**
 * Turns the Warnings card into a button, and holds the list it opens. Choosing
 * an entry closes the list and puts the keyboard on that shift.
 *
 * The button lies over the whole card, so the card must be `relative`. Its data
 * came with the page, so there is nothing to wait for when it opens.
 */
export function WarningsSheet({
  view,
  settings,
  onShowDay,
  boardRef,
}: WarningsSheetProps) {
  const [isOpen, setIsOpen] = useState(false);
  const chosen = useRef<ScheduleIssue | null>(null);
  const { errors, warnings } = listIssues(view);
  const { issueCount } = view.summary;

  // Next.js keeps this page around, hidden, when somebody goes to another one.
  // Without this the list would still be open when they come back.
  useLayoutEffect(() => () => setIsOpen(false), []);

  function follow(issue: ScheduleIssue) {
    chosen.current = issue;
    onShowDay(issue.day);
    setIsOpen(false);
  }

  /** Runs once the list has closed. By then the right day is on the page. */
  function placeToGoTo(): HTMLElement | true {
    const issue = chosen.current;
    chosen.current = null;
    const shift =
      issue && findOnScreen(boardRef.current, [shiftPlace(issue.shiftId)]);
    // `true` is back to the card.
    if (!shift) return true;
    pointOut(shift);
    return shift;
  }

  const section = { settings, onFollow: follow };
  return (
    <Sheet open={isOpen} onOpenChange={setIsOpen}>
      {issueCount > 0 && (
        <SheetTrigger
          render={
            <button
              type="button"
              aria-label={`Warnings: ${issueCount}. See the list`}
              className="absolute -inset-px rounded-card border border-transparent transition-colors duration-150 ease-out hover:border-ink"
            />
          }
        />
      )}
      <SheetContent
        className="w-full max-w-none gap-0 sm:w-105"
        finalFocus={placeToGoTo}
      >
        <SheetHeader className="border-b">
          <SheetTitle>Warnings this week</SheetTitle>
          <SheetDescription>Choose one to go to its shift.</SheetDescription>
        </SheetHeader>
        {issueCount === 0 && (
          <EmptyState message="All clear. No shift this week needs a look." />
        )}
        <IssueSection
          title="Needs fixing"
          hint="The week can't be posted with these."
          icon={<OctagonXIcon />}
          iconClassName="bg-danger-tint text-danger-ink"
          issues={errors}
          {...section}
        />
        <IssueSection
          title="Worth a look"
          hint="You decide. These can stay as they are."
          icon={<TriangleAlertIcon />}
          iconClassName="bg-mustard-tint text-mustard-ink"
          issues={warnings}
          {...section}
        />
      </SheetContent>
    </Sheet>
  );
}

type IssueSectionProps = {
  title: string;
  hint: string;
  icon: ReactNode;
  iconClassName: string;
  issues: IssueDetail[];
  settings: StoreScheduleSettings;
  onFollow: (issue: ScheduleIssue) => void;
};

/** The two kinds differ by their heading and icon as well as by color. */
function IssueSection({
  title,
  hint,
  icon,
  iconClassName,
  issues,
  settings,
  onFollow,
}: IssueSectionProps) {
  if (issues.length === 0) return null;
  return (
    <section aria-label={title}>
      <div className="px-5 pt-5 pb-2">
        <h3 className="font-semibold">{title}</h3>
        <p className="text-small text-ink-muted">{hint}</p>
      </div>
      <ul>
        {issues.map(({ issue, shift, person }) => (
          <li key={`${issue.shiftId} ${issue.code}`} className="border-b">
            <button
              type="button"
              onClick={() => onFollow(issue)}
              // The ring goes inside, or the panel's edge would cut it off.
              className="flex w-full items-start gap-3 px-5 py-3 text-left -outline-offset-2 transition-colors duration-150 ease-out hover:bg-surface-inset"
            >
              <span
                aria-hidden
                className={cn(
                  "mt-0.5 flex size-6 shrink-0 items-center justify-center rounded-full [&_svg]:size-3.5",
                  iconClassName,
                )}
              >
                {icon}
              </span>
              <span className="min-w-0 flex-1">
                <span className="block font-medium">
                  {person ? person.fullName : "Open shift"}
                </span>
                <span className="block text-small text-ink-muted tabular-nums">
                  {formatDayMedium(issue.day)}
                  {" · "}
                  {formatTimeRange(
                    shift.startsAt,
                    shift.endsAt,
                    settings.timeZone,
                  )}
                </span>
                <span className="mt-1 block text-small">
                  {issueSentence(issue, person, settings)}
                </span>
              </span>
              <ChevronRightIcon
                aria-hidden
                className="mt-1 size-4 shrink-0 text-ink-muted"
              />
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
