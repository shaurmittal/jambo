import { describe, expect, it, test } from "vitest";
import { demoEmployees } from "@/lib/demo/schedule";
import { addDays, weekdayOf } from "@/lib/time/calendar-day";
import { zonedTimeToUtc } from "@/lib/time/zoned";
import {
  staffingSuggestionSchema,
  type AddShiftPayload,
} from "./recommendation-payloads";
import type { WeekViewInput } from "./schedule-view";
import {
  isStillShort,
  suggestShifts,
  type ExistingSuggestion,
} from "./suggest-shifts";
import { demoWeekInput, draftShift, TIME_ZONE } from "./test-support/demo-week";

const MONDAY = "2026-12-21";
const SATURDAY = "2026-12-26";
const { sam, diego, aisha, marcus, lena, priya } = demoEmployees;

const at = (day: string, time: string) => zonedTimeToUtc(day, time, TIME_ZONE);

/** Runs the rule on a Monday morning, for a demo store in calibration. */
function suggest(
  week: WeekViewInput,
  {
    now = at(MONDAY, "08:00"),
    existing = [] as ExistingSuggestion[],
    isDemo = true,
    isCalibrating = true,
  } = {},
) {
  const answer = suggestShifts({
    week,
    now,
    currency: "USD",
    isDemo,
    isCalibrating,
    existing,
  });
  // Whatever the case, the database function must be able to read it.
  for (const one of answer.suggestions) {
    expect(staffingSuggestionSchema.parse(one)).toEqual(one);
  }
  return answer;
}

const seeded = () => demoWeekInput(MONDAY);

/** The seeded week without this person. Their own shifts go too. */
const without = (week: WeekViewInput, ...ids: string[]): WeekViewInput => ({
  ...week,
  employees: week.employees.filter(({ id }) => !ids.includes(id)),
  shifts: week.shifts.filter(({ employeeId }) => !ids.includes(employeeId!)),
});

/** A week with one quiet day after another, and nobody working. */
function emptyWeek(
  expected: (day: string, time: string) => number,
): WeekViewInput {
  const week = demoWeekInput(MONDAY);
  const hours = week.forecastHours.filter(
    ({ hourStart }) =>
      hourStart >= at(MONDAY, "00:00") &&
      hourStart < at(addDays(MONDAY, 7), "00:00"),
  );
  return {
    ...week,
    shifts: [],
    settings: { ...week.settings, minStaffOnFloor: 0 },
    forecastHours: hours.map((hour) => {
      const local = new Date(hour.hourStart.getTime() - 5 * 3600_000);
      const text = local.toISOString();
      return {
        ...hour,
        expectedTransactions: expected(text.slice(0, 10), text.slice(11, 16)),
        baselineTransactions: 4,
      };
    }),
  };
}

const idOf = (one: { payload: AddShiftPayload } | undefined) =>
  one?.payload.employeeId;

