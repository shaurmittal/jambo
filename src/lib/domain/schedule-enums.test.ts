import { expect, test } from "vitest";
import {
  employeeColors,
  forecastSources,
  shiftSources,
  shiftStatuses,
} from "@/lib/domain/schedule-enums";
import { Constants } from "@/lib/supabase/database.types";

const inDatabase = Constants.public.Enums;

test("the shift status list matches the database", () => {
  expect(shiftStatuses).toEqual(inDatabase.shift_status);
});

test("the shift source list matches the database", () => {
  expect(shiftSources).toEqual(inDatabase.shift_source);
});

test("the forecast source list matches the database", () => {
  expect(forecastSources).toEqual(inDatabase.forecast_source);
});

test("the employee color list matches the database", () => {
  expect(employeeColors).toEqual(inDatabase.employee_color);
});
