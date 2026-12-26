import { afterAll, beforeAll, describe, expect, test } from "vitest";
import type { StaffingSuggestion } from "@/lib/domain/recommendation-payloads";
import { demoStores } from "@/lib/demo/accounts";
import { demoEmployees, type DemoStoreKey } from "@/lib/demo/schedule";
import type { Database } from "@/lib/supabase/database.types";
import {
  addSuggestion,
  dayInWeek,
  historyOf,
  NOT_ALLOWED,
  type Person,
  signIn,
  staffingSuggestion,
  tidyUpSuggestions,
  timeInWeek,
  visitor,
} from "./clients";

// Proves the four functions behind Approve, Skip, Undo and "Check coverage":
// what each one writes, when each one refuses, and that a refusal leaves
// nothing half done.
//
// A decision can never be removed, so these tests leave some behind until the
// next `pnpm db:seed`. Every test therefore makes a suggestion of its own, for
// a week of its own, and only looks at what belongs to it. The few that need a
// seeded recommendation undo their decision at the end.

type Functions = Database["public"]["Functions"];
type History = Awaited<ReturnType<typeof historyOf>>;
type Payload = StaffingSuggestion["payload"];

const NOT_PENDING = "JM001";
const TOO_LATE = "JM002";
const NOTHING_TO_UNDO = "JM003";
const SHIFT_WAS_CHANGED = "JM004";
const NOT_A_VALID_VALUE = "22023";
const OVERLAPS = "23P01";

const northside = demoStores.northside.storeId;
const lakeshore = demoStores.lakeshore.storeId;

let maya: Person; // Owner of Northside Shoes.
let noor: Person; // Owner of Lakeshore Outfitters.
let theo: Person; // Staff at Lakeshore Outfitters.

beforeAll(async () => {
  maya = await signIn("northsideOwner");
  noor = await signIn("lakeshoreOwner");
  theo = await signIn("lakeshoreStaff");
});

afterAll(async () => {
  try {
    await tidyUpSuggestions(maya);
    await tidyUpSuggestions(noor);
  } finally {
    for (const person of [maya, noor, theo]) {
      await person?.db.auth.signOut({ scope: "local" });
    }
  }
});

// ---------------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------------

type Caller = Pick<Person, "db">;

const approve = (
  { db }: Caller,
  id: string,
  outcome: Functions["approve_recommendation"]["Args"]["outcome"] = "done",
  editedPayload?: Payload,
) =>
  db.rpc("approve_recommendation", {
    target_recommendation: id,
    outcome,
    ...(editedPayload ? { edited_payload: editedPayload } : {}),
  });

const skip = (
  { db }: Caller,
  id: string,
  why: Pick<Functions["skip_recommendation"]["Args"], "reason" | "note"> = {},
) => db.rpc("skip_recommendation", { target_recommendation: id, ...why });

const undo = ({ db }: Caller, id: string) =>
  db.rpc("undo_recommendation", { target_recommendation: id });

const save = (
  { db }: Caller,
  storeId: string,
  suggestions: StaffingSuggestion[],
  filled: string[] = [],
) =>
  db.rpc("save_staffing_suggestions", {
    target_store: storeId,
    new_suggestions: suggestions,
    filled_suggestions: filled,
  });

/** The answer of a call that must work. */
async function mustWork<Data>(
  call: PromiseLike<{ data: Data; error: Error | null }>,
): Promise<NonNullable<Data>> {
  const { data, error } = await call;
  if (error) throw error;
  if (data === null || data === undefined) throw new Error("No answer");
  return data;
}

/**
 * Makes a call that must be refused with this code, and checks that nothing
 * about the recommendation changed: not its row, not the decision log, not its
 * actions, not its shift. Even an `updated_at` that moved would show.
 */
async function expectRefused(
  code: string,
  owner: Person,
  id: string,
  call: () => PromiseLike<{ data: unknown; error: { code: string } | null }>,
) {
  const before = await historyOf(owner, id);
  expect(before.recommendations).toHaveLength(1);
  const { data, error } = await call();
  expect(error?.code).toBe(code);
  expect(data).toBeNull();
  expect(await historyOf(owner, id)).toEqual(before);
}

