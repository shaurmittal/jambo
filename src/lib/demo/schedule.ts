/**
 * The demo stores' employees, shifts and hourly forecast, as database rows.
 *
 * Every function here is pure: the day the seed runs is passed in, and the same
 * day always gives the same rows. That lets unit tests check the demo data
 * without a database. `scripts/seed/schedule.ts` does the writing.
 *
 * The numbers come from "The demo store" in docs/04-phase-1.md. Do not "fix"
 * the Saturday shortage from 12 to 4 PM: it is the point of the demo.
 *
 * The seed script loads this file with plain Node, so imports are relative and
 * end in ".ts". The people are fictional.
 */
import {
  addDays,
  startOfWeek,
  weekDays,
  weekdayOf,
} from "../time/calendar-day.ts";
import { hoursOfDay, zonedTimeToUtc } from "../time/zoned.ts";
import type { demoAccounts, demoStores } from "./accounts.ts";

export type DemoStoreKey = keyof typeof demoStores;
type DemoAccountKey = keyof typeof demoAccounts;

// ---------------------------------------------------------------------------
// Dates
// ---------------------------------------------------------------------------

// Weekdays are numbers, as in the database: 0 is Sunday, 6 is Saturday.
const [SUN, MON, TUE, WED, THU, FRI, SAT] = [0, 1, 2, 3, 4, 5, 6];

/** The first day on or after `day` that falls on this weekday. */
function firstOnOrAfter(day: string, weekday: number): string {
  return addDays(day, (weekday - weekdayOf(day) + 7) % 7);
}

/**
 * The weeks the demo data is built around, for the day the seed runs.
 *
 * Everything hangs off the "story Saturday", the busy Saturday that is one
 * person short. It is the first Saturday after the seed day, so it is always
 * at least a day ahead: Jambo does not suggest a shift for a time that has
 * already begun, and on the Saturday itself the shortage starts at noon. "This
 * week" is the week that contains it. When weeks start on Monday and the seed
 * runs on a Saturday or a Sunday, that is the week starting the next Monday.
 *
 * `forecastTo` is the first day without a forecast.
 */
export function demoWeeks(seedDay: string, weekStartsOn: number) {
  const storySaturday = firstOnOrAfter(addDays(seedDay, 1), SAT);
  const thisWeekStart = startOfWeek(storySaturday, weekStartsOn);
  return {
    storySaturday,
    lastWeekStart: addDays(thisWeekStart, -7),
    thisWeekStart,
    emptyWeekStart: addDays(thisWeekStart, 7),
    forecastFrom: addDays(thisWeekStart, -8 * 7),
    forecastTo: addDays(thisWeekStart, 3 * 7),
  };
}

// ---------------------------------------------------------------------------
// The people
// ---------------------------------------------------------------------------

const available = (weekdays: number[], from: string, to: string) =>
  weekdays.map((weekday) => ({ weekday, from, to }));
const allDay = (weekdays: number[]) => available(weekdays, "00:00", "24:00");

type DemoEmployee = {
  /** Fixed, so the demo rows keep the same ids every time the seed runs. */
  id: string;
  store: DemoStoreKey;
  fullName: string;
  roleTitle: string;
  hourlyRateCents: number;
  maxWeeklyHours: number;
  color: "brand" | "mustard" | "lilac" | "success";
  /** The demo account this person signs in with, or null for no login. */
  loginAccount: DemoAccountKey | null;
  /** Store time. A weekday that is not listed means they cannot work then. */
  availability: { weekday: number; from: string; to: string }[];
};

const EVERY_DAY = [SUN, MON, TUE, WED, THU, FRI, SAT];
const MON_TO_FRI = [MON, TUE, WED, THU, FRI];

