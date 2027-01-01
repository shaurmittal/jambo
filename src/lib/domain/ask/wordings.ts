/** The questions as buttons: what each says, and which ones to offer. */
import { addDays, weekdayOf } from "../../time/calendar-day.ts";
import { formatWeekday } from "../../time/format.ts";
import type { DemandPeriod } from "../missed-demand.ts";
import type { KpiPeriod } from "../kpis.ts";
import type { Asked } from "./match.ts";
import { questionIds, questions, STYLE, type QuestionId } from "./questions.ts";

/**
 * What a button says. Pressing it asks exactly that. `styleName` goes where a
 * style belongs. `null`, for a store without styles, leaves those questions out.
 */
export function askWording(
  id: QuestionId,
  styleName: string | null,
): string | null {
  const { ask } = questions[id];
  if (!ask.includes(STYLE)) return ask;
  return styleName === null ? null : ask.replace(STYLE, styleName);
}

const wordingsOf = (ids: readonly QuestionId[], styleName: string | null) =>
  ids.flatMap((id) => askWording(id, styleName) ?? []);

/** Everything Jambo can answer, for somebody who wants to look around. */
export const allWordings = (styleName: string | null) =>
  wordingsOf(questionIds, styleName);

/** The four under the empty box, as in the founders' design. */
export function openingWordings(
  today: string,
  styleName: string | null,
): string[] {
  const weekBefore = formatWeekday(addDays(today, -8));
  return [
    `Compare yesterday's sales to last ${weekBefore}`,
    ...wordingsOf(["style_stock", "margin", "staffing"], styleName),
  ];
}

/** When no question was close: the nearest ones. */
export const nearestWordings = wordingsOf;

const MAX_STYLES = 4;

/** When the style is not clear: the same question for each style it may be. */
export function wordingsForStyles(
  id: QuestionId,
  styles: readonly { name: string }[],
): string[] {
  const asked = questions[id].ask.includes(STYLE) ? id : "style_stock";
  return styles
    .slice(0, MAX_STYLES)
    .flatMap(({ name }) => askWording(asked, name) ?? []);
}

// ---------------------------------------------------------------------------
// Which days a question is about
// ---------------------------------------------------------------------------

type Times = Pick<Asked, "times">;

/** Sales: the last 30 days, the last 7, or else yesterday. */
export function salesPeriod({ times }: Times): KpiPeriod {
  if (times.includes("month")) return "month";
  return times.includes("week") ? "week" : "today";
}

/** Whether it asks for today's sales, which are not complete yet. */
export const isAboutToday = ({ times }: Times): boolean =>
  times.length === 1 && times[0] === "today";

/** What was asked for: 7 or 30 days, whichever was named, or the usual one. */
export function demandPeriod(
  { times }: Times,
  usual: DemandPeriod,
): DemandPeriod {
  if (times.includes("month")) return "month";
  return times.includes("week") ? "week" : usual;
}

/** The day a question about the schedule means: the next one with that name. */
export function dayAsked(
  { times, weekday }: Pick<Asked, "times" | "weekday">,
  today: string,
): string {
  if (times.includes("tomorrow")) return addDays(today, 1);
  if (weekday === null) return today;
  return addDays(today, (weekday - weekdayOf(today) + 7) % 7);
}