const statusOf = (history: History) => history.recommendations[0].status;
const logOf = (history: History) =>
  history.decisions.map((row) => row.decision);
const actionsOf = (history: History) =>
  history.actions.map((row) => row.status);

// Each suggestion gets a week of its own, far from every other test's.
let weeksTaken = 0;
const unusedWeek = () => 300 + weeksTaken++;

/** A shift on the first day of a week, as a payload. */
const shiftIn = (
  week: number,
  {
    store = "northside",
    ...changes
  }: Partial<Payload> & {
    store?: DemoStoreKey;
  } = {},
): Payload => ({
  employeeId: demoEmployees.sam.id,
  startsAt: timeInWeek(store, week, "12:00"),
  endsAt: timeInWeek(store, week, "16:00"),
  breakMinutes: 15,
  ...changes,
});

/** A pending suggestion to give Sam a shift, in a week of its own. */
async function samsSuggestion() {
  const week = unusedWeek();
  const payload = shiftIn(week);
  const { id } = await addSuggestion(
    maya,
    "northside",
    staffingSuggestion("northside", week, { payload }),
  );
  return { id, week, payload };
}

const openSuggestion = (owner: Person, store: DemoStoreKey) =>
  addSuggestion(owner, store, staffingSuggestion(store, unusedWeek()));

/** The parts of a shift that come from the payload, in the payload's words. */
const asPayload = (shift: History["shifts"][number]): Payload => ({
  employeeId: shift.employee_id,
  startsAt: new Date(shift.starts_at).toISOString(),
  endsAt: new Date(shift.ends_at).toISOString(),
  breakMinutes: shift.break_minutes,
});

// ---------------------------------------------------------------------------
// Approve
// ---------------------------------------------------------------------------

describe("approving something Jambo cannot carry out yet", () => {
  async function seededRecommendation(kind: "reorder" | "markdown") {
    const { data, error } = await maya.db
      .from("recommendations")
      .select()
      .eq("generated_by", "seed")
      .eq("kind", kind)
      .single();
    if (error) throw error;
    // If not, an earlier run was stopped half-way. `pnpm db:seed` fixes that.
    expect(data.status).toBe("pending");
    return data;
  }

  test.each(["reorder", "markdown"] as const)(
    "a %s is logged as approved and waits for a connection, and no shift appears",
    async (kind) => {
      const { id, payload } = await seededRecommendation(kind);
      const allShifts = async () =>
        mustWork(maya.db.from("shifts").select().order("id"));
      const shiftsBefore = await allShifts();
      // An earlier run may have left lines in its log.
      const before = await historyOf(maya, id);
      try {
        const action = await mustWork(approve(maya, id, "needs_connection"));

        const after = await historyOf(maya, id);
        expect(statusOf(after)).toBe("approved");
        expect(after.decisions.slice(0, -1)).toEqual(before.decisions);
        expect(after.decisions.at(-1)).toMatchObject({
          store_id: northside,
          user_id: maya.userId,
          decision: "approved",
          original_payload: payload,
          final_payload: payload,
          skip_reason: null,
          skip_note: null,
        });
        expect(after.actions.slice(0, -1)).toEqual(before.actions);
        expect(after.actions.at(-1)).toEqual(action);
        expect(action).toMatchObject({
          store_id: northside,
          recommendation_id: id,
          decision_id: after.decisions.at(-1)?.id,
          kind,
          status: "needs_connection",
          result: {},
          executed_at: null,
        });
        expect(await allShifts()).toEqual(shiftsBefore);
      } finally {
        await undo(maya, id);
      }
      const undone = await historyOf(maya, id);
      expect(statusOf(undone)).toBe("pending");
      expect(logOf(undone).slice(-2)).toEqual(["approved", "undone"]);
      expect(actionsOf(undone).at(-1)).toBe("undone");
    },
  );

  test.each(["reorder", "markdown"] as const)(
    "a %s cannot be approved as done",
    async (kind) => {
      const { id } = await seededRecommendation(kind);
      try {
        await expectRefused(NOT_A_VALID_VALUE, maya, id, () =>
          approve(maya, id, "done"),
        );
      } finally {
        // Refused with JM003, and harmless, unless the approval got through.
        await undo(maya, id);
      }
    },
  );
});

