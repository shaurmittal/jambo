type Answer = { data?: unknown; error?: { code: string; message: string } };

/**
 * A stand-in for Supabase. Each request is a chain of calls, and it answers
 * with the next of `answers`. An error is thrown when the chain asked for that
 * with `throwOnError`. `calls` holds what was asked.
 */
export function fakeSupabase(...answers: Answer[]) {
  const calls: { method: string; args: unknown[] }[] = [];
  let throwsErrors = false;
  const chain: object = new Proxy(
    {},
    {
      get: (_, method: string) => {
        if (method === "then") {
          const answer = { data: null, error: null, ...answers.shift() };
          const isThrown = throwsErrors && answer.error !== null;
          throwsErrors = false;
          return (
            done: (value: unknown) => void,
            fail: (error: unknown) => void,
          ) => (isThrown ? fail(answer.error) : done(answer));
        }
        return (...args: unknown[]) => {
          calls.push({ method, args });
          if (method === "throwOnError") throwsErrors = true;
          return chain;
        };
      },
    },
  );
  const written = (method: string) =>
    calls.find((call) => call.method === method)?.args[0];
  return { client: chain, calls, written };
}
