import type { CommandAbout } from "@/lib/domain/ask/command";
import type { QuestionId } from "@/lib/domain/ask/questions";

type CommandReply = {
  text: string;
  /** The page where it is done, if Jambo has one. */
  link?: { href: string; label: string };
  /** What to ask instead. */
  questions: QuestionId[];
};

/** Jambo answers here and does nothing. This says where it is done. */
export const commandReplies: Record<CommandAbout, CommandReply> = {
  order: {
    text: "Jambo doesn't place, change or cancel orders from here. Suggested reorders wait for you on Purchasing. Any other order you send to the supplier yourself.",
    link: { href: "/purchasing", label: "Open Purchasing" },
    questions: ["what_to_order", "on_the_way"],
  },
  pay: {
    text: "Jambo can't pay anyone. Suppliers lists the bills that are due, and you pay them the way you do now.",
    link: { href: "/suppliers", label: "Open Suppliers" },
    questions: ["cash"],
  },
  schedule: {
    text: "Jambo doesn't change the schedule from here. You do that on the Schedule page.",
    link: { href: "/schedule", label: "Open the schedule" },
    questions: ["staffing", "on_now"],
  },
  price: {
    text: "Jambo doesn't change prices. You do that in your POS. Suggested markdowns wait for you on Today.",
    link: { href: "/today", label: "Open Today" },
    questions: ["slow_stock", "worst_styles"],
  },
  suggestion: {
    text: "You decide on Jambo's suggestions on Today, not here.",
    link: { href: "/today", label: "Open Today" },
    questions: ["what_to_order", "slow_stock"],
  },
  other: {
    text: "Jambo only answers questions here. It doesn't send, change or delete anything.",
    questions: ["sales", "sizes_out", "on_the_way"],
  },
};