describe("approving a staffing suggestion", () => {
  test("puts exactly the suggested shift on the schedule, as a draft from Jambo", async () => {
    const { id, payload } = await samsSuggestion();
    const action = await mustWork(approve(maya, id));

    const { recommendations, decisions, actions, shifts } = await historyOf(
      maya,
      id,
    );
    expect(recommendations[0].status).toBe("approved");
    expect(decisions).toHaveLength(1);
    expect(decisions[0]).toMatchObject({
      store_id: northside,
      user_id: maya.userId,
      decision: "approved",
      original_payload: payload,
      final_payload: payload,
    });
    expect(shifts).toHaveLength(1);
    expect(shifts[0]).toMatchObject({
      store_id: northside,
      recommendation_id: id,
      source: "jambo",
      status: "draft",
      published_at: null,
    });
    expect(asPayload(shifts[0])).toEqual(payload);
    expect(actions).toEqual([action]);
    expect(action).toMatchObject({
      decision_id: decisions[0].id,
      kind: "add_shift",
      status: "done",
      result: { shiftId: shifts[0].id },
    });
    expect(action.executed_at).not.toBeNull();
  });

  test("works for an open shift that nobody has yet", async () => {
    const { id, payload } = await openSuggestion(noor, "lakeshore");
    await mustWork(approve(noor, id));
    const { shifts, actions } = await historyOf(noor, id);
    expect(shifts).toHaveLength(1);
    expect(shifts[0].employee_id).toBeNull();
    expect(asPayload(shifts[0])).toEqual(payload);
    expect(actions[0]).toMatchObject({
      status: "done",
      result: { shiftId: shifts[0].id },
    });
  });

  test("with changes: keeps both versions, and the shift follows the changed one", async () => {
    const { id, week, payload } = await samsSuggestion();
    const edited = shiftIn(week, {
      employeeId: demoEmployees.diego.id,
      startsAt: timeInWeek("northside", week, "13:00"),
      endsAt: timeInWeek("northside", week, "18:30"),
      breakMinutes: 30,
    });
    await mustWork(approve(maya, id, "done", edited));

    const after = await historyOf(maya, id);
    expect(statusOf(after)).toBe("edited");
    // What Jambo suggested stays as it was.
    expect(after.recommendations[0].payload).toEqual(payload);
    expect(after.decisions).toHaveLength(1);
    expect(after.decisions[0]).toMatchObject({
      decision: "edited",
      original_payload: payload,
      final_payload: edited,
    });
    expect(after.shifts).toHaveLength(1);
    expect(asPayload(after.shifts[0])).toEqual(edited);
    expect(actionsOf(after)).toEqual(["done"]);
  });

  test("with changes that change nothing: logged as a plain approval", async () => {
    const { id, payload } = await samsSuggestion();
    // The same values in another order, as a form might send them.
    const { employeeId, startsAt, endsAt, breakMinutes } = payload;
    const same = { breakMinutes, endsAt, startsAt, employeeId };
    await mustWork(approve(maya, id, "done", same));

    const after = await historyOf(maya, id);
    expect(statusOf(after)).toBe("approved");
    expect(after.decisions).toHaveLength(1);
    expect(after.decisions[0]).toMatchObject({
      decision: "approved",
      original_payload: payload,
      final_payload: payload,
    });
  });

  test("a second approval is refused, and so is a skip after it", async () => {
    const { id } = await samsSuggestion();
    await mustWork(approve(maya, id));
    await expectRefused(NOT_PENDING, maya, id, () => approve(maya, id));
    await expectRefused(NOT_PENDING, maya, id, () => skip(maya, id));
  });

  test("two approvals at the same moment: one works and the other is refused", async () => {
    const { id } = await openSuggestion(maya, "northside");
    const answers = await Promise.all([approve(maya, id), approve(maya, id)]);
    const codes = answers.map(({ error }) => error?.code ?? "worked").sort();
    expect(codes).toEqual([NOT_PENDING, "worked"]);
    const after = await historyOf(maya, id);
    expect(logOf(after)).toEqual(["approved"]);
    expect(actionsOf(after)).toEqual(["done"]);
    expect(after.shifts).toHaveLength(1);
  });

  test.each(["pending", "failed", "undone"] as const)(
    'cannot end as "%s"',
    async (outcome) => {
      const { id } = await openSuggestion(maya, "northside");
      await expectRefused(NOT_A_VALID_VALUE, maya, id, () =>
        approve(maya, id, outcome),
      );
    },
  );

  // The function writes the decision and the status before the shift. So this
  // fails after two writes that worked, and both of them must be gone.
  test("is all or nothing: if the person already has a shift then, nothing is written", async () => {
    const { id, week } = await samsSuggestion();
    const inTheWay = await mustWork(
      maya.db
        .from("shifts")
        .insert({
          store_id: northside,
          employee_id: demoEmployees.sam.id,
          starts_at: timeInWeek("northside", week, "15:00"),
          ends_at: timeInWeek("northside", week, "19:00"),
        })
        .select("id")
        .single(),
    );
    try {
      await expectRefused(OVERLAPS, maya, id, () => approve(maya, id));
      const after = await historyOf(maya, id);
      expect(statusOf(after)).toBe("pending");
      expect(after).toMatchObject({ decisions: [], actions: [], shifts: [] });
    } finally {
      await maya.db.from("shifts").delete().eq("id", inTheWay.id);
    }
    // With the other shift gone, the very same approval works.
    await mustWork(approve(maya, id));
  });
});

