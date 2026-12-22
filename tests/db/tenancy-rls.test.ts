import { afterAll, beforeAll, describe, expect, test } from "vitest";
import { demoStores } from "@/lib/demo/accounts";
import { NOT_ALLOWED, type Person, signIn, visitor } from "./clients";

// Proves that the access rules in the tenancy migration keep each store's data
// private. Counts and ids are exact on purpose: a rule that is even slightly
// too loose must fail a test here.
//
// A blocked write shows up in one of two ways:
// - An error with the code NOT_ALLOWED.
// - For an update or delete on store_hours: no error, and zero rows changed.
//   The database acts as if the row does not exist.

const northside = demoStores.northside;
const lakeshore = demoStores.lakeshore;

let maya: Person; // Owner of Northside Shoes.
let noor: Person; // Owner of Lakeshore Outfitters.
let theo: Person; // Staff at Lakeshore Outfitters.

beforeAll(async () => {
  maya = await signIn("northsideOwner");
  noor = await signIn("lakeshoreOwner");
  theo = await signIn("lakeshoreStaff");
});

afterAll(async () => {
  // "local" ends only the sessions made here. The default would also sign the
  // demo users out of any browser they are using.
  for (const person of [maya, noor, theo]) {
    await person?.db.auth.signOut({ scope: "local" });
  }
});

/** The opening hours this person can see for a store, Sunday first. */
async function hoursSeenBy(person: Person, storeId: string) {
  const { data, error } = await person.db
    .from("store_hours")
    .select()
    .eq("store_id", storeId)
    .order("weekday");
  if (error) throw error;
  return data;
}

/** One weekday's row, read by someone who is allowed to see it. */
async function hoursRow(person: Person, storeId: string, weekday: number) {
  const row = (await hoursSeenBy(person, storeId)).find(
    (hours) => hours.weekday === weekday,
  );
  if (!row) throw new Error("Hours are missing. Run `pnpm db:reset` first.");
  return row;
}

/** Everything this person can read, with no filter at all. */
async function everythingSeenBy({ db }: Person) {
  const [stores, organizations, profiles, memberships, hours] =
    await Promise.all([
      db.from("stores").select("id"),
      db.from("organizations").select("id"),
      db.from("profiles").select("id"),
      db.from("memberships").select("user_id, store_id, role"),
      db.from("store_hours").select("store_id, weekday").order("weekday"),
    ]);
  for (const { error } of [
    stores,
    organizations,
    profiles,
    memberships,
    hours,
  ]) {
    if (error) throw error;
  }
  return {
    stores: stores.data,
    organizations: organizations.data,
    profiles: profiles.data,
    memberships: memberships.data,
    hours: hours.data,
  };
}

/** Exactly what a member of one store, and of no other, should see. */
function onlyOwnStore(
  { userId }: Person,
  store: { organizationId: string; storeId: string },
  role: "owner" | "staff",
) {
  return {
    stores: [{ id: store.storeId }],
    organizations: [{ id: store.organizationId }],
    profiles: [{ id: userId }],
    memberships: [{ user_id: userId, store_id: store.storeId, role }],
    hours: [0, 1, 2, 3, 4, 5, 6].map((weekday) => ({
      store_id: store.storeId,
      weekday,
    })),
  };
}

describe("each person sees only their own store", () => {
  test("Maya sees Northside and nothing of Lakeshore", async () => {
    expect(await everythingSeenBy(maya)).toEqual(
      onlyOwnStore(maya, northside, "owner"),
    );
  });

  test("Noor sees Lakeshore and nothing of Northside", async () => {
    expect(await everythingSeenBy(noor)).toEqual(
      onlyOwnStore(noor, lakeshore, "owner"),
    );
  });

  test("Theo sees Lakeshore, and not Noor's profile or membership", async () => {
    expect(await everythingSeenBy(theo)).toEqual(
      onlyOwnStore(theo, lakeshore, "staff"),
    );
  });

  test("Noor cannot read Northside's rows even when asking for them by id", async () => {
    const { db } = noor;
    const { organizationId, storeId } = northside;
    const sunday = await hoursRow(maya, storeId, 0);
    const answers = await Promise.all([
      db.from("stores").select().eq("id", storeId),
      db.from("organizations").select().eq("id", organizationId),
      db.from("store_hours").select().eq("store_id", storeId),
      db.from("store_hours").select().eq("id", sunday.id),
      db.from("memberships").select().eq("store_id", storeId),
      db.from("memberships").select().eq("user_id", maya.userId),
      db.from("profiles").select().eq("id", maya.userId),
    ]);
    for (const { data, error } of answers) {
      expect(error).toBeNull();
      expect(data).toEqual([]);
    }
  });
});

