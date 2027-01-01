/** Small pieces of sentences that several pages put together. */

/** "Monday", "Monday and Friday", "Monday, Tuesday and Friday". */
export function listOf(words: readonly string[]): string {
  if (words.length < 2) return words.join("");
  return `${words.slice(0, -1).join(", ")} and ${words.at(-1)}`;
}