test("a suggestion whose time has passed can be neither approved nor skipped", async () => {
  const { id } = await addSuggestion(
    maya,
    "northside",
    staffingSuggestion("northside", unusedWeek(), {
      expiresAt: new Date(Date.now() - 60_000).toISOString(),
    }),
  );
  await expectRefused(TOO_LATE, maya, id, () => approve(maya, id));
  await expectRefused(TOO_LATE, maya, id, () => skip(maya, id));
  expect((await historyOf(maya, id)).decisions).toEqual([]);
});

// ---------------------------------------------------------------------------
// Skip
// ---------------------------------------------------------------------------

describe("skipping", () => {
  test.each([
    {
      name: "with a reason",
      why: { reason: "already_handled" as const },
      saved: { skip_reason: "already_handled", skip_note: null },
    },
    {
      name: "with the owner's own words, without the spaces around them",
      why: { reason: "other" as const, note: "  My cousin covers it  " },
      saved: { skip_reason: "other", skip_note: "My cousin covers it" },
    },
    {
      name: "with a note of only spaces, which is no note",
      why: { reason: "other" as const, note: "   " },
      saved: { skip_reason: "other", skip_note: null },
    },
    {
      name: "without a reason",
      why: {},
      saved: { skip_reason: null, skip_note: null },
    },
  ])("$name", async ({ why, saved }) => {
    const { id, payload } = await openSuggestion(maya, "northside");
    const decision = await mustWork(skip(maya, id, why));

    const after = await historyOf(maya, id);
    expect(statusOf(after)).toBe("skipped");
    expect(after.decisions).toEqual([decision]);
    expect(decision).toMatchObject({
      store_id: northside,
      recommendation_id: id,
      user_id: maya.userId,
      decision: "skipped",
      original_payload: payload,
      final_payload: null,
      ...saved,
    });
    // Skipping does nothing in the store.
    expect(after).toMatchObject({ actions: [], shifts: [] });
  });
});

// ---------------------------------------------------------------------------
// Undo
// ---------------------------------------------------------------------------

