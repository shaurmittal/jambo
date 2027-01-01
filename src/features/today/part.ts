import { unstable_rethrow } from "next/navigation";

/** One part of the page: what was read, or that it could not be. */
export type Part<Data> = { ok: true; data: Data } | { ok: false };

/**
 * Reads one part of the page. When that goes wrong, the part says so and the
 * rest of the page is still there: a broken chart must not hide a decision.
 */
export async function part<Data>(read: Promise<Data>): Promise<Part<Data>> {
  try {
    return { ok: true, data: await read };
  } catch (error) {
    // Next.js uses errors of its own, for example to send somebody to sign in.
    unstable_rethrow(error);
    console.error(error);
    return { ok: false };
  }
}
