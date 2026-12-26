import { z } from "zod";

/**
 * What a person can be in a store. The database has the same list as the
 * Postgres enum `store_role`, and roles.test.ts fails if the two differ.
 */
export const storeRoles = ["owner", "manager", "staff"] as const;

export const storeRoleSchema = z.enum(storeRoles);

export type StoreRole = z.infer<typeof storeRoleSchema>;

/**
 * Whether this role may change the schedule and the team, and see pay.
 * Owners and managers may. Staff can only look at the schedule, without pay.
 * The database enforces the same rule with Row Level Security.
 */
export function canManageSchedule(role: StoreRole): boolean {
  return role === "owner" || role === "manager";
}