describe("undoing", () => {
  test("a skip makes it pending again, and the log keeps the skip and adds the undo", async () => {
    const { id, payload } = await openSuggestion(maya, "northside");
    const skipped = await mustWork(skip(maya, id, { reason: "not_now" }));
    const undone = await mustWork(undo(maya, id));

    const after = await historyOf(maya, id);
    expect(statusOf(after)).toBe("pending");
    expect(after.decisions).toEqual([skipped, undone]);
    expect(undone).toMatchObject({
      decision: "undone",
      user_id: maya.userId,
      original_payload: payload,
      final_payload: null,
    });
  });

  test("an approval removes the shift, and approving again starts a second action", async () => {
    const { id, payload } = await samsSuggestion();
    await mustWork(approve(maya, id));
    const approved = await historyOf(maya, id);
    await mustWork(undo(maya, id));

    const undone = await historyOf(maya, id);
    expect(statusOf(undone)).toBe("pending");
    expect(undone.shifts).toEqual([]);
    expect(logOf(undone)).toEqual(["approved", "undone"]);
    expect(undone.decisions[0]).toEqual(approved.decisions[0]);
    expect(undone.actions).toEqual([
      {
        ...approved.actions[0],
        status: "undone",
        updated_at: undone.actions[0].updated_at,
      },
    ]);

    await mustWork(approve(maya, id));
    const again = await historyOf(maya, id);
    expect(statusOf(again)).toBe("approved");
    expect(logOf(again)).toEqual(["approved", "undone", "approved"]);
    expect(actionsOf(again)).toEqual(["undone", "done"]);
    expect(again.actions[0]).toEqual(undone.actions[0]);
    expect(again.shifts).toHaveLength(1);
    expect(asPayload(again.shifts[0])).toEqual(payload);
    expect(again.actions[1].result).toEqual({ shiftId: again.shifts[0].id });
  });

  test("an approval with changes works the same way", async () => {
    const { id, week } = await samsSuggestion();
    const edited = shiftIn(week, { breakMinutes: 0 });
    await mustWork(approve(maya, id, "done", edited));
    await mustWork(undo(maya, id));
    const after = await historyOf(maya, id);
    expect(statusOf(after)).toBe("pending");
    expect(logOf(after)).toEqual(["edited", "undone"]);
    expect(after.shifts).toEqual([]);
  });

  test("is refused when nothing was decided", async () => {
    const { id } = await openSuggestion(maya, "northside");
    await expectRefused(NOTHING_TO_UNDO, maya, id, () => undo(maya, id));
  });

  // The shift is still an unposted draft here. Only `updated_at` says that the
  // owner touched it, so this is the one test that needs that rule.
  test("is refused when the owner edited the shift since, and her edit stays", async () => {
    const { id } = await samsSuggestion();
    await mustWork(approve(maya, id));
    const [added] = (await historyOf(maya, id)).shifts;
    expect(added.updated_at).toBe(added.created_at);

    await mustWork(
      maya.db
        .from("shifts")
        .update({ note: "Bring the ladder" })
        .eq("id", added.id)
        .select("id")
        .single(),
    );
    const edited = await historyOf(maya, id);
    expect(edited.shifts).toEqual([
      {
        ...added,
        note: "Bring the ladder",
        updated_at: edited.shifts[0].updated_at,
      },
    ]);
    expect(edited.shifts[0]).toMatchObject({
      status: "draft",
      published_at: null,
    });
    expect(edited.shifts[0].updated_at).not.toBe(added.created_at);

    await expectRefused(SHIFT_WAS_CHANGED, maya, id, () => undo(maya, id));
    const after = await historyOf(maya, id);
    expect(statusOf(after)).toBe("approved");
    expect(logOf(after)).toEqual(["approved"]);
    expect(actionsOf(after)).toEqual(["done"]);
    expect(after.shifts[0].note).toBe("Bring the ladder");
  });

  test("is refused when the owner deleted the shift since", async () => {
    const { id } = await samsSuggestion();
    await mustWork(approve(maya, id));
    const [added] = (await historyOf(maya, id)).shifts;
    await mustWork(
      maya.db.from("shifts").delete().eq("id", added.id).select().single(),
    );
    await expectRefused(SHIFT_WAS_CHANGED, maya, id, () => undo(maya, id));
    expect(statusOf(await historyOf(maya, id))).toBe("approved");
  });

  // Nobody can remove the row of a posted week, and other test files count
  // those rows. So this does not post a week of its own: it posts the demo's
  // "this week" again, which is posted already, and puts its row back.
  test("is refused when the week was posted since", async () => {
    const thisWeek = 0;
    const { id } = await addSuggestion(
      maya,
      "northside",
      staffingSuggestion("northside", thisWeek, {
        payload: shiftIn(thisWeek, { employeeId: null }),
        // The first day of this week may be over already.
        expiresAt: timeInWeek("northside", unusedWeek(), "12:00"),
      }),
    );
    await mustWork(approve(maya, id));
    const [added] = (await historyOf(maya, id)).shifts;

    const weekStart = dayInWeek("northside", thisWeek);
    const weekRow = () =>
      mustWork(
        maya.db
          .from("schedule_weeks")
          .select()
          .eq("store_id", northside)
          .eq("week_start_date", weekStart)
          .single(),
      );
    const weekBefore = await weekRow();
    try {
      const posted = await mustWork(
        maya.db.rpc("post_schedule_week", {
          target_store: northside,
          week_start: weekStart,
        }),
      );
      await expectRefused(SHIFT_WAS_CHANGED, maya, id, () => undo(maya, id));
      const after = await historyOf(maya, id);
      expect(statusOf(after)).toBe("approved");
      expect(logOf(after)).toEqual(["approved"]);
      expect(actionsOf(after)).toEqual(["done"]);
      expect(after.shifts).toEqual([
        {
          ...added,
          status: "published",
          published_at: posted.published_at,
          updated_at: after.shifts[0].updated_at,
        },
      ]);
    } finally {
      // The shift first: deleting a posted shift adds one to the week's count.
      await maya.db.from("shifts").delete().eq("id", added.id);
      const { published_at, published_by, removed_since_published } =
        weekBefore;
      await maya.db
        .from("schedule_weeks")
        .update({ published_at, published_by, removed_since_published })
        .eq("id", weekBefore.id);
    }
    const weekAfter = await weekRow();
    expect(weekAfter).toEqual({
      ...weekBefore,
      updated_at: weekAfter.updated_at,
    });
  });
});