export const demoEmployees = {
  priya: {
    id: "11111111-1111-4111-8111-1111111111e1",
    store: "northside",
    fullName: "Priya Shah",
    roleTitle: "Assistant manager",
    hourlyRateCents: 2100,
    maxWeeklyHours: 40,
    color: "brand",
    loginAccount: null,
    availability: allDay(EVERY_DAY),
  },
  diego: {
    id: "11111111-1111-4111-8111-1111111111e2",
    store: "northside",
    fullName: "Diego Ramirez",
    roleTitle: "Sales associate",
    hourlyRateCents: 1700,
    maxWeeklyHours: 36,
    color: "lilac",
    loginAccount: null,
    availability: allDay([...MON_TO_FRI, SAT]),
  },
  marcus: {
    id: "11111111-1111-4111-8111-1111111111e3",
    store: "northside",
    fullName: "Marcus Bell",
    roleTitle: "Stock and sales",
    hourlyRateCents: 1700,
    maxWeeklyHours: 32,
    color: "mustard",
    loginAccount: null,
    availability: available(EVERY_DAY, "12:00", "24:00"),
  },
  sam: {
    id: "11111111-1111-4111-8111-1111111111e4",
    store: "northside",
    fullName: "Sam Carter",
    roleTitle: "Sales associate, part-time",
    hourlyRateCents: 1800,
    maxWeeklyHours: 24,
    color: "success",
    loginAccount: null,
    availability: [
      ...available(MON_TO_FRI, "16:00", "24:00"),
      ...available([SAT], "10:00", "18:00"),
    ],
  },
  lena: {
    id: "11111111-1111-4111-8111-1111111111e5",
    store: "northside",
    fullName: "Lena Novak",
    roleTitle: "Sales associate, part-time",
    hourlyRateCents: 1600,
    maxWeeklyHours: 20,
    color: "brand",
    loginAccount: null,
    availability: allDay([SUN, ...MON_TO_FRI]),
  },
  aisha: {
    id: "11111111-1111-4111-8111-1111111111e6",
    store: "northside",
    fullName: "Aisha Khan",
    roleTitle: "Sales associate, part-time",
    hourlyRateCents: 1600,
    maxWeeklyHours: 20,
    color: "lilac",
    loginAccount: null,
    availability: [
      ...available(MON_TO_FRI, "16:00", "24:00"),
      ...allDay([SAT, SUN]),
    ],
  },
  theo: {
    id: "22222222-2222-4222-8222-2222222222e1",
    store: "lakeshore",
    fullName: "Theo Park",
    roleTitle: "Sales associate",
    hourlyRateCents: 1600,
    maxWeeklyHours: 30,
    color: "success",
    loginAccount: "lakeshoreStaff",
    availability: allDay([TUE, WED, THU, FRI, SAT, SUN]),
  },
  jules: {
    id: "22222222-2222-4222-8222-2222222222e2",
    store: "lakeshore",
    fullName: "Jules Tran",
    roleTitle: "Store lead",
    hourlyRateCents: 2000,
    maxWeeklyHours: 40,
    color: "mustard",
    loginAccount: null,
    availability: allDay(MON_TO_FRI),
  },
} as const satisfies Record<string, DemoEmployee>;

export type DemoEmployeeKey = keyof typeof demoEmployees;

/** One store's demo employees, in the order the spec lists them. */
export function demoEmployeesOf(storeKey: DemoStoreKey): DemoEmployee[] {
  return Object.values<DemoEmployee>(demoEmployees).filter(
    (employee) => employee.store === storeKey,
  );
}

// ---------------------------------------------------------------------------
// Each store's week and forecast
// ---------------------------------------------------------------------------

type ShiftTemplate = { who: DemoEmployeeKey; from: string; to: string };
type HourForecast = { expected: number; baseline: number };

type DemoStorePlan = {
  /** Which weeks are scheduled and posted. The week after them stays empty. */
  postedWeeks: ("last" | "this")[];
  /** The shifts of each weekday, in store time. */
  week: Record<number, ShiftTemplate[]>;
  /** Days off in the empty week, both days included. */
  dayOff: {
    who: DemoEmployeeKey;
    firstWeekday: number;
    lastWeekday: number;
    reason: string;
  };
  averageSaleCents: number;
  /** Sales in one open hour, or null if the demo has no number for it. */
  forecast: (
    weekday: number,
    hour: number,
    isStorySaturday: boolean,
  ) => HourForecast | null;
};

const shift = (who: DemoEmployeeKey, from: string, to: string) => ({
  who,
  from,
  to,
});

/** Sales per hour from opening time on, for one kind of day. */
type SalesByHour = { firstHour: number; sales: number[] };
const from10 = (...sales: number[]) => ({ firstHour: 10, sales });
const from11 = (...sales: number[]) => ({ firstHour: 11, sales });

