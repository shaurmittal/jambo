import { expect, test } from "vitest";
import { storeRoles } from "@/lib/domain/roles";
import { Constants } from "@/lib/supabase/database.types";

test("the role list matches the store_role enum in the database", () => {
  expect(storeRoles).toEqual(Constants.public.Enums.store_role);
});