// ---------------------------------------------------------------------------
// Who may decide
// ---------------------------------------------------------------------------

describe("deciding is only for the store's own owner", () => {
  test.each([
    { name: "Noor on Northside's", who: () => noor, store: "northside" },
    { name: "Maya on Lakeshore's", who: () => maya, store: "lakeshore" },
    {
      name: "Theo (staff) on his own store's",
      who: () => theo,
      store: "lakeshore",
    },
  ] as const)(
    "$name recommendation: approve, skip and undo are refused",
    async ({ who, store }) => {
      const owner = { northside: maya, lakeshore: noor }[store];
      const { id } = await openSuggestion(owner, store);
      const person = who();
      await expectRefused(NOT_ALLOWED, owner, id, () => approve(person, id));
      await expectRefused(NOT_ALLOWED, owner, id, () => skip(person, id));

      // Something to undo, so it is the person who is refused.
      await mustWork(approve(owner, id));
      await expectRefused(NOT_ALLOWED, owner, id, () => undo(person, id));
      await mustWork(undo(owner, id));
    },
  );

  test("a visitor who is not signed in cannot call any of the four functions", async () => {
    const nobody = { db: visitor() };
    const { id } = await openSuggestion(maya, "northside");
    const suggestion = staffingSuggestion("northside", unusedWeek());
    for (const call of [
      () => approve(nobody, id),
      () => skip(nobody, id),
      () => undo(nobody, id),
      () => save(nobody, northside, [suggestion], [id]),
    ]) {
      const before = await historyOf(maya, id);
      const { data, error } = await call();
      expect(error?.code).toBe(NOT_ALLOWED);
      // Stopped at the door, not by a rule inside the function.
      expect(error?.message).toContain("permission denied for function");
      expect(data).toBeNull();
      expect(await historyOf(maya, id)).toEqual(before);
    }
  });
});

// ---------------------------------------------------------------------------
// Saving what "Check coverage" found
// ---------------------------------------------------------------------------

