/**
 * What a Server Action answered. A request that got no answer is shown as a
 * "no". It does not claim that nothing was saved: only the answer may have been
 * lost on the way back.
 */
export async function answerOf<Result>(
  send: () => Promise<Result>,
): Promise<Result | { ok: false; error: string }> {
  try {
    return await send();
  } catch {
    return {
      ok: false,
      error:
        "Jambo couldn't be reached. Check your connection, then try again.",
    };
  }
}
