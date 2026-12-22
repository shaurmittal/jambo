/**
 * The one or two letters in a person's avatar circle: the first letter of
 * their first and last names. For someone without a name, pass their email
 * address, which gives its first letter.
 */
export function initials(name: string): string {
  const words = name.split(/\s+/).filter(Boolean);
  const first = words[0];
  if (!first) return "?";

  const last = words.length > 1 ? words[words.length - 1] : "";
  return (firstLetter(first) + firstLetter(last)).toUpperCase();
}

/** Spreading keeps a letter whole where `word[0]` could cut it in half. */
function firstLetter(word: string): string {
  return [...word][0] ?? "";
}
