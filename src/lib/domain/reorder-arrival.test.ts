import { expect, test } from "vitest";
import { arrivalIfApproved } from "./reorder-arrival";

// Made on Jan 1 with a delivery two weeks later.
const saved = { arrivesOn: "2027-01-15", madeOn: "2027-01-01" };

test.each([
  ["the day it was made", "2027-01-01", "2027-01-15"],
  ["a week later", "2027-01-08", "2027-01-22"],
  ["when the saved date is long past", "2027-02-20", "2027-03-06"],
  // Two weeks are two weeks, also when one of their days has 23 hours.
  ["over the change to summer time", "2027-03-10", "2027-03-24"],
])("%s", (_, today, expected) => {
  expect(arrivalIfApproved(saved, today)).toBe(expected);
});

test("never sooner than Jambo first said", () => {
  expect(arrivalIfApproved(saved, "2026-12-31")).toBe("2027-01-15");
});
