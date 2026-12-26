import {
  printStatus,
  type PrintableRow,
  type PrintableShift,
  type PrintableWeek,
} from "@/lib/domain/print-week";
import {
  formatDayShort,
  formatHours,
  formatTimeRange,
  formatWeekRange,
  formatWeekRangeLong,
} from "@/lib/time/format";
import { cn } from "@/lib/utils";

type PrintWeekProps = {
  week: PrintableWeek;
  /** The first day of the week, such as "2026-12-21". */
  weekStart: string;
  timeZone: string;
};

// Tight on purpose. "10 AM – 6 PM Draft" has to fit on one line on US Letter, the
// narrower paper, or a big team does not fit on one page.
const dayCell = "border border-border-strong py-0.5 pl-1 text-left align-top";
const rowHeading = cn(dayCell, "pr-1");

/**
 * The week on paper: names down the side, days across, on one landscape page.
 * It is always on the page and only shows when the page is printed, whatever
 * the width of the window. The store's name and "Demo data" are printed above
 * it by `PrintStoreLine` in the shell.
 *
 * It is pinned up in the shop, so it has no pay or cost for anyone. Most shop
 * printers are black and white, so everything it says is in words.
 */
export function PrintWeek({ week, weekStart, timeZone }: PrintWeekProps) {
  const { days, openShifts, rows, hasShifts } = week;
  const status = printStatus(week.status);

  return (
    <div className="hidden text-ink print:block">
      <div className="mb-2 flex items-baseline justify-between gap-6">
        <h1 className="shrink-0 text-title">
          Schedule, {formatWeekRangeLong(weekStart)}
        </h1>
        <p
          className={cn(
            "text-right text-small",
            !status.isFinal && "font-semibold",
          )}
        >
          {status.text}
        </p>
      </div>
      {!hasShifts && (
        <p className="mb-2 text-small">There are no shifts this week yet.</p>
      )}

      {/* Everything is a row of the body except the days: a browser repeats the
          table's head at the top of a second page, and would repeat a foot. */}
      <table
        aria-label={`Printed schedule for ${formatWeekRangeLong(weekStart)}`}
        className="w-full table-fixed border-collapse text-caption tabular-nums"
      >
        <colgroup>
          <col className="w-40" />
          <col span={7} />
        </colgroup>
        <thead>
          <tr className="break-inside-avoid">
            {/* Says which week it is on a second page too. */}
            <td className={rowHeading}>{formatWeekRange(weekStart)}</td>
            {days.map(({ day, isClosed }) => (
              <th
                key={day}
                scope="col"
                className={cn(dayCell, "font-semibold")}
              >
                {formatDayShort(day)}
                {isClosed && " Closed"}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {openShifts && (
            <tr className="break-inside-avoid">
              <th scope="row" className={cn(rowHeading, "font-semibold")}>
                Open shifts
              </th>
              {openShifts.map((shifts, index) => (
                <td key={days[index].day} className={dayCell}>
                  <Shifts shifts={shifts} timeZone={timeZone} isOpen />
                </td>
              ))}
            </tr>
          )}
          {rows.map((row) => (
            <PersonRow key={row.id} row={row} timeZone={timeZone} />
          ))}
          <tr className="break-inside-avoid">
            <th scope="row" className={cn(rowHeading, "font-semibold")}>
              Day total
            </th>
            {days.map(({ day, paidMinutes }) => (
              <td key={day} className={cn(dayCell, "font-semibold")}>
                {formatHours(paidMinutes)} h
              </td>
            ))}
          </tr>
        </tbody>
      </table>
    </div>
  );
}

function PersonRow({ row, timeZone }: { row: PrintableRow; timeZone: string }) {
  return (
    <tr className="break-inside-avoid">
      <th scope="row" className={cn(rowHeading, "font-normal wrap-anywhere")}>
        {/* Floating lets a long name use the full width of its second line. */}
        <span className="float-right pl-2">
          {formatHours(row.paidMinutes)} h
        </span>
        <span className="font-semibold">{row.name}</span>
        <span className="block">{row.role}</span>
      </th>
      {row.cells.map(({ day, isTimeOff, shifts }) => (
        <td key={day} className={dayCell}>
          {isTimeOff && <p>Time off</p>}
          <Shifts shifts={shifts} timeZone={timeZone} />
        </td>
      ))}
    </tr>
  );
}

type ShiftsProps = {
  shifts: PrintableShift[];
  timeZone: string;
  isOpen?: boolean;
};

/** One line for each shift: "10 AM – 6 PM", then "Open" or "Draft". */
function Shifts({ shifts, timeZone, isOpen = false }: ShiftsProps) {
  return shifts.map(({ id, startsAt, endsAt, isDraft }) => {
    const words = [isOpen && "Open", isDraft && (isOpen ? "draft" : "Draft")];
    const text = [
      keepTogether(formatTimeRange(startsAt, endsAt, timeZone)),
      keepTogether(words.filter(Boolean).join(", ")),
    ];
    return (
      <p key={id} className="font-medium">
        {text.join(" ").trim()}
      </p>
    );
  });
}

/**
 * Lets a line break only after the dash. So a long range breaks as
 * "10:30 AM – / 6:30 PM" and never as "10:30 AM – 6:30 / PM".
 */
function keepTogether(text: string): string {
  return text
    .split("– ")
    .map((part) => part.replaceAll(" ", "\u00a0"))
    .join("– ");
}