describe("saving staffing suggestions", () => {
  const withKey = async ({ db }: Person, dedupeKey: string) =>
    mustWork(
      db
        .from("recommendations")
        .select()
        .eq("dedupe_key", dedupeKey)
        .order("created_at"),
    );

  test("adds a pending suggestion from the rules, and the same one twice adds nothing", async () => {
    const suggestion = staffingSuggestion("northside", unusedWeek());
    const added = await mustWork(save(maya, northside, [suggestion]));
    expect(added).toHaveLength(1);
    const { expires_at, ...rest } = added[0];
    expect(rest).toMatchObject({
      store_id: northside,
      kind: "add_shift",
      category: "staffing",
      generated_by: "rules",
      status: "pending",
      title: suggestion.title,
      summary: suggestion.summary,
      metrics: suggestion.metrics,
      reasons_for: suggestion.reasonsFor,
      reasons_against: suggestion.reasonsAgainst,
      evidence: suggestion.evidence,
      payload: suggestion.payload,
      impact_cents: suggestion.impactCents,
      confidence: suggestion.confidence,
      for_date: suggestion.forDate,
      dedupe_key: suggestion.dedupeKey,
      generator_version: suggestion.generatorVersion,
    });
    expect(Date.parse(expires_at ?? "")).toBe(Date.parse(suggestion.expiresAt));

    expect(await mustWork(save(maya, northside, [suggestion]))).toEqual([]);
    expect(await withKey(maya, suggestion.dedupeKey)).toEqual(added);
  });

  test("does not suggest again what the owner skipped", async () => {
    const suggestion = staffingSuggestion("northside", unusedWeek());
    const { id } = await addSuggestion(maya, "northside", suggestion);
    await mustWork(skip(maya, id));
    expect(await mustWork(save(maya, northside, [suggestion]))).toEqual([]);
    const rows = await withKey(maya, suggestion.dedupeKey);
    expect(rows).toMatchObject([{ id, status: "skipped" }]);
  });

  test("expires what is no longer needed, and may suggest it again as a new row", async () => {
    const suggestion = staffingSuggestion("northside", unusedWeek());
    const first = await addSuggestion(maya, "northside", suggestion);

    expect(await mustWork(save(maya, northside, [], [first.id]))).toEqual([]);
    const [expired] = await withKey(maya, suggestion.dedupeKey);
    expect(expired).toEqual({
      ...first,
      status: "expired",
      updated_at: expired.updated_at,
    });

    const second = await addSuggestion(maya, "northside", suggestion);
    expect(second.id).not.toBe(first.id);
    expect(second.status).toBe("pending");
    expect(await withKey(maya, suggestion.dedupeKey)).toEqual([
      expired,
      second,
    ]);
  });

  test("never expires a decided suggestion or another kind of recommendation", async () => {
    const { id } = await openSuggestion(maya, "northside");
    await mustWork(skip(maya, id));
    const [reorder] = await mustWork(
      maya.db
        .from("recommendations")
        .select()
        .eq("generated_by", "seed")
        .eq("kind", "reorder"),
    );
    expect(reorder.status).toBe("pending");
    const before = await historyOf(maya, id);

    await mustWork(save(maya, northside, [], [id, reorder.id]));

    expect(await historyOf(maya, id)).toEqual(before);
    expect((await historyOf(maya, reorder.id)).recommendations).toEqual([
      reorder,
    ]);
  });

  test("ignores the ids of another store's suggestions", async () => {
    const { id } = await openSuggestion(noor, "lakeshore");
    const before = await historyOf(noor, id);
    for (const storeId of [northside, lakeshore]) {
      expect(await mustWork(save(maya, storeId, [], [id]))).toEqual([]);
      expect(await historyOf(noor, id)).toEqual(before);
    }
  });

  test("an owner cannot save into another store", async () => {
    for (const { stranger, store, owner } of [
      { stranger: maya, store: "lakeshore", owner: noor },
      { stranger: noor, store: "northside", owner: maya },
    ] as const) {
      const suggestion = staffingSuggestion(store, unusedWeek());
      const { data, error } = await save(stranger, demoStores[store].storeId, [
        suggestion,
      ]);
      expect(error?.code).toBe(NOT_ALLOWED);
      expect(data).toBeNull();
      expect(await withKey(owner, suggestion.dedupeKey)).toEqual([]);
    }
  });

  test("Theo (staff) cannot add one, and his list of filled ones expires nothing", async () => {
    const suggestion = staffingSuggestion("lakeshore", unusedWeek());
    const { data, error } = await save(theo, lakeshore, [suggestion]);
    expect(error?.code).toBe(NOT_ALLOWED);
    expect(data).toBeNull();
    expect(await withKey(noor, suggestion.dedupeKey)).toEqual([]);

    const { id } = await openSuggestion(noor, "lakeshore");
    const before = await historyOf(noor, id);
    expect(await mustWork(save(theo, lakeshore, [], [id]))).toEqual([]);
    expect(await historyOf(noor, id)).toEqual(before);
  });
});
