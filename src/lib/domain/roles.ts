import { z } from "zod";

/**
 * What a person can be in a store. The database has the same list as the
 * Postgres enum `store_role`, and roles.test.ts fails if the two differ.
 */
export const storeRoles = ["owner", "manager", "staff"] as const;

export const storeRoleSchema = z.enum(storeRoles);

export type StoreRole = z.infer<typeof storeRoleSchema>;