describe("the seeded week", () => {
  it("gives exactly the Sam suggestion, in the words of the spec", () => {
    const { suggestions, filledIds, hasGaps } = suggest(seeded());
    expect(filledIds).toEqual([]);
    expect(hasGaps).toBe(true);
    expect(suggestions).toHaveLength(1);
    expect(suggestions[0]).toMatchObject({
      title: "Add Sam on Saturday, 12 to 4 PM",
      summary: "Adds a draft shift for Sam on Sat, Dec 26, from 12 to 4 PM.",
      metrics: {
        chip: { text: "Peak traffic · Sat 12–4 PM" },
        costCents: 7200,
        employeeName: "Sam Carter",
        weekPaidMinutesAfter: 20 * 60,
        maxWeeklyHours: 24,
      },
      reasonsFor: [
        "Saturday's forecast is 38% above a normal Saturday.",
        "From 12 to 4 PM you have 3 people for about 14 sales an hour. Jambo's rule of thumb is 4 sales per person per hour.",
      ],
      reasonsAgainst: [
        "Adds $72 in labor. If traffic turns out normal, you'll have one more person than you need for 4 hours.",
        "The forecast is from seeded demo data.",
      ],
      payload: {
        employeeId: sam.id,
        startsAt: "2026-12-26T17:00:00.000Z",
        endsAt: "2026-12-26T21:00:00.000Z",
        breakMinutes: 0,
      },
      impactCents: 7200,
      confidence: "early",
      forDate: MONDAY,
      expiresAt: "2026-12-26T17:00:00.000Z",
      dedupeKey: "add_shift:2026-12-26:12:00-16:00",
      generatorVersion: "rules-0",
    });
  });

  it("carries the hourly table of the spec as evidence", () => {
    const [{ evidence }] = suggest(seeded()).suggestions;
    const column = (key: keyof (typeof evidence.hours)[number]) =>
      evidence.hours.map((hour) => hour[key]);
    expect(evidence).toMatchObject({
      day: SATURDAY,
      opensAt: "10:00",
      closesAt: "20:00",
      gap: { startTime: "12:00", endTime: "16:00" },
      aboveNormalPct: 38,
    });
    expect(column("baselineTransactions")).toEqual([
      4, 6, 9, 10, 10, 10, 8, 6, 5, 3,
    ]);
    expect(column("expectedTransactions")).toEqual([
      6, 8, 13, 14, 14, 13, 11, 9, 6, 4,
    ]);
    expect(column("needed")).toEqual([2, 2, 4, 4, 4, 4, 3, 3, 2, 1]);
    expect(column("scheduled")).toEqual([2, 2, 3, 3, 3, 3, 4, 4, 2, 2]);
  });

  // Every weekday, and the two weeks the clocks change.
  test.each([
    "2026-12-21",
    "2026-12-24",
    "2026-12-25",
    "2026-12-27",
    "2027-03-10",
    "2027-11-03",
  ])("is the same on any seed day: %s", (seedDay) => {
    const week = demoWeekInput(seedDay);
    const saturday = [0, 1, 2, 3, 4, 5, 6]
      .map((n) => addDays(week.weekStart, n))
      .find((day) => weekdayOf(day) === 6)!;
    const { suggestions } = suggest(week, { now: at(seedDay, "23:30") });
    expect(suggestions.map(({ title }) => title)).toEqual([
      "Add Sam on Saturday, 12 to 4 PM",
    ]);
    expect(suggestions[0].payload.startsAt).toBe(
      at(saturday, "12:00").toISOString(),
    );
  });

  it("does not call a real store's forecast demo data", () => {
    const [{ reasonsAgainst }] = suggest(seeded(), {
      isDemo: false,
    }).suggestions;
    expect(reasonsAgainst).toHaveLength(1);
  });

  it("is more sure once the store is past calibration", () => {
    const [{ confidence }] = suggest(seeded(), {
      isCalibrating: false,
    }).suggestions;
    expect(confidence).toBe("medium");
  });
});

