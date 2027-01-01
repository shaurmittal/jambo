/** Answers about who works, and what it costs. */
import { formatMoney, formatPercent } from "../../../money/format.ts";
import {
  formatDayMedium,
  formatHours,
  formatTimeRangeWords,
} from "../../../time/format.ts";
import { dayBounds } from "../../../time/zoned.ts";
import { NOBODY_ON, type FloorNow } from "../../floor-now.ts";
import { summarizeLabor } from "../../labor.ts";
import { countOf } from "../../recommendation-words.ts";
import { buildWeekView, type WeekViewInput } from "../../schedule-view.ts";
import { listOf } from "../../words.ts";
import {
  sentences,
  type Answer,
  type AnswerContext,
  type OpenSuggestion,
} from "./answer.ts";

/** One day of the schedule: who, how many hours, what it costs, and any gap. */
export function staffingAnswer(
  {
    input,
    day,
    suggestion,
  }: {
    /** The schedule week that holds `day`. */
    input: WeekViewInput;
    day: string;
    suggestion: OpenSuggestion | null;
  },
  { timeZone, currency }: AnswerContext,
): Answer {
  const view = buildWeekView(input);
  const ofDay = view.days.find((one) => one.day === day);
  if (!ofDay) throw new Error(`${day} is not in the week ${input.weekStart}`);
  const on = formatDayMedium(day);
  const base = {
    source: "From the schedule, the pay rates and the hourly sales forecast.",
    link: {
      href: `/schedule?week=${input.weekStart}`,
      label: "Open that week",
    },
    suggestion,
  };
  if (ofDay.isClosed && ofDay.shiftCount === 0) {
    return {
      ...base,
      text: `The store is closed on ${on}.`,
      numbers: [],
      unknown: null,
    };
  }

  const people = view.rows
    .filter(({ cells }) =>
      cells.some((cell) => cell.day === day && cell.shifts.length > 0),
    )
    .map(({ employee }) => employee.fullName);
  const openShifts =
    view.openShifts.find((cell) => cell.day === day)?.shifts.length ?? 0;
  const labor =
    input.rates &&
    summarizeLabor({
      shifts: input.shifts,
      employees: input.employees,
      rates: input.rates,
      forecastHours: input.forecastHours,
      period: dayBounds(day, timeZone),
    });
  const hasForecast = ofDay.forecastSalesCents !== null;
  const { coverage } = ofDay;

  return {
    ...base,
    text: sentences(
      people.length === 0
        ? `Nobody is on the schedule for ${on} yet.`
        : `${people.length} ${people.length === 1 ? "person is" : "people are"} on the schedule for ${on}.`,
      openShifts > 0 &&
        `${countOf(openShifts, "shift")} still ${openShifts === 1 ? "has" : "have"} nobody in ${openShifts === 1 ? "it" : "them"}.`,
      coverage.kind === "short" &&
        `It is ${coverage.largest.peakShort === 1 ? "one person" : `${coverage.largest.peakShort} people`} short from ${formatTimeRangeWords(coverage.largest.start, coverage.largest.end, timeZone)}${coverage.runs.length > 1 ? ", and short at other times too" : ""}.`,
      coverage.kind === "covered" &&
        (hasForecast
          ? "That covers what the forecast asks for."
          : "That is at least the fewest people you want on the floor."),
    ),
    numbers: [
      ...(people.length > 0
        ? [{ label: "On the schedule", value: listOf(people) }]
        : []),
      { label: "Paid hours", value: formatHours(ofDay.paidMinutes) },
      ...(ofDay.costCents === null
        ? []
        : [
            {
              label: "Labor cost",
              // To the cent, as on the Schedule page.
              value: formatMoney(ofDay.costCents, currency, {
                cents: "always",
              }),
            },
          ]),
      ...(ofDay.forecastSalesCents === null
        ? []
        : [
            {
              label: "Expected sales",
              value: formatMoney(ofDay.forecastSalesCents, currency),
            },
          ]),
      ...(labor && labor.laborPct !== null
        ? [
            {
              label: "Labor cost against expected sales",
              value: `${formatPercent(labor.laborPct)}, your target for a week is ${formatPercent(input.settings.laborTargetPct)}`,
            },
          ]
        : []),
    ],
    unknown: sentences(
      hasForecast
        ? "Expected sales are a forecast, and a day can turn out differently."
        : "There is no forecast for that day.",
      labor !== null &&
        labor.unpricedShiftCount > 0 &&
        "Somebody's pay rate is missing, so the cost is too low.",
    ),
  };
}

export function onNowAnswer({ who, text }: FloorNow): Answer {
  return {
    text: who === null ? NOBODY_ON : `${who} ${text}`,
    numbers: [],
    unknown:
      "This is who is on the schedule. Jambo can't see who really came in.",
    source: "From today's schedule.",
    link: { href: "/schedule", label: "Open the schedule" },
    suggestion: null,
  };
}
