import "server-only";
import type { CurrentStore, Viewer } from "@/lib/auth/current-store";
import type { TeamMember } from "@/lib/domain/schedule-types";
import type { ShiftCheckRows } from "@/lib/domain/shift-edit";
import { addDays } from "@/lib/time/calendar-day";
import { dayBounds } from "@/lib/time/zoned";
import { mapCheckRows } from "../map-rows";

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
): Promise<ShiftCheckRows & { employees: TeamMember[] }> {
  const hoursQuery = supabase
    .from("store_hours")
    .select("weekday, opens_at, closes_at, is_closed")
    .eq("store_id", store.id)
    .throwOnError();

  if (employeeId === null) {
    const storeHours = (await hoursQuery).data;
    const nobody = { employees: [], shifts: [], availability: [], timeOff: [] };
    return { settings: store, ...mapCheckRows({ storeHours, ...nobody }) };
  }

  // The same extra day on each side as the page, so a short rest across the
  // week's edge is noticed.
  const dayBefore = addDays(weekStart, -1);
  const dayAfter = addDays(weekStart, 7);
  const [storeHours, employees, shifts, availability, timeOff] =
    await Promise.all([
      hoursQuery,
      supabase
        .from("employees")
        .select("id, full_name, role_title, max_weekly_hours, color, is_active")
        .eq("store_id", store.id)
        .eq("id", employeeId)
        .throwOnError(),
      supabase
        .from("shifts")
        .select(
          "id, employee_id, starts_at, ends_at, break_minutes, note, status, source, published_at",
        )
        .eq("store_id", store.id)
        .eq("employee_id", employeeId)
        .gte(
          "starts_at",
          dayBounds(dayBefore, store.timeZone).start.toISOString(),
        )
        .lt("starts_at", dayBounds(dayAfter, store.timeZone).end.toISOString())
        .throwOnError(),
      supabase
        .from("employee_availability")
        .select("employee_id, weekday, available_from, available_to")
        .eq("store_id", store.id)
        .eq("employee_id", employeeId)
        .throwOnError(),
      supabase
        .from("time_off")
        .select("employee_id, starts_on, ends_on")
        .eq("store_id", store.id)
        .eq("employee_id", employeeId)
        .lte("starts_on", dayAfter)
        .gte("ends_on", dayBefore)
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
