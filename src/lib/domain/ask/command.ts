/**
 * Telling an order from a question: "order 10 Samba" is not "how many Samba do
 * I have". Jambo answers here and does nothing, so it has to say so.
 */
import { plain } from "./words.ts";

/** What somebody wants done, to say where that is possible. */
export type CommandAbout =
  "order" | "pay" | "schedule" | "price" | "suggestion" | "other";

const politeStart =
  /^(please|jambo|hey|hi|hello|ok|okay|and|then|just|go ahead and|go and|(can|could|would|will) you|i (want|need) you to|(i|we) (want|need|would like) to|(id|wed) like to|lets|let us|help me)\b[\s,]*/;

/** "Order status" and "change in sales": here the first word is a noun. */
const asNoun =
  /^\w+ (in|on|since|of|from|for|is|are|rates?|status|late|history|lists?|numbers?|totals?|orders?|requests?|costs?|dates?|days?|arriving|coming|confirmations?)\b/;

const DAY =
  "sunday|monday|tuesday|wednesday|thursday|friday|saturday|today|tonight|tomorrow";

const commands: { about: CommandAbout; starts: RegExp }[] = [
  {
    about: "order",
    starts: /^(order|reorder|buy|purchase|restock|cancel|return) \S/,
  },
  { about: "pay", starts: /^pay (?!rates?\b|days?\b)\S/ },
  {
    about: "schedule",
    starts: new RegExp(
      `^schedule (?!(for|on|${DAY}|this|next|last|costs?|hours|gaps?|staff\\w*|coverage)\\b)\\S+ .*\\b(for|on|at|to|from|${DAY})\\b`,
    ),
  },
  { about: "price", starts: /^(mark ?down|discount) \S/ },
  {
    about: "suggestion",
    starts: /^(approve|accept|decline|reject|skip) \S/,
  },
  {
    about: "other",
    starts:
      /^(send|e-?mail|text|call|message|notify|remind|delete|remove|add|create|hire|fire|post|publish|put|move|swap|assign|write|draft|print|export|download|upload|import|log|update|edit|rename|transfer|receive) \S/,
  },
  // These start many questions too, so only with "the" or the like after them.
  {
    about: "other",
    starts:
      /^(set|raise|lower|increase|decrease|reduce|drop|cut|change) (the|my|our|all|an?|it|this|that|prices?)\b/,
  },
];

/** `null` for a question, which is nearly always. */
export function commandIn(text: string): CommandAbout | null {
  let rest = plain(text);
  for (
    let shorter = rest.replace(politeStart, "");
    shorter !== rest;
    shorter = rest.replace(politeStart, "")
  ) {
    rest = shorter;
  }
  // "Can I order 10 Samba", "how do I": the answer is where to do that. But "can
  // I pay my bills" is about the money.
  rest = rest.replace(/^(can (i|we) (?!pay\b)|how (do|can) (i|we) )/, "");
  const found = commands.find(({ starts }) => starts.test(rest));
  if (!found || asNoun.test(rest)) return null;
  if (found.about !== "other") {
    return /^cancel .*\bshifts?\b/.test(rest) ? "schedule" : found.about;
  }
  if (/\b(prices?|sale|discounts?)\b/.test(rest)) return "price";
  return new RegExp(`\\b(shifts?|schedule|${DAY})\\b`).test(rest)
    ? "schedule"
    : "other";
}
