import "server-only";
import type { CurrentStore, Viewer } from "@/lib/auth/current-store";
import type { TeamMember } from "@/lib/domain/schedule-types";
import type { ShiftCheckRows } from "@/lib/domain/shift-edit";
import { addDays } from "@/lib/time/calendar-day";
import { dayBounds } from "@/lib/time/zoned";
import { mapCheckRows } from "../map-rows";

type CheckRows = ShiftCheckRows & { employees: readonly TeamMember[] };

/**
 * What the checks need for one person's shift in one week, read as the person
 * who is signed in. Without a person (an open shift) only the store's opening
 * hours matter.
 *
 * A person from another store is simply not found, and `employees` is empty.
 */
export async function loadCheckRows(
  supabase: Viewer["supabase"],
  store: CurrentStore,
  employeeId: string | null,
  weekStart: string,
): Promise<CheckRows> {
  if (employeeId === null) {
    const { data: storeHours } = await readStoreHours(supabase, store);
    const nobody = { employees: [], shifts: [], availability: [], timeOff: [] };
    return { settings: store, ...mapCheckRows({ storeHours, ...nobody }) };
  }
  // The same extra day on each side as the page, so a short rest across the
  // week's edge is noticed.
  return readRows(
    supabase,
    store,
    { firstDay: addDays(weekStart, -1), lastDay: addDays(weekStart, 7) },
    employeeId,
  );
}

/**
 * The same for everybody at once: all the shifts that start from `firstDay` to
 * `lastDay`, both included. `employees` holds people who have left too, because
 * their old shifts are still there.
 */
export async function loadTeamCheckRows(
  supabase: Viewer["supabase"],
  store: CurrentStore,
  firstDay: string,
  lastDay: string,
): Promise<CheckRows> {
  return readRows(supabase, store, { firstDay, lastDay });
}

function readStoreHours(supabase: Viewer["supabase"], store: CurrentStore) {
  return supabase
    .from("store_hours")
    .select("weekday, opens_at, closes_at, is_closed")
    .eq("store_id", store.id)
    .throwOnError();
}

/**
 * Supabase returns at most 1000 rows for one request and does not say when it
 * leaves some out. Two weeks of a team of 30 are about 400 shifts.
 */
async function readRows(
  supabase: Viewer["supabase"],
  store: CurrentStore,
  { firstDay, lastDay }: { firstDay: string; lastDay: string },
  employeeId?: string,
): Promise<CheckRows> {
  const inStore = { store_id: store.id };
  const theirs = employeeId ? { ...inStore, employee_id: employeeId } : inStore;

  const [storeHours, employees, shifts, availability, timeOff] =
    await Promise.all([
      readStoreHours(supabase, store),
      supabase
        .from("employees")
        .select("id, full_name, role_title, max_weekly_hours, color, is_active")
        .match(employeeId ? { ...inStore, id: employeeId } : inStore)
        .throwOnError(),
      supabase
        .from("shifts")
        .select(
          "id, employee_id, starts_at, ends_at, break_minutes, note, status, source, published_at",
        )
        .match(theirs)
        .gte(
          "starts_at",
          dayBounds(firstDay, store.timeZone).start.toISOString(),
        )
        .lt("starts_at", dayBounds(lastDay, store.timeZone).end.toISOString())
        .throwOnError(),
      supabase
        .from("employee_availability")
        .select("employee_id, weekday, available_from, available_to")
        .match(theirs)
        .throwOnError(),
      supabase
        .from("time_off")
        .select("employee_id, starts_on, ends_on")
        .match(theirs)
        .lte("starts_on", lastDay)
        .gte("ends_on", firstDay)
        .throwOnError(),
    ]);

  return {
    settings: store,
    ...mapCheckRows({
      storeHours: storeHours.data,
      employees: employees.data,
      shifts: shifts.data,
      availability: availability.data,
      timeOff: timeOff.data,
    }),
  };
}