describe("who is asked", () => {
  it("proposes an open shift, at the average rate, when nobody qualifies", () => {
    const week = seeded();
    const [one] = suggest({
      ...week,
      timeOff: [
        ...week.timeOff,
        { employeeId: sam.id, startsOn: SATURDAY, endsOn: SATURDAY },
      ],
    }).suggestions;
    expect(one).toMatchObject({
      title: "Add an open shift on Saturday, 12 to 4 PM",
      summary:
        "Adds an open draft shift on Sat, Dec 26, from 12 to 4 PM, for somebody to take.",
      metrics: {
        // 4 h x $17.50
        costCents: 7000,
        employeeName: null,
        weekPaidMinutesAfter: null,
        maxWeeklyHours: null,
      },
      payload: { employeeId: null },
    });
    expect(one.reasonsAgainst.slice(0, 2)).toEqual([
      "Nobody on your team can take it within their availability, hours and rest, so you'd have to find someone.",
      "Adds about $70 in labor, at your team's average pay. If traffic turns out normal, you'll have one more person than you need for 4 hours.",
    ]);
  });

  it("does not ask for a second open shift when one already covers the gap", () => {
    const week = without(seeded(), sam.id);
    const open = draftShift("open", null, SATURDAY, "11:00", "17:00");
    const answer = suggest({ ...week, shifts: [...week.shifts, open] });
    expect(answer.suggestions).toEqual([]);
    expect(answer.hasGaps).toBe(true);
  });

  it("never asks somebody who would get a warning", () => {
    const week = without(seeded(), sam.id);
    // Aisha would get no rest before her 4 PM shift, and Lena is not available
    // on Saturdays.
    expect(idOf(suggest(week).suggestions[0])).toBeNull();
  });

  /** Diego, Marcus and Sam, all free on Saturday, with the hours given. */
  function threeFree(hours: [string, number][], rates: number[] = []) {
    const week = without(seeded(), priya.id, lena.id, aisha.id);
    const ids = [diego.id, marcus.id, sam.id];
    const shifts = hours.flatMap(([id, count]) =>
      Array.from({ length: count }, (_, i) => ({
        ...draftShift(`${id}-${i}`, null, addDays(MONDAY, i), "10:00", "14:00"),
        employeeId: id,
      })),
    );
    return {
      ...week,
      shifts,
      availability: ids.flatMap((employeeId) =>
        [0, 1, 2, 3, 4, 5, 6].map((weekday) => ({
          employeeId,
          weekday,
          from: "00:00",
          to: "24:00",
        })),
      ),
      settings: { ...week.settings, minStaffOnFloor: 0 },
      forecastHours: week.forecastHours.filter(
        ({ hourStart }) =>
          hourStart >= at(SATURDAY, "12:00") &&
          hourStart < at(SATURDAY, "16:00"),
      ),
      rates: Object.fromEntries(
        ids.map((id, index) => [id, rates[index] ?? 1700]),
      ),
    };
  }

  it("asks whoever has the fewest hours that week", () => {
    const week = threeFree([
      [diego.id, 2],
      [marcus.id, 1],
      [sam.id, 2],
    ]);
    expect(idOf(suggest(week).suggestions[0])).toBe(marcus.id);
  });

  it("then the lower rate, then the name", () => {
    const even: [string, number][] = [
      [diego.id, 1],
      [marcus.id, 1],
      [sam.id, 1],
    ];
    const cheapest = threeFree(even, [1800, 1700, 1600]);
    expect(idOf(suggest(cheapest).suggestions[0])).toBe(sam.id);
    // Diego Ramirez, Marcus Bell, Sam Carter.
    const byName = threeFree(even, [1700, 1700, 1700]);
    expect(idOf(suggest(byName).suggestions[0])).toBe(diego.id);
  });

  it("does not ask one person for more than they can do if all are approved", () => {
    // Only Sam is left, with 24 hours a week and evenings on weekdays. Each
    // gap is 4 hours on a weekday evening.
    const week = emptyWeek((day, time) =>
      day < SATURDAY && time >= "16:00" ? 4 : 0,
    );
    const only = (maxWeeklyHours: number) => ({
      ...week,
      employees: week.employees
        .filter(({ id }) => id === sam.id)
        .map((person) => ({ ...person, maxWeeklyHours })),
    });
    const people = (hours: number) =>
      suggest(only(hours)).suggestions.map(idOf);
    expect(people(24)).toEqual([sam.id, sam.id, sam.id]);
    expect(people(8)).toEqual([sam.id, sam.id, null]);
  });
});

