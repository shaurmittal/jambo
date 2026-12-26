import { randomUUID } from "node:crypto";
import { afterAll, beforeAll, describe, expect, test } from "vitest";
import { demoStores } from "@/lib/demo/accounts";
import type { DemoStoreKey } from "@/lib/demo/schedule";
import type { Database } from "@/lib/supabase/database.types";
import {
  addSuggestion,
  historyOf,
  howBlocked,
  NOT_ALLOWED,
  type Person,
  recommendationTables,
  signIn,
  staffingSuggestion,
  SUGGESTED_COST_CENTS,
  tidyUpSuggestions,
  timeInWeek,
  todaySeenBy,
  visitor,
} from "./clients";

// Proves who can read and write recommendations, the decision log and the
// actions, and the rules the database keeps by itself.
//
// A decision can never be removed, so these tests leave some behind until the
// next `pnpm db:seed`. That is why nothing here counts a whole store's
// decisions or actions, and why every test works on suggestions of its own.
//
// Refused inserts are sent without `.select()`: see `howBlocked`.

type Tables = Database["public"]["Tables"];

/** The other codes Postgres gives when a rule of a table is broken. */
const BREAKS_A_CHECK = "23514";
const ALREADY_EXISTS = "23505";
const NO_SUCH_LINKED_ROW = "23503";

const northside = demoStores.northside.storeId;
const lakeshore = demoStores.lakeshore.storeId;

let maya: Person; // Owner of Northside Shoes.
let noor: Person; // Owner of Lakeshore Outfitters.
let theo: Person; // Staff at Lakeshore Outfitters.

/** An approved suggestion in each store: it has a decision, action and shift. */
let mayas: Approved;
let noors: Approved;