const normalWeekday = from10(3, 4, 7, 6, 4, 4, 5, 7, 6, 4); // 50 a day
const northsideNormal: Record<number, SalesByHour> = {
  [MON]: normalWeekday,
  [TUE]: normalWeekday,
  [WED]: normalWeekday,
  [THU]: normalWeekday,
  [FRI]: from10(3, 4, 7, 6, 4, 5, 6, 8, 7, 4), // 54
  [SAT]: from10(4, 6, 9, 10, 10, 10, 8, 6, 5, 3), // 71
  [SUN]: from11(6, 8, 8, 8, 8, 8, 6), // 52
};
const northsideStorySaturday = from10(6, 8, 13, 14, 14, 13, 11, 9, 6, 4); // 98

const storePlans: Record<DemoStoreKey, DemoStorePlan> = {
  northside: {
    postedWeeks: ["last", "this"],
    week: {
      [MON]: [
        shift("priya", "10:00", "18:00"),
        shift("marcus", "12:00", "20:00"),
        shift("sam", "16:00", "20:00"),
      ],
      [TUE]: [
        shift("priya", "10:00", "18:00"),
        shift("diego", "12:00", "20:00"),
        shift("sam", "16:00", "20:00"),
      ],
      [WED]: [
        shift("diego", "10:00", "18:00"),
        shift("lena", "10:00", "14:00"),
        shift("marcus", "12:00", "20:00"),
        shift("sam", "16:00", "20:00"),
      ],
      [THU]: [
        shift("priya", "10:00", "18:00"),
        shift("lena", "10:00", "14:00"),
        shift("marcus", "12:00", "20:00"),
        shift("sam", "16:00", "20:00"),
      ],
      [FRI]: [
        shift("priya", "10:00", "18:00"),
        shift("lena", "10:00", "14:00"),
        shift("diego", "12:00", "20:00"),
        shift("aisha", "16:00", "20:00"),
      ],
      // One person short from 12 to 4 PM on the story Saturday, on purpose.
      [SAT]: [
        shift("priya", "10:00", "18:00"),
        shift("diego", "10:00", "18:00"),
        shift("marcus", "12:00", "20:00"),
        shift("aisha", "16:00", "20:00"),
      ],
      [SUN]: [
        shift("lena", "11:00", "18:00"),
        shift("aisha", "11:00", "18:00"),
      ],
    },
    dayOff: {
      who: "lena",
      firstWeekday: THU,
      lastWeekday: FRI,
      reason: "Out of town",
    },
    averageSaleCents: 9500,
    forecast: (weekday, hour, isStorySaturday) => {
      const normal = northsideNormal[weekday];
      const index = hour - normal.firstHour;
      const baseline = normal.sales[index];
      if (baseline === undefined) return null;
      return {
        baseline,
        expected: isStorySaturday
          ? northsideStorySaturday.sales[index]
          : baseline,
      };
    },
  },
  // Only here so the tests can prove that stores cannot see each other.
  lakeshore: {
    postedWeeks: ["this"],
    week: {
      [MON]: [shift("jules", "10:00", "18:00")],
      [TUE]: [shift("jules", "10:00", "18:00")],
      [WED]: [shift("jules", "10:00", "18:00")],
      [THU]: [shift("jules", "10:00", "18:00")],
      [FRI]: [shift("jules", "10:00", "18:00")],
      [SAT]: [shift("theo", "10:00", "18:00")],
      [SUN]: [shift("theo", "12:00", "17:00")],
    },
    dayOff: {
      who: "jules",
      firstWeekday: MON,
      lastWeekday: MON,
      reason: "Day off",
    },
    averageSaleCents: 8000,
    forecast: () => ({ expected: 5, baseline: 5 }),
  },
};

// ---------------------------------------------------------------------------
// The rows
// ---------------------------------------------------------------------------

/** What the builder needs to know about a store, as read from the database. */
export type DemoStoreFacts = {
  storeId: string;
  timeZone: string;
  weekStartsOn: number;
  /** Times may be written "10:00" or "10:00:00". */
  openingHours: {
    weekday: number;
    opensAt: string | null;
    closesAt: string | null;
    isClosed: boolean;
  }[];
};

const HOUR_MS = 60 * 60 * 1000;

function buildPeople(storeKey: DemoStoreKey, store_id: string) {
  const people = demoEmployeesOf(storeKey);
  return {
    employees: people.map((person) => ({
      id: person.id,
      store_id,
      full_name: person.fullName,
      role_title: person.roleTitle,
      max_weekly_hours: person.maxWeeklyHours,
      color: person.color,
      is_active: true,
    })),
    pay: people.map((person) => ({
      store_id,
      employee_id: person.id,
      hourly_rate_cents: person.hourlyRateCents,
    })),
    availability: people.flatMap((person) =>
      person.availability.map(({ weekday, from, to }) => ({
        store_id,
        employee_id: person.id,
        weekday,
        available_from: from,
        available_to: to,
      })),
    ),
  };
}

