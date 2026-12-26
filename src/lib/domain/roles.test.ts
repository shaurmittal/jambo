import { expect, test } from "vitest";
import { canManageSchedule, storeRoles } from "@/lib/domain/roles";
import { Constants } from "@/lib/supabase/database.types";

test("the role list matches the store_role enum in the database", () => {
  expect(storeRoles).toEqual(Constants.public.Enums.store_role);
});

test("owners and managers may change the schedule, staff may not", () => {
  expect(canManageSchedule("owner")).toBe(true);
  expect(canManageSchedule("manager")).toBe(true);
  expect(canManageSchedule("staff")).toBe(false);
});

test("every role has an answer", () => {
  // A role added later must be decided on purpose, not fall through.
  expect(storeRoles.filter(canManageSchedule)).toEqual(["owner", "manager"]);
});