beforeAll(async () => {
  maya = await signIn("northsideOwner");
  noor = await signIn("lakeshoreOwner");
  theo = await signIn("lakeshoreStaff");
  mayas = await approvedSuggestion(maya, "northside");
  noors = await approvedSuggestion(noor, "lakeshore");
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

// Each suggestion gets a week of its own, far from every other test's.
let weeksTaken = 0;
const unusedWeek = () => 200 + weeksTaken++;

const pendingSuggestion = (owner: Person, store: DemoStoreKey) =>
  addSuggestion(owner, store, staffingSuggestion(store, unusedWeek()));

type Approved = Awaited<ReturnType<typeof approvedSuggestion>>;

async function approvedSuggestion(owner: Person, store: DemoStoreKey) {
  const { id } = await pendingSuggestion(owner, store);
  const { error } = await owner.db.rpc("approve_recommendation", {
    target_recommendation: id,
    outcome: "done",
  });
  if (error) throw error;
  const { recommendations, decisions, actions, shifts } = await historyOf(
    owner,
    id,
  );
  expect([decisions, actions, shifts].map((rows) => rows.length)).toEqual([
    1, 1, 1,
  ]);
  return {
    recommendation: recommendations[0],
    decision: decisions[0],
    action: actions[0],
    shift: shifts[0],
  };
}

/** The id of the approved suggestion's row in each table. */
const idsOf = ({ recommendation, decision, action }: Approved) => ({
  recommendations: recommendation.id,
  recommendation_decisions: decision.id,
  actions: action.id,
});

/** Runs something that must not change anything about a recommendation. */
async function expectUnchanged(
  owner: Person,
  recommendationId: string,
  run: () => Promise<void>,
) {
  const before = await historyOf(owner, recommendationId);
  expect(before.recommendations).toHaveLength(1);
  await run();
  expect(await historyOf(owner, recommendationId)).toEqual(before);
}

// ---------------------------------------------------------------------------
// Reading
// ---------------------------------------------------------------------------

describe("each owner sees only their own store's recommendations", () => {
  test("Maya sees Northside's recommendations, decisions and actions, and no others", async () => {
    const seen = await todaySeenBy(maya);
    const seeded = seen.recommendations.filter(
      (row) => row.generated_by === "seed",
    );
    expect(seeded.map((row) => row.kind).sort()).toEqual([
      "markdown",
      "reorder",
    ]);
    for (const table of recommendationTables) {
      expect(seen[table].map((row) => row.id)).toContain(idsOf(mayas)[table]);
      expect(new Set(seen[table].map((row) => row.store_id))).toEqual(
        new Set([northside]),
      );
    }
  });

  test("Noor sees Lakeshore's recommendations, decisions and actions, and no others", async () => {
    const seen = await todaySeenBy(noor);
    const seeded = seen.recommendations.filter(
      (row) => row.generated_by === "seed",
    );
    expect(seeded.map((row) => row.kind)).toEqual(["markdown"]);
    for (const table of recommendationTables) {
      expect(seen[table].map((row) => row.id)).toContain(idsOf(noors)[table]);
      expect(new Set(seen[table].map((row) => row.store_id))).toEqual(
        new Set([lakeshore]),
      );
    }
  });

  test.each(recommendationTables)(
    "neither owner can read the other's %s, even when asking by id or by store",
    async (table) => {
      for (const { owner, storeId, rows, stranger } of [
        { owner: maya, storeId: northside, rows: mayas, stranger: noor },
        { owner: noor, storeId: lakeshore, rows: noors, stranger: maya },
      ]) {
        const id = idsOf(rows)[table];
        const own = await owner.db.from(table).select("id").eq("id", id);
        expect(own.data).toEqual([{ id }]);
        for (const { data, error } of await Promise.all([
          stranger.db.from(table).select().eq("id", id),
          stranger.db.from(table).select().eq("store_id", storeId),
        ])) {
          expect(error).toBeNull();
          expect(data).toEqual([]);
        }
      }
    },
  );
});

describe("Theo (staff) reads nothing that gives pay away", () => {
  test.each(recommendationTables)(
    "he reads nothing from %s, while Noor can read his store's rows there",
    async (table) => {
      const { data: noorsRows } = await noor.db.from(table).select("id");
      expect(noorsRows?.length).toBeGreaterThan(0);
      const { data, error } = await theo.db.from(table).select();
      expect(error).toBeNull();
      expect(data).toEqual([]);
    },
  );

  test("he sees the shift a suggestion became, but never what it costs", async () => {
    const { id } = await pendingSuggestion(noor, "lakeshore");
    const costSeenBy = ({ db }: Person) =>
      db.from("recommendations").select("metrics->costCents").eq("id", id);
    expect((await costSeenBy(noor)).data).toEqual([
      { costCents: SUGGESTED_COST_CENTS },
    ]);
    expect(await costSeenBy(theo)).toMatchObject({ data: [], error: null });

    const approved = await noor.db.rpc("approve_recommendation", {
      target_recommendation: id,
      outcome: "done",
    });
    if (approved.error) throw approved.error;

    // He may see the shift: it is on his store's schedule.
    const seen = await historyOf(theo, id);
    expect(seen.shifts).toHaveLength(1);
    expect(seen.shifts[0].recommendation_id).toBe(id);
    // A new column has to be added here by hand. Before you do: may staff see
    // it? If it holds money, or money can be worked out from it, they may not.
    expect(Object.keys(seen.shifts[0]).sort()).toEqual([
      "break_minutes",
      "created_at",
      "employee_id",
      "ends_at",
      "id",
      "note",
      "published_at",
      "recommendation_id",
      "source",
      "starts_at",
      "status",
      "store_id",
      "updated_at",
    ]);

    // The id on the shift leads nowhere, also when he asks through the shift.
    expect(seen).toMatchObject({
      recommendations: [],
      decisions: [],
      actions: [],
    });
    const byId = await Promise.all([
      theo.db
        .from("recommendation_decisions")
        .select()
        .eq("id", approved.data.decision_id),
      theo.db.from("actions").select().eq("id", approved.data.id),
    ]);
    for (const { data, error } of byId) {
      expect(error).toBeNull();
      expect(data).toEqual([]);
    }
    const throughTheShift = ({ db }: Person) =>
      db
        .from("shifts")
        .select("recommendations(id)")
        .eq("recommendation_id", id);
    expect((await throughTheShift(noor)).data).toEqual([
      { recommendations: { id } },
    ]);
    expect(await throughTheShift(theo)).toMatchObject({
      data: [{ recommendations: null }],
      error: null,
    });
  });
});

test.each(recommendationTables)(
  "a visitor who is not signed in cannot read %s",
  async (table) => {
    const { data, error } = await visitor().from(table).select();
    expect(error?.code).toBe(NOT_ALLOWED);
    expect(data).toBeNull();
  },
);

// ---------------------------------------------------------------------------
// Writing recommendations
// ---------------------------------------------------------------------------

/** A staffing suggestion as a row, which an owner may add to her own store. */
function suggestionRow(
  store: DemoStoreKey,
  changes: Partial<Tables["recommendations"]["Insert"]> = {},
): Tables["recommendations"]["Insert"] & { id: string } {
  const suggestion = staffingSuggestion(store, unusedWeek());
  return {
    store_id: demoStores[store].storeId,
    kind: "add_shift",
    category: "staffing",
    title: suggestion.title,
    summary: suggestion.summary,
    metrics: suggestion.metrics,
    reasons_for: suggestion.reasonsFor,
    reasons_against: suggestion.reasonsAgainst,
    evidence: suggestion.evidence,
    payload: suggestion.payload,
    impact_cents: suggestion.impactCents,
    confidence: suggestion.confidence,
    status: "pending",
    for_date: suggestion.forDate,
    dedupe_key: suggestion.dedupeKey,
    generated_by: "rules",
    ...changes,
    id: randomUUID(),
  };
}

const addRecommendation = (
  { db }: Person,
  row: Tables["recommendations"]["Insert"],
) => db.from("recommendations").insert(row);

const findRecommendation = async ({ db }: Person, id: string) => {
  const { data, error } = await db
    .from("recommendations")
    .select()
    .eq("id", id);
  if (error) throw error;
  return data;
};

describe("adding a recommendation", () => {
  // The rows refused below differ from this one in a single thing, so it is
  // that thing they are refused for.
  test("an owner can add a pending staffing suggestion from the rules", async () => {
    const row = suggestionRow("northside");
    expect((await addRecommendation(maya, row)).error).toBeNull();
    expect(await findRecommendation(maya, row.id)).toHaveLength(1);
  });

  test.each<{
    name: string;
    changes: Partial<Tables["recommendations"]["Row"]>;
  }>([
    {
      name: "a reorder",
      changes: { kind: "reorder", category: "inventory" },
    },
    { name: "a reorder tagged as staffing", changes: { kind: "reorder" } },
    { name: "a shift tagged as pricing", changes: { category: "pricing" } },
    { name: "one that claims to be seeded", changes: { generated_by: "seed" } },
    {
      name: "one that claims to be from a model",
      changes: { generated_by: "model" },
    },
    { name: "one already approved", changes: { status: "approved" } },
    { name: "one already edited", changes: { status: "edited" } },
    { name: "one already skipped", changes: { status: "skipped" } },
    { name: "one already expired", changes: { status: "expired" } },
  ])("an owner cannot add $name", async ({ changes }) => {
    const row = suggestionRow("northside", changes);
    expect(await howBlocked(addRecommendation(maya, row))).toBe(
      "refused by policy",
    );
    expect(await findRecommendation(maya, row.id)).toEqual([]);
  });

  test("an owner cannot add one to the other store", async () => {
    for (const { stranger, store, owner } of [
      { stranger: maya, store: "lakeshore", owner: noor },
      { stranger: noor, store: "northside", owner: maya },
    ] as const) {
      const row = suggestionRow(store);
      expect(await howBlocked(addRecommendation(stranger, row))).toBe(
        "refused by policy",
      );
      expect(await findRecommendation(owner, row.id)).toEqual([]);
    }
  });

  test("Theo (staff) cannot add one to his own store", async () => {
    const row = suggestionRow("lakeshore");
    expect(await howBlocked(addRecommendation(theo, row))).toBe(
      "refused by policy",
    );
    expect(await findRecommendation(noor, row.id)).toEqual([]);
  });
});

describe("changing a recommendation", () => {
  test.each<[string, Tables["recommendations"]["Update"]]>([
    ["title", { title: "Changed" }],
    ["summary", { summary: "Changed" }],
    ["payload", { payload: { changed: true } }],
    ["metrics", { metrics: { changed: true } }],
    ["evidence", { evidence: { changed: true } }],
    ["reasons_for", { reasons_for: ["Changed"] }],
    ["reasons_against", { reasons_against: ["Changed"] }],
    ["impact_cents", { impact_cents: 1 }],
    ["confidence", { confidence: "high" }],
    ["kind", { kind: "reorder" }],
    ["category", { category: "pricing" }],
    ["for_date", { for_date: "2030-01-01" }],
    ["expires_at", { expires_at: null }],
    ["dedupe_key", { dedupe_key: "db-test:changed" }],
    ["generated_by", { generated_by: "model" }],
    ["generator_version", { generator_version: "changed" }],
    ["store_id", { store_id: lakeshore }],
    ["created_at", { created_at: "2020-01-01T00:00:00Z" }],
  ])("an owner cannot change its %s", async (_column, change) => {
    const { id } = mayas.recommendation;
    await expectUnchanged(maya, id, async () => {
      expect(
        await howBlocked(
          maya.db
            .from("recommendations")
            .update(change)
            .eq("id", id)
            .select("id"),
        ),
      ).toBe("no privilege");
    });
  });

  test("an owner can change its status, and nothing else moves with it", async () => {
    const before = await pendingSuggestion(maya, "northside");
    const { data, error } = await maya.db
      .from("recommendations")
      .update({ status: "expired" })
      .eq("id", before.id)
      .select();
    expect(error).toBeNull();
    expect(data).toEqual([
      { ...before, status: "expired", updated_at: data?.[0].updated_at },
    ]);
  });

  test("changing the status changes zero rows for the other store's owner and for staff", async () => {
    for (const { person, owner, id } of [
      { person: noor, owner: maya, id: mayas.recommendation.id },
      { person: maya, owner: noor, id: noors.recommendation.id },
      { person: theo, owner: noor, id: noors.recommendation.id },
    ]) {
      await expectUnchanged(owner, id, async () => {
        const update = person.db
          .from("recommendations")
          .update({ status: "skipped" })
          .eq("id", id)
          .select("id");
        expect(await howBlocked(update)).toBe("zero rows");
      });
    }
  });

  test("nobody can delete one", async () => {
    // Without decisions or a shift, so nothing but the access rule keeps it.
    const { id } = await pendingSuggestion(noor, "lakeshore");
    await expectUnchanged(noor, id, async () => {
      for (const { db } of [noor, theo, maya]) {
        expect(
          await howBlocked(
            db.from("recommendations").delete().eq("id", id).select("id"),
          ),
        ).toBe("no privilege");
      }
    });
  });
});

// ---------------------------------------------------------------------------
// The decision log
// ---------------------------------------------------------------------------

/** A plain skip, which an owner may add for a recommendation of her store. */
const skipRow = (
  { id, store_id }: Tables["recommendations"]["Row"],
  { userId }: Person,
): Tables["recommendation_decisions"]["Insert"] & { id: string } => ({
  id: randomUUID(),
  store_id,
  recommendation_id: id,
  user_id: userId,
  decision: "skipped",
  original_payload: { from: "a database test" },
});

const addDecision = (
  { db }: Person,
  row: Tables["recommendation_decisions"]["Insert"],
) => db.from("recommendation_decisions").insert(row);

describe("the decision log is append-only", () => {
  // Noor made this decision. If the owner herself cannot change it, and the
  // refusal is about the table and not about the row, then nobody can.
  test.each<[string, Tables["recommendation_decisions"]["Update"]]>([
    ["decision", { decision: "edited" }],
    ["original_payload", { original_payload: {} }],
    ["final_payload", { final_payload: {} }],
    ["user_id", { user_id: "00000000-0000-4000-8000-000000000000" }],
    ["decided_at", { decided_at: "2020-01-01T00:00:00Z" }],
    ["skip_reason", { skip_reason: "other" }],
    ["skip_note", { skip_note: "Changed" }],
  ])(
    "no owner and no staff member can change a decision's %s",
    async (_column, change) => {
      const { id, recommendation_id } = noors.decision;
      await expectUnchanged(noor, recommendation_id, async () => {
        for (const { db } of [noor, theo, maya]) {
          expect(
            await howBlocked(
              db
                .from("recommendation_decisions")
                .update(change)
                .eq("id", id)
                .select("id"),
            ),
          ).toBe("no privilege");
        }
      });
    },
  );

  test("no owner and no staff member can delete a decision", async () => {
    // One that no action points at, so nothing but the access rule keeps it.
    const recommendation = await pendingSuggestion(noor, "lakeshore");
    const skipped = await noor.db.rpc("skip_recommendation", {
      target_recommendation: recommendation.id,
    });
    if (skipped.error) throw skipped.error;
    await expectUnchanged(noor, recommendation.id, async () => {
      for (const { db } of [noor, theo, maya]) {
        expect(
          await howBlocked(
            db
              .from("recommendation_decisions")
              .delete()
              .eq("id", skipped.data.id)
              .select("id"),
          ),
        ).toBe("no privilege");
      }
    });
  });
});

describe("adding a decision", () => {
  // As above: the refused rows differ from this one in a single thing.
  test("an owner can add one under her own name", async () => {
    const recommendation = await pendingSuggestion(maya, "northside");
    const row = skipRow(recommendation, maya);
    expect((await addDecision(maya, row)).error).toBeNull();
    const { decisions } = await historyOf(maya, recommendation.id);
    expect(decisions.map(({ id }) => id)).toEqual([row.id]);
  });

  test("an owner cannot add one under somebody else's name", async () => {
    await expectUnchanged(maya, mayas.recommendation.id, async () => {
      const row = skipRow(mayas.recommendation, noor);
      expect(await howBlocked(addDecision(maya, row))).toBe(
        "refused by policy",
      );
    });
  });

  test("an owner cannot add one for the other store, whichever store she names", async () => {
    await expectUnchanged(noor, noors.recommendation.id, async () => {
      const row = skipRow(noors.recommendation, maya);
      expect(await howBlocked(addDecision(maya, row))).toBe(
        "refused by policy",
      );
      // Naming her own store passes the policy, and then the link refuses.
      const { error } = await addDecision(maya, {
        ...row,
        store_id: northside,
      });
      expect(error?.code).toBe(NO_SUCH_LINKED_ROW);
    });
    const { decisions } = await historyOf(maya, noors.recommendation.id);
    expect(decisions).toEqual([]);
  });

  test("Theo (staff) cannot add one", async () => {
    await expectUnchanged(noor, noors.recommendation.id, async () => {
      const row = skipRow(noors.recommendation, theo);
      expect(await howBlocked(addDecision(theo, row))).toBe(
        "refused by policy",
      );
    });
  });
});

// ---------------------------------------------------------------------------
// Actions
// ---------------------------------------------------------------------------

/** A decision without an action, made straight in the log by the owner. */
async function bareDecision(owner: Person, store: DemoStoreKey) {
  const recommendation = await pendingSuggestion(owner, store);
  const row = {
    ...skipRow(recommendation, owner),
    decision: "approved" as const,
    final_payload: recommendation.payload,
  };
  const { error } = await addDecision(owner, row);
  if (error) throw error;
  return row;
}

const actionRow = (
  decision: Awaited<ReturnType<typeof bareDecision>>,
  changes: Partial<Tables["actions"]["Insert"]> = {},
): Tables["actions"]["Insert"] => ({
  store_id: decision.store_id,
  recommendation_id: decision.recommendation_id,
  decision_id: decision.id,
  kind: "reorder",
  status: "needs_connection",
  ...changes,
});

const addAction = ({ db }: Person, row: Tables["actions"]["Insert"]) =>
  db.from("actions").insert(row);

describe("actions", () => {
  test("an owner can add one for a decision in her own store", async () => {
    const decision = await bareDecision(noor, "lakeshore");
    expect((await addAction(noor, actionRow(decision))).error).toBeNull();
    const { actions } = await historyOf(noor, decision.recommendation_id);
    expect(actions).toHaveLength(1);
  });

  test("staff and the other store's owner cannot add one", async () => {
    const decision = await bareDecision(noor, "lakeshore");
    await expectUnchanged(noor, decision.recommendation_id, async () => {
      for (const person of [theo, maya]) {
        expect(await howBlocked(addAction(person, actionRow(decision)))).toBe(
          "refused by policy",
        );
      }
      // Naming her own store passes the policy, and then the link refuses.
      const { error } = await addAction(
        maya,
        actionRow(decision, { store_id: northside }),
      );
      expect(error?.code).toBe(NO_SUCH_LINKED_ROW);
    });
  });

  test("an owner can change the status, and nothing else moves with it", async () => {
    const { action } = await approvedSuggestion(maya, "northside");
    const { data, error } = await maya.db
      .from("actions")
      .update({ status: "undone" })
      .eq("id", action.id)
      .select();
    expect(error).toBeNull();
    expect(data).toEqual([
      { ...action, status: "undone", updated_at: data?.[0].updated_at },
    ]);
  });

  test.each<[string, Tables["actions"]["Update"]]>([
    ["kind", { kind: "reorder" }],
    ["result", { result: { changed: true } }],
    ["executed_at", { executed_at: "2020-01-01T00:00:00Z" }],
    ["decision_id", { decision_id: "00000000-0000-4000-8000-000000000000" }],
    [
      "recommendation_id",
      { recommendation_id: "00000000-0000-4000-8000-000000000000" },
    ],
    ["store_id", { store_id: lakeshore }],
    ["created_at", { created_at: "2020-01-01T00:00:00Z" }],
  ])("an owner cannot change its %s", async (_column, change) => {
    const { id, recommendation_id } = mayas.action;
    await expectUnchanged(maya, recommendation_id, async () => {
      expect(
        await howBlocked(
          maya.db.from("actions").update(change).eq("id", id).select("id"),
        ),
      ).toBe("no privilege");
    });
  });

  test("changing the status changes zero rows for staff and for the other store's owner", async () => {
    const { id, recommendation_id } = noors.action;
    await expectUnchanged(noor, recommendation_id, async () => {
      for (const { db } of [theo, maya]) {
        const update = db
          .from("actions")
          .update({ status: "failed" })
          .eq("id", id)
          .select("id");
        expect(await howBlocked(update)).toBe("zero rows");
      }
    });
  });

  test("nobody can delete one", async () => {
    const { id, recommendation_id } = noors.action;
    await expectUnchanged(noor, recommendation_id, async () => {
      for (const { db } of [noor, theo, maya]) {
        expect(
          await howBlocked(
            db.from("actions").delete().eq("id", id).select("id"),
          ),
        ).toBe("no privilege");
      }
    });
  });
});

// ---------------------------------------------------------------------------
// Rules the database keeps by itself
// ---------------------------------------------------------------------------

describe("the database itself refuses", () => {
  test("a suggestion without a reason against", async () => {
    const good = staffingSuggestion("northside", unusedWeek());
    const saved = await maya.db.rpc("save_staffing_suggestions", {
      target_store: northside,
      new_suggestions: [{ ...good, reasonsAgainst: [] }],
      filled_suggestions: [],
    });
    expect(saved.error?.code).toBe(BREAKS_A_CHECK);
    expect(saved.error?.message).toContain("reasons_against");
    expect(saved.data).toBeNull();

    // Written straight to the table, and with something that is not a list.
    for (const reasons_against of [[], "It costs money."]) {
      const row = suggestionRow("northside", { reasons_against });
      const { error } = await addRecommendation(maya, row);
      expect(error?.code).toBe(BREAKS_A_CHECK);
      expect(await findRecommendation(maya, row.id)).toEqual([]);
    }
    const { data } = await maya.db
      .from("recommendations")
      .select()
      .eq("dedupe_key", good.dedupeKey);
    expect(data).toEqual([]);
  });

  test.each(["reorder", "markdown"] as const)(
    "a %s marked as done, because Jambo cannot do that yet",
    async (kind) => {
      const decision = await bareDecision(maya, "northside");
      await expectUnchanged(maya, decision.recommendation_id, async () => {
        const { error } = await addAction(
          maya,
          actionRow(decision, {
            kind,
            status: "done",
            executed_at: new Date().toISOString(),
          }),
        );
        expect(error?.code).toBe(BREAKS_A_CHECK);
        expect(error?.message).toContain("actions_done_only_when_possible");
      });
    },
  );

  describe("a shift that", () => {
    /** An open shift that says it came from this recommendation. */
    const addShiftFrom = (
      recommendation_id: string,
      changes: Partial<Tables["shifts"]["Insert"]> = {},
    ) => {
      const week = unusedWeek();
      return maya.db.from("shifts").insert({
        store_id: northside,
        employee_id: null,
        starts_at: timeInWeek("northside", week, "12:00"),
        ends_at: timeInWeek("northside", week, "16:00"),
        source: "jambo",
        recommendation_id,
        ...changes,
      });
    };

    test("comes from a recommendation that already has a shift", async () => {
      const { id } = mayas.recommendation;
      await expectUnchanged(maya, id, async () => {
        const { error } = await addShiftFrom(id);
        expect(error?.code).toBe(ALREADY_EXISTS);
        expect(error?.message).toContain("shifts_recommendation_id_key");
      });
    });

    test("comes from a recommendation, but says a person made it", async () => {
      const { id } = await pendingSuggestion(maya, "northside");
      await expectUnchanged(maya, id, async () => {
        const { error } = await addShiftFrom(id, { source: "manual" });
        expect(error?.code).toBe(BREAKS_A_CHECK);
        expect(error?.message).toContain("shifts_recommendation_is_from_jambo");
      });
    });

    test("comes from the other store's recommendation", async () => {
      const { id } = await pendingSuggestion(noor, "lakeshore");
      const { error } = await addShiftFrom(id);
      expect(error?.code).toBe(NO_SUCH_LINKED_ROW);
      expect((await historyOf(maya, id)).shifts).toEqual([]);
    });
  });
});
