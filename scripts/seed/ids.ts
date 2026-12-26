/** Two small helpers the parts of the demo seed share. */
import { createHash } from "node:crypto";

/** Stops the seed with a readable message when a request failed. */
export function mustWork(error: { message: string } | null, doing: string) {
  if (!error) return;
  throw new Error(`The seed stopped while ${doing}: ${error.message}`);
}

/**
 * An id worked out from what the row is about, so running the seed again gives
 * the same row the same id. Written as a version 8 UUID, the version set aside
 * for ids that people make up their own rule for.
 */
export function idFor(table: string, ...naturalKey: (string | number)[]) {
  const hash = createHash("sha256")
    .update(JSON.stringify([table, ...naturalKey]))
    .digest("hex");
  // The first digit of the fourth group must be 8, 9, a or b.
  const variant = ((parseInt(hash[16], 16) & 3) | 8).toString(16);
  return [
    hash.slice(0, 8),
    hash.slice(8, 12),
    `8${hash.slice(13, 16)}`,
    `${variant}${hash.slice(17, 20)}`,
    hash.slice(20, 32),
  ].join("-");
}
