/**
 * The questions Jambo can answer. Each has the wording of its button, other
 * ways people ask it, and which days it can speak about.
 *
 * To add one: add it here, write its answer in `answers/`, and read its rows in
 * `src/features/ask/answer-question.ts`. TypeScript names what is missing.
 */
import type { TimeWord } from "./words.ts";

export const questionIds = [
  "sales",
  "margin",
  "profit",
  "best_styles",
  "worst_styles",
  "cash",
  "style_stock",
  "stock_total",
  "sizes_out",
  "slow_stock",
  "sizes_asked",
  "missed_demand",
  "what_to_order",
  "on_the_way",
  "suppliers",
  "best_supplier",
  "staffing",
  "on_now",
] as const;
export type QuestionId = (typeof questionIds)[number];

/** Where a style's name goes in a wording. */
export const STYLE = "{style}";

export type Question = {
  /** On the button. Pressing it asks exactly this. */
  ask: string;
  /** Other wordings. Word order does not matter, and neither do small words. */
  examples: string[];
  /** A question about any other time is not this one. */
  times: TimeWord[];
  /** Whether it is about one style. "may": both with and without. */
  style: "needs" | "may" | "no";
};

export const questions: Record<QuestionId, Question> = {
  sales: {
    ask: "How did yesterday's sales compare with a week before?",
    examples: [
      "compare yesterday's sales to last tuesday",
      "how much did we sell yesterday",
      "how much money did we make in sales",
      "sales",
      "how was business yesterday",
      "what was the revenue this month",
      "how was yesterday",
      "how did this week go",
      "why are sales down",
    ],
    times: ["yesterday", "today", "week", "month", "weekday"],
    style: "no",
  },
  margin: {
    ask: "Is my gross margin on target?",
    examples: [
      "why is the gross margin below target",
      "break down why gross margin was below 48%",
      "margin",
      "is my margin under target",
      "what is my gross margin",
      "why is my margin so low",
      "what is pulling the margin down",
      "why is my margin not on target",
    ],
    times: ["yesterday", "today", "week", "month"],
    style: "no",
  },
  profit: {
    ask: "How much profit did I make in the last 30 days?",
    examples: [
      "profit",
      "am I making money",
      "am I losing money or making a profit",
      "what is left after costs",
      "what are my costs",
      "how much did I spend on costs",
      "how much did I spend",
      "profit and loss",
      "net profit",
    ],
    times: ["month", "today"],
    style: "no",
  },
  best_styles: {
    ask: "Which styles make the most money?",
    examples: [
      "best sellers",
      "what is my best selling style",
      "top styles",
      "what are my top sellers",
      "which styles made the most profit",
      "what sells best",
      "what is selling",
    ],
    times: ["month", "today"],
    style: "no",
  },
  worst_styles: {
    ask: "Which styles make the least money?",
    examples: [
      "worst sellers",
      "what sells the worst",
      "worst styles",
      "which styles made the least profit",
    ],
    times: ["month", "today"],
    style: "no",
  },
  cash: {
    ask: "How much cash is left after the next bills?",
    examples: [
      "cash",
      "how much money do I have",
      "what bills are due",
      "which bills are not paid",
      "how much rent is due",
      "which bills do I have to pay next",
      "how much do I owe",
      "can I pay my bills",
      "when is the rent due",
      "cash after bills",
      "when is payroll",
      "what bills are coming up",
      "will I run out of cash",
      "will I run out of money",
    ],
    times: ["today", "week", "month", "next_week", "next_month"],
    style: "no",
  },
  style_stock: {
    ask: `How many ${STYLE} do I have?`,
    examples: [
      STYLE,
      `check stock levels for ${STYLE}`,
      `is ${STYLE} in stock`,
      `which sizes of ${STYLE} do I have`,
      `which sizes of ${STYLE} are out of stock`,
      `is ${STYLE} sold out`,
      `how is ${STYLE} selling`,
      `is ${STYLE} on order`,
      `when does ${STYLE} arrive`,
      `is ${STYLE} late`,
      `is ${STYLE} slow`,
      `what does ${STYLE} cost`,
      `price of ${STYLE}`,
      `margin on ${STYLE}`,
    ],
    times: ["today", "month", "week", "next_week"],
    style: "needs",
  },
  stock_total: {
    ask: "How much stock do I have?",
    examples: [
      "stock",
      "how many pairs are in stock",
      "how many pairs do I have",
      "what is my inventory worth",
      "how much money is tied up in stock",
      "how much does my stock cost",
    ],
    times: ["today"],
    style: "no",
  },
  sizes_out: {
    ask: "Which sizes are out?",
    examples: [
      "what sizes are out of stock",
      "what is out of stock",
      "which styles are sold out",
      "broken size runs",
      "what are we out of",
      "which sizes are missing",
    ],
    times: ["today"],
    style: "no",
  },
  slow_stock: {
    ask: "What isn't selling, and how much money is in it?",
    examples: [
      "slow stock",
      "slow",
      "how much money is in slow stock",
      "which styles are not selling",
      "what is not selling",
      "what is stuck on the shelf",
      "deadstock",
    ],
    times: ["today"],
    style: "no",
  },
  sizes_asked: {
    ask: `Which sizes of ${STYLE} do people ask for?`,
    examples: [
      `which sizes of ${STYLE} are requested`,
      `did anyone ask for ${STYLE}`,
      `how many requests for ${STYLE}`,
      `how many ${STYLE} sales did I miss`,
      "which sizes do customers ask for most",
      "most wanted sizes",
    ],
    times: ["week", "month"],
    style: "may",
  },
  missed_demand: {
    ask: "What did I miss this week?",
    examples: [
      "missed demand",
      "missed sales this week",
      "how many sales did we lose",
      "what did customers ask for that we did not have",
      "how many people left without buying",
      "what are people asking for",
      "how many requests were there",
    ],
    times: ["week", "month"],
    style: "no",
  },
  what_to_order: {
    ask: "What should I order?",
    examples: [
      "which sizes should I order",
      "which sizes should I order more of for back-to-school",
      "what should I reorder",
      "what should I stock for spring",
      "how many should I buy",
      `should I order more ${STYLE}`,
    ],
    times: ["today", "week", "month", "next_week", "next_month", "season"],
    style: "may",
  },
  on_the_way: {
    ask: "What is on its way, and what is late?",
    examples: [
      "which orders are late",
      "which deliveries are late",
      "late",
      "is anything late",
      "what is arriving this week",
      "when do my orders arrive",
      "open orders",
      "what is on order",
      "where is my order",
      "order status",
      "which orders have not arrived",
      "next delivery",
    ],
    times: ["today", "tomorrow", "week", "month", "next_week", "next_month"],
    style: "no",
  },
  suppliers: {
    ask: "Which supplier is least reliable?",
    examples: [
      "supplier",
      "which supplier is the worst",
      "which vendor is always late",
      "how reliable are my suppliers",
      "which supplier is unreliable",
      "is it reliable",
      "do my suppliers deliver late",
    ],
    times: [],
    style: "no",
  },
  best_supplier: {
    ask: "Which supplier is most reliable?",
    examples: [
      "who is my best supplier",
      "which supplier is the best",
      "which suppliers deliver on time",
    ],
    times: [],
    style: "no",
  },
  staffing: {
    ask: "How is Saturday staffed, and what does it cost?",
    examples: [
      "analyze saturday staffing and labor cost",
      "who is working on saturday",
      "do I have enough staff tomorrow",
      "what is the labor cost on friday",
      "schedule saturday",
      "am I short of staff on saturday",
      "saturday",
      "how is saturday staffed",
    ],
    times: ["weekday", "today", "tomorrow"],
    style: "no",
  },
  on_now: {
    ask: "Who is on the floor now?",
    examples: [
      "who is working now",
      "who is on shift right now",
      "who is on",
      "who is in the store",
      "who is here today",
    ],
    times: ["today"],
    style: "no",
  },
};
