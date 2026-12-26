"use server";

import { availabilityRows } from "@/lib/domain/availability-form";
import { todayInTimeZone } from "@/lib/time/calendar-day";
import {
  addTimeOffSchema,
  removeTimeOffSchema,
  saveEmployeeSchema,
  setEmployeeActiveSchema,
  type AddTimeOffInput,
  type RemoveTimeOffInput,
  type SaveEmployeeInput,
  type SetEmployeeActiveInput,
  type TeamActionResult,
} from "../team-schema";
import { asScheduler, refuse } from "./as-scheduler";

/** `save_employee` raises this when the person is not there to be changed. */
const NOT_ALLOWED = "42501";
/** Postgres's code for a link to a row that does not exist in this store. */
const FOREIGN_KEY_VIOLATION = "23503";
/** Postgres's code for "this id is taken". */
const UNIQUE_VIOLATION = "23505";

const NOT_ON_TEAM = refuse("That person isn't on your team.");

/**
 * Adds a person, or changes one, with their pay and availability. The database
 * function does all of it or nothing.
 */
export async function saveEmployee(
  input: SaveEmployeeInput,
): Promise<TeamActionResult> {
  return asScheduler(
    "the team",
    saveEmployeeSchema,
    input,
    async ({ supabase, store }, { employeeId, ...person }) => {
      const { data, error } = await supabase.rpc("save_employee", {
        target_store: store.id,
        new_full_name: person.fullName,
        new_role_title: person.roleTitle,
        new_max_weekly_hours: person.maxWeeklyHours,
        new_color: person.color,
        new_hourly_rate_cents: person.hourlyRate,
        new_availability: availabilityRows(person.availability),
        // Leaving the person out is what adds a new one.
        ...(employeeId === null ? {} : { target_employee: employeeId }),
      });
      if (error?.code === NOT_ALLOWED) return NOT_ON_TEAM;
      if (error) throw error;
      return { ok: true, id: data };
    },
  );
}

/** Switches a person off or on again. People are never deleted. */
export async function setEmployeeActive(
  input: SetEmployeeActiveInput,
): Promise<TeamActionResult> {
  return asScheduler(
    "the team",
    setEmployeeActiveSchema,
    input,
    async ({ supabase, store }, { employeeId, isActive }) => {
      const { data } = await supabase
        .from("employees")
        .update({ is_active: isActive })
        .eq("id", employeeId)
        .eq("store_id", store.id)
        .select("id")
        .throwOnError();
      return data.length === 0 ? NOT_ON_TEAM : { ok: true, id: employeeId };
    },
  );
}

/** Adds days off. The browser chooses the id (see `team-schema.ts`). */
export async function addTimeOff(
  input: AddTimeOffInput,
): Promise<TeamActionResult> {
  return asScheduler(
    "the team",
    ({ timeZone }) => addTimeOffSchema(todayInTimeZone(timeZone)),
    input,
    async ({ supabase, store }, { timeOffId, employeeId, ...days }) => {
      const { error } = await supabase.from("time_off").insert({
        id: timeOffId,
        store_id: store.id,
        employee_id: employeeId,
        starts_on: days.startsOn,
        ends_on: days.endsOn,
        reason: days.reason || null,
      });
      if (error?.code === FOREIGN_KEY_VIOLATION) return NOT_ON_TEAM;
      // Saved before, but the answer got lost and somebody pressed Add again.
      if (error?.code === UNIQUE_VIOLATION) {
        return refuse("These days off are already saved. Look in the list.");
      }
      if (error) throw error;
      return { ok: true, id: timeOffId };
    },
  );
}

/** Takes days off away again. */
export async function removeTimeOff(
  input: RemoveTimeOffInput,
): Promise<TeamActionResult> {
  return asScheduler(
    "the team",
    removeTimeOffSchema,
    input,
    async ({ supabase, store }, { timeOffId }) => {
      const { data } = await supabase
        .from("time_off")
        .delete()
        .eq("id", timeOffId)
        .eq("store_id", store.id)
        .select("id")
        .throwOnError();
      return data.length === 0
        ? refuse("That time off was already removed.")
        : { ok: true, id: timeOffId };
    },
  );
}
