import { expect, test, vi } from "vitest";
import { everyRow } from "./every-row";

const table = (length: number) => {
  const rows = Array.from({ length }, (_, index) => index);
  return vi.fn(async (from: number, to: number) => ({
    data: rows.slice(from, to + 1),
  }));
};

test.each([
  [0, 1],
  [999, 1],
  [1000, 2],
  [2500, 3],
])("%d rows take %d answers, and all of them come", async (length, asks) => {
  const read = table(length);
  const rows = await everyRow(read);
  expect(rows).toHaveLength(length);
  expect(new Set(rows).size).toBe(length);
  expect(read).toHaveBeenCalledTimes(asks);
});