/** One posted week: its `schedule_weeks` row and its shifts. */
function buildPostedWeek(
  weekStart: string,
  plan: DemoStorePlan,
  { storeId, timeZone }: DemoStoreFacts,
) {
  // Worked out from the week, not from the clock, so that running the seed
  // again does not change it.
  const published_at = zonedTimeToUtc(
    addDays(weekStart, -3),
    "17:00",
    timeZone,
  ).toISOString();

  const shifts = weekDays(weekStart).flatMap((day) =>
    plan.week[weekdayOf(day)].map(({ who, from, to }) => {
      const start = zonedTimeToUtc(day, from, timeZone);
      const end = zonedTimeToUtc(day, to, timeZone);
      const isLong = end.getTime() - start.getTime() >= 6 * HOUR_MS;
      return {
        store_id: storeId,
        employee_id: demoEmployees[who].id,
        starts_at: start.toISOString(),
        ends_at: end.toISOString(),
        break_minutes: isLong ? 30 : 0,
        note: null,
        status: "published" as const,
        source: "manual" as const,
        published_at,
      };
    }),
  );
  const scheduleWeek = {
    store_id: storeId,
    week_start_date: weekStart,
    published_at,
    removed_since_published: 0,
  };
  return { scheduleWeek, shifts };
}

/** One forecast row for every hour the store is open on this day. */
function buildForecastDay(
  day: string,
  isStorySaturday: boolean,
  plan: DemoStorePlan,
  { storeId, timeZone, openingHours }: DemoStoreFacts,
) {
  const weekday = weekdayOf(day);
  const hours = openingHours.find((row) => row.weekday === weekday);
  if (!hours || hours.isClosed || !hours.opensAt || !hours.closesAt) return [];

  return hoursOfDay(day, hours.opensAt, hours.closesAt, timeZone).map(
    ({ start, time }) => {
      const hour = Number(time.slice(0, 2));
      const sales = plan.forecast(weekday, hour, isStorySaturday);
      if (!sales) {
        throw new Error(
          `There is no demo forecast for ${day} at ${time}, but the store is open then. Add the hour to src/lib/demo/schedule.ts.`,
        );
      }
      return {
        store_id: storeId,
        hour_start: start.toISOString(),
        expected_transactions: sales.expected,
        baseline_transactions: sales.baseline,
        expected_sales_cents: sales.expected * plan.averageSaleCents,
        source: "seed" as const,
        model_version: null,
      };
    },
  );
}

/**
 * All of one store's demo rows, with the column names of the database.
 *
 * Two things are left for the writer, because only the database knows them: who
 * posted the weeks (`published_by`) and which login belongs to an employee
 * (`user_id`, see `loginAccount` in `demoEmployees`). Only employees have an
 * id here.
 */
export function buildDemoSchedule(
  storeKey: DemoStoreKey,
  seedDay: string,
  store: DemoStoreFacts,
) {
  const plan = storePlans[storeKey];
  const weeks = demoWeeks(seedDay, store.weekStartsOn);

  const postedWeeks = plan.postedWeeks.map((week) =>
    buildPostedWeek(
      week === "last" ? weeks.lastWeekStart : weeks.thisWeekStart,
      plan,
      store,
    ),
  );

  const { who, firstWeekday, lastWeekday, reason } = plan.dayOff;
  const starts_on = firstOnOrAfter(weeks.emptyWeekStart, firstWeekday);
  const timeOff = [
    {
      store_id: store.storeId,
      employee_id: demoEmployees[who].id,
      starts_on,
      ends_on: firstOnOrAfter(starts_on, lastWeekday),
      reason,
    },
  ];

  const forecast = [];
  for (
    let day = weeks.forecastFrom;
    day < weeks.forecastTo;
    day = addDays(day, 1)
  ) {
    const isStorySaturday = day === weeks.storySaturday;
    forecast.push(...buildForecastDay(day, isStorySaturday, plan, store));
  }

  return {
    ...buildPeople(storeKey, store.storeId),
    timeOff,
    shifts: postedWeeks.flatMap((week) => week.shifts),
    scheduleWeeks: postedWeeks.map((week) => week.scheduleWeek),
    forecast,
  };
}

export type DemoSchedule = ReturnType<typeof buildDemoSchedule>;