describe("opening hours", () => {
  test("Maya can change her own store's hours, and updated_at moves", async () => {
    const before = await hoursRow(maya, northside.storeId, 0);
    const setClosingTime = (closes_at: string | null) =>
      maya.db
        .from("store_hours")
        .update({ closes_at })
        .eq("id", before.id)
        .select();
    try {
      const { data, error } = await setClosingTime("17:30:00");
      expect(error).toBeNull();
      expect(data).toHaveLength(1);

      const after = await hoursRow(maya, northside.storeId, 0);
      expect(after.closes_at).toBe("17:30:00");
      expect(Date.parse(after.updated_at)).toBeGreaterThan(
        Date.parse(before.updated_at),
      );
    } finally {
      await setClosingTime(before.closes_at);
    }
    const restored = await hoursRow(maya, northside.storeId, 0);
    expect(restored).toEqual({ ...before, updated_at: restored.updated_at });
  });

  test("Noor cannot update Northside's hours", async () => {
    const before = await hoursSeenBy(maya, northside.storeId);
    const { data, error } = await noor.db
      .from("store_hours")
      .update({ closes_at: "23:00:00" })
      .eq("store_id", northside.storeId)
      .select();
    expect(error).toBeNull();
    expect(data).toEqual([]);
    expect(await hoursSeenBy(maya, northside.storeId)).toEqual(before);
  });

  test("Noor cannot delete Northside's hours", async () => {
    const before = await hoursSeenBy(maya, northside.storeId);
    const { data, error } = await noor.db
      .from("store_hours")
      .delete()
      .eq("store_id", northside.storeId)
      .select();
    expect(error).toBeNull();
    expect(data).toEqual([]);
    expect(await hoursSeenBy(maya, northside.storeId)).toEqual(before);
  });

  test("Noor cannot add hours to Northside, or move her own hours there", async () => {
    const before = await hoursSeenBy(maya, northside.storeId);
    // Every weekday already has a row, so if the access rule ever let these
    // through, they would stop on "duplicate" instead and add nothing.
    const added = await noor.db.from("store_hours").insert({
      store_id: northside.storeId,
      weekday: 0,
      opens_at: "09:00:00",
      closes_at: "10:00:00",
    });
    expect(added.error?.code).toBe(NOT_ALLOWED);

    const herSunday = await hoursRow(noor, lakeshore.storeId, 0);
    const moved = await noor.db
      .from("store_hours")
      .update({ store_id: northside.storeId })
      .eq("id", herSunday.id);
    expect(moved.error?.code).toBe(NOT_ALLOWED);

    expect(await hoursSeenBy(maya, northside.storeId)).toEqual(before);
    expect(await hoursRow(noor, lakeshore.storeId, 0)).toEqual(herSunday);
  });

  test("Theo (staff) can read his store's hours but not add, change or delete them", async () => {
    const { storeId } = lakeshore;
    const before = await hoursSeenBy(noor, storeId);
    expect(before).toHaveLength(7);
    expect(await hoursSeenBy(theo, storeId)).toEqual(before);

    const added = await theo.db.from("store_hours").insert({
      store_id: storeId,
      weekday: 0,
      opens_at: "09:00:00",
      closes_at: "10:00:00",
    });
    expect(added.error?.code).toBe(NOT_ALLOWED);

    const changed = await theo.db
      .from("store_hours")
      .update({ closes_at: "23:00:00" })
      .eq("store_id", storeId)
      .select();
    expect(changed.error).toBeNull();
    expect(changed.data).toEqual([]);

    const deleted = await theo.db
      .from("store_hours")
      .delete()
      .eq("store_id", storeId)
      .select();
    expect(deleted.error).toBeNull();
    expect(deleted.data).toEqual([]);

    expect(await hoursSeenBy(noor, storeId)).toEqual(before);
  });
});

