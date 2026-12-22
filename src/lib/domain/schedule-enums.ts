import { z } from "zod";

/**
 * The fixed lists the schedule tables use. The database has the same lists as
 * Postgres enums, and schedule-enums.test.ts fails if the two differ.
 */

/** Has the team seen this shift yet? (`shift_status`) */
export const shiftStatuses = ["draft", "published"] as const;
export const shiftStatusSchema = z.enum(shiftStatuses);
export type ShiftStatus = z.infer<typeof shiftStatusSchema>;

/** Typed in, suggested by Jambo, or copied from another week. (`shift_source`) */
export const shiftSources = ["manual", "jambo", "copied"] as const;
export const shiftSourceSchema = z.enum(shiftSources);
export type ShiftSource = z.infer<typeof shiftSourceSchema>;

/** Demo data, simple rules, or a trained model. (`forecast_source`) */
export const forecastSources = ["seed", "rules", "model"] as const;
export const forecastSourceSchema = z.enum(forecastSources);
export type ForecastSource = z.infer<typeof forecastSourceSchema>;

/** A person's color on the schedule, as a design token name. (`employee_color`) */
export const employeeColors = ["brand", "mustard", "lilac", "success"] as const;
export const employeeColorSchema = z.enum(employeeColors);
export type EmployeeColor = z.infer<typeof employeeColorSchema>;