describe("which gaps", () => {
  const oneHour = (time: string) => time === "12:00";

  it("gives nothing for a shortfall of one hour", () => {
    const answer = suggest(
      emptyWeek((day, time) => (day === SATURDAY && oneHour(time) ? 4 : 0)),
    );
    expect(answer).toEqual({
      suggestions: [],
      filledIds: [],
      hasGaps: false,
      shortUntil: null,
    });
  });

  it("keeps the three with the most missing staff-hours", () => {
    // Monday 2 h, Tuesday 3 h, Wednesday 4 h x 2 people, Thursday 5 h.
    const need: Record<string, [string, number]> = {
      "2026-12-21": ["14:00", 4],
      "2026-12-22": ["15:00", 4],
      "2026-12-23": ["16:00", 8],
      "2026-12-24": ["17:00", 4],
    };
    const week = emptyWeek((day, time) => {
      const [until, sales] = need[day] ?? ["00:00", 0];
      return time >= "12:00" && time < until ? sales : 0;
    });
    expect(
      suggest(week).suggestions.map(({ evidence }) => evidence.day),
    ).toEqual(["2026-12-23", "2026-12-24", "2026-12-22"]);
  });

  it("gives nothing for a gap that has begun", () => {
    const week = seeded();
    const titles = (time: string) =>
      suggest(week, { now: at(SATURDAY, time) }).suggestions.length;
    expect(titles("11:59")).toBe(1);
    expect(titles("12:00")).toBe(0);
    expect(titles("13:00")).toBe(0);
  });

  it("leaves a day without a forecast to the store's own minimum", () => {
    const week = { ...seeded(), forecastHours: [], shifts: [] };
    const [one] = suggest(week).suggestions;
    expect(one.metrics.chip.text).toMatch(/^Short of staff · /);
    expect(one.evidence.aboveNormalPct).toBeNull();
    expect(one.reasonsFor).toEqual([
      "You want at least 1 person on the floor, and from 10 AM to 8 PM you have nobody.",
    ]);
    expect(one.reasonsAgainst).toContain(
      "Jambo has no forecast for this day, so it only goes by the fewest people you want on the floor.",
    );
    expect(one.reasonsAgainst.join(" ")).not.toContain("demo data");
  });
});

describe("how long the shift is", () => {
  const between = (from: string, to: string, sales = 4) =>
    emptyWeek((day, time) =>
      day === SATURDAY && time >= from && time < to ? sales : 0,
    );
  const times = ({ startsAt, endsAt }: AddShiftPayload) => [startsAt, endsAt];

  it("is at least 3 hours, and says an hour of it is not needed", () => {
    const [one] = suggest(between("12:00", "14:00")).suggestions;
    expect(times(one.payload)).toEqual([
      at(SATURDAY, "12:00").toISOString(),
      at(SATURDAY, "15:00").toISOString(),
    ]);
    expect(one.reasonsAgainst).toContain(
      "The gap is 2 hours long, and Jambo suggests shifts of at least 3.",
    );
  });

  it("starts earlier instead when the store closes", () => {
    const [one] = suggest(between("18:00", "20:00")).suggestions;
    expect(times(one.payload)).toEqual([
      at(SATURDAY, "17:00").toISOString(),
      at(SATURDAY, "20:00").toISOString(),
    ]);
  });

  it("is at most 8 hours, with a break, and says what stays short", () => {
    const [one] = suggest(between("10:00", "20:00")).suggestions;
    expect(one.payload).toMatchObject({
      startsAt: at(SATURDAY, "10:00").toISOString(),
      endsAt: at(SATURDAY, "18:00").toISOString(),
      breakMinutes: 30,
    });
    expect(one.reasonsAgainst).toContain(
      "It doesn't cover the whole gap: 6 to 8 PM stays short.",
    );
    expect(one.reasonsFor[0]).toBe(
      "From 10 AM to 8 PM you have nobody for about 4 sales an hour. Jambo's rule of thumb is 4 sales per person per hour.",
    );
  });

  it("says when one person is not enough", () => {
    const [one] = suggest(between("12:00", "16:00", 12)).suggestions;
    expect(one.reasonsAgainst).toContain(
      "One person isn't enough: you're up to 3 people short, and this adds 1.",
    );
  });
});