describe("nobody can change who belongs where", () => {
  test("Noor cannot add herself to Northside as an owner", async () => {
    const { error } = await noor.db.from("memberships").insert({
      user_id: noor.userId,
      store_id: northside.storeId,
      role: "owner",
    });
    expect(error?.code).toBe(NOT_ALLOWED);
    expect(await everythingSeenBy(noor)).toEqual(
      onlyOwnStore(noor, lakeshore, "owner"),
    );
  });

  test("Theo cannot make himself an owner of Lakeshore", async () => {
    const { error } = await theo.db
      .from("memberships")
      .update({ role: "owner" })
      .eq("user_id", theo.userId);
    expect(error?.code).toBe(NOT_ALLOWED);
    expect(await everythingSeenBy(theo)).toEqual(
      onlyOwnStore(theo, lakeshore, "staff"),
    );
  });

  test("Noor cannot update Northside's store or organization", async () => {
    const store = await noor.db
      .from("stores")
      .update({ name: "Taken over" })
      .eq("id", northside.storeId);
    expect(store.error?.code).toBe(NOT_ALLOWED);
    const organization = await noor.db
      .from("organizations")
      .update({ name: "Taken over" })
      .eq("id", northside.organizationId);
    expect(organization.error?.code).toBe(NOT_ALLOWED);

    const seenByMaya = await maya.db
      .from("stores")
      .select("name, organizations(name)")
      .single();
    expect(seenByMaya.data).toEqual({
      name: northside.name,
      organizations: { name: northside.name },
    });
  });

  // Even the owner cannot, and even on her own rows. These tables are changed
  // only by the seed for now.
  test("Maya cannot add, change or delete stores, organizations, profiles or memberships", async () => {
    const { db, userId } = maya;
    const { storeId, organizationId } = northside;
    const attempts = {
      "add store": db.from("stores").insert({
        organization_id: organizationId,
        name: "Second store",
        label: "Store 2",
        timezone: "America/New_York",
        labor_target_pct: 14,
        gross_margin_target_pct: 48,
        transactions_per_staff_hour: 4,
      }),
      "change store": db
        .from("stores")
        .update({ is_demo: false })
        .eq("id", storeId),
      "delete store": db.from("stores").delete().eq("id", storeId),
      "add organization": db.from("organizations").insert({ name: "New" }),
      "change organization": db
        .from("organizations")
        .update({ name: "New" })
        .eq("id", organizationId),
      "delete organization": db
        .from("organizations")
        .delete()
        .eq("id", organizationId),
      "add profile": db.from("profiles").insert({ id: userId }),
      "change profile": db
        .from("profiles")
        .update({ full_name: "New" })
        .eq("id", userId),
      "delete profile": db.from("profiles").delete().eq("id", userId),
      "delete membership": db
        .from("memberships")
        .delete()
        .eq("user_id", userId),
    };
    for (const [name, attempt] of Object.entries(attempts)) {
      const { error } = await attempt;
      expect(error?.code, name).toBe(NOT_ALLOWED);
    }
    expect(await everythingSeenBy(maya)).toEqual(
      onlyOwnStore(maya, northside, "owner"),
    );
  });
});

describe("the access helpers", () => {
  test("is_store_member is true only for a person's own store", async () => {
    const isMember = async ({ db }: Person, target_store: string) =>
      (await db.rpc("is_store_member", { target_store })).data;

    expect(await isMember(maya, northside.storeId)).toBe(true);
    expect(await isMember(maya, lakeshore.storeId)).toBe(false);
    expect(await isMember(noor, lakeshore.storeId)).toBe(true);
    expect(await isMember(noor, northside.storeId)).toBe(false);
    expect(await isMember(theo, lakeshore.storeId)).toBe(true);
    expect(await isMember(theo, northside.storeId)).toBe(false);
  });

  test("has_store_role is true only for a role the person has in that store", async () => {
    type Role = "owner" | "manager" | "staff";
    const hasRole = async (
      { db }: Person,
      target_store: string,
      allowed_roles: Role[],
    ) => (await db.rpc("has_store_role", { target_store, allowed_roles })).data;
    const anyRole: Role[] = ["owner", "manager", "staff"];

    expect(await hasRole(maya, northside.storeId, ["owner"])).toBe(true);
    expect(await hasRole(maya, northside.storeId, ["manager", "staff"])).toBe(
      false,
    );
    expect(await hasRole(maya, lakeshore.storeId, anyRole)).toBe(false);
    expect(await hasRole(noor, lakeshore.storeId, ["owner"])).toBe(true);
    expect(await hasRole(noor, northside.storeId, anyRole)).toBe(false);
    expect(await hasRole(theo, lakeshore.storeId, ["staff"])).toBe(true);
    expect(await hasRole(theo, lakeshore.storeId, ["owner", "manager"])).toBe(
      false,
    );
    expect(await hasRole(theo, northside.storeId, anyRole)).toBe(false);
  });
});

describe("a visitor who is not signed in", () => {
  test.each([
    "organizations",
    "stores",
    "profiles",
    "memberships",
    "store_hours",
  ] as const)("cannot read %s", async (table) => {
    const { data, error } = await visitor().from(table).select();
    expect(error?.code).toBe(NOT_ALLOWED);
    expect(data).toBeNull();
  });

  test("cannot call the access helpers", async () => {
    const target_store = northside.storeId;
    const member = await visitor().rpc("is_store_member", { target_store });
    expect(member.error?.code).toBe(NOT_ALLOWED);
    expect(member.data).toBeNull();
    const role = await visitor().rpc("has_store_role", {
      target_store,
      allowed_roles: ["owner"],
    });
    expect(role.error?.code).toBe(NOT_ALLOWED);
    expect(role.data).toBeNull();
  });
});