describe("the suggestions there already are", () => {
  const first = () => suggest(seeded()).suggestions[0];
  const saved = (
    changes: Partial<ExistingSuggestion> = {},
  ): ExistingSuggestion => ({
    id: "saved",
    isPending: true,
    payload: first().payload,
    ...changes,
  });

  it("keeps a pending one whose gap is still there, and adds nothing", () => {
    expect(suggest(seeded(), { existing: [saved()] })).toEqual({
      suggestions: [],
      filledIds: [],
      hasGaps: true,
      shortUntil: null,
    });
  });

  it("lets one go when its gap was filled", () => {
    const week = seeded();
    const filled = {
      ...week,
      shifts: [
        ...week.shifts,
        draftShift("new", "sam", SATURDAY, "12:00", "16:00"),
      ],
    };
    expect(suggest(filled, { existing: [saved()] })).toEqual({
      suggestions: [],
      filledIds: ["saved"],
      hasGaps: false,
      shortUntil: null,
    });
  });

  it("lets one go when its gap has begun", () => {
    expect(
      suggest(seeded(), {
        now: at(SATURDAY, "12:30"),
        existing: [saved()],
      }).filledIds,
    ).toEqual(["saved"]);
  });

  it("replaces one whose person can no longer take it", () => {
    const week = seeded();
    const { suggestions, filledIds } = suggest(
      {
        ...week,
        timeOff: [{ employeeId: sam.id, startsOn: SATURDAY, endsOn: SATURDAY }],
      },
      { existing: [saved()] },
    );
    expect(filledIds).toEqual(["saved"]);
    expect(suggestions.map(idOf)).toEqual([null]);
  });

  it("does not ask again about a gap the owner decided on", () => {
    expect(
      suggest(seeded(), { existing: [saved({ isPending: false })] }),
    ).toEqual({
      suggestions: [],
      filledIds: [],
      hasGaps: true,
      shortUntil: null,
    });
  });

  it("counts the pending ones in the limit of three", () => {
    const week = emptyWeek((_day, time) => (time >= "16:00" ? 4 : 0));
    const [a, b, c] = suggest(week).suggestions;
    const asSaved = (one: typeof a, id: string) =>
      saved({ id, payload: one.payload });
    const again = suggest(week, {
      existing: [asSaved(a, "a"), asSaved(b, "b")],
    });
    expect(again.suggestions.map(({ dedupeKey }) => dedupeKey)).toEqual([
      c.dedupeKey,
    ]);
    // Skipping one makes room for the next largest gap.
    const skipped = suggest(week, {
      existing: [
        { ...asSaved(a, "a"), isPending: false },
        asSaved(b, "b"),
        asSaved(c, "c"),
      ],
    });
    expect(skipped.suggestions).toHaveLength(1);
    expect(skipped.suggestions[0].dedupeKey).not.toBe(a.dedupeKey);
  });
});

describe("a gap that is going on", () => {
  test.each([
    ["11:59", 1, null],
    ["12:00", 0, "16:00"],
    ["13:59", 0, "16:00"],
    ["16:00", 0, null],
  ])("at %s on Saturday", (time, count, until) => {
    const answer = suggest(seeded(), { now: at(SATURDAY, time) });
    expect(answer.suggestions).toHaveLength(count);
    expect(answer.shortUntil).toEqual(until && at(SATURDAY, until));
  });
});

test("the hours of a suggestion are short until somebody covers them", () => {
  const week = seeded();
  const [{ payload }] = suggest(week).suggestions;
  expect(isStillShort(payload, week)).toBe(true);
  const covering = (from: string, to: string) => ({
    ...week,
    shifts: [...week.shifts, draftShift("new", "lena", SATURDAY, from, to)],
  });
  expect(isStillShort(payload, covering("12:00", "15:00"))).toBe(true);
  expect(isStillShort(payload, covering("12:00", "16:00"))).toBe(false);
});
