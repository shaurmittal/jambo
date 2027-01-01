/**
 * Northside's orders with its suppliers, and what its customers asked for and
 * could not get, written by hand. What each entry means is in catalog-plan.ts.
 */
import type { OrderPlan, WantedPlan } from "./catalog-plan.ts";

const HEARTLAND = "Heartland Footwear Supply";

/** Oldest first, because the order numbers count up. */
export const northsideOrders: OrderPlan[] = [
  // Four days late.
  {
    supplier: "Birkenstock",
    status: "received",
    orderedDaysAgo: 75,
    expectedInDays: -54,
    receivedDaysAgo: 50,
    lines: [
      { style: "Birkenstock Boston", units: 72 },
      { style: "Birkenstock Arizona", units: 12 },
    ],
  },
  // A day early.
  {
    supplier: "Deckers",
    status: "received",
    orderedDaysAgo: 66,
    expectedInDays: -56,
    receivedDaysAgo: 57,
    lines: [
      { style: "UGG Classic Short", units: 60 },
      { style: "Hoka Bondi 9", units: 60 },
      { style: "UGG Neumel", units: 40 },
    ],
  },
  // On the day.
  {
    supplier: "New Balance",
    status: "received",
    orderedDaysAgo: 62,
    expectedInDays: -50,
    receivedDaysAgo: 50,
    lines: [
      { style: "New Balance 574", units: 72 },
      { style: "New Balance 1080", units: 40 },
      { style: "New Balance 990v6", units: 30 },
    ],
  },
  // On the day. Its bill, due 45 days later, is the drop on day 3 of the cash
  // outlook: 30 x $90 + 16 x $42 = $3,372.
  {
    supplier: "Nike",
    status: "received",
    orderedDaysAgo: 56,
    expectedInDays: -42,
    receivedDaysAgo: 42,
    lines: [
      {
        style: "Nike Air Max 90",
        units: {
          "7": 1,
          "8": 2,
          "8.5": 4,
          "9": 7,
          "9.5": 7,
          "10": 4,
          "10.5": 1,
          "11": 3,
          "12": 1,
        },
      },
      { style: "Nike Court Vision Low", units: 16 },
    ],
  },
  // On the day.
  {
    supplier: HEARTLAND,
    status: "received",
    orderedDaysAgo: 40,
    expectedInDays: -32,
    receivedDaysAgo: 32,
    lines: [
      { style: "Chelsea Boots", units: 48 },
      { style: "Kids' Snow Boots", units: 60 },
      { style: "Crew Socks, 3 pairs", units: 240 },
      { style: "Waterproof Spray", units: 120 },
    ],
  },
  // Two days late.
  {
    supplier: "Nike",
    status: "received",
    orderedDaysAgo: 32,
    expectedInDays: -18,
    receivedDaysAgo: 16,
    lines: [
      { style: "Nike Air Force 1", units: 110 },
      { style: "Nike Pegasus 41", units: 70 },
    ],
  },
  // The spring stock that needs the shelf ("Coming up" on Today: 5 weeks).
  {
    supplier: "Birkenstock",
    status: "sent",
    orderedDaysAgo: 20,
    expectedInDays: 35,
    receivedDaysAgo: null,
    lines: [
      { style: "Birkenstock Arizona", units: 72 },
      { style: "Birkenstock Boston", units: 48 },
    ],
  },
  // The one late order: promised 8 days ago and not here.
  {
    supplier: "Brooks",
    status: "sent",
    orderedDaysAgo: 15,
    expectedInDays: -8,
    receivedDaysAgo: null,
    lines: [
      { style: "Brooks Ghost 16", units: 48 },
      { style: "Brooks Adrenaline GTS", units: 24 },
    ],
  },
  // On the day.
  {
    supplier: "Adidas",
    status: "received",
    orderedDaysAgo: 12,
    expectedInDays: -2,
    receivedDaysAgo: 2,
    lines: [
      { style: "Adidas Samba OG", units: 96 },
      { style: "Adidas Ultraboost 5", units: 18 },
    ],
  },
  // The one part received order. The rest is expected in 2 days.
  {
    supplier: "New Balance",
    status: "part_received",
    orderedDaysAgo: 10,
    expectedInDays: 2,
    receivedDaysAgo: null,
    lines: [
      { style: "New Balance 9060", units: 36 },
      { style: "New Balance 574", units: 48, arrived: false },
    ],
  },
  // What Diego received today, as Today's activity says.
  {
    supplier: "Deckers",
    status: "received",
    orderedDaysAgo: 10,
    expectedInDays: 0,
    receivedDaysAgo: 0,
    lines: [
      {
        style: "Hoka Clifton 9",
        units: { "8.5": 2, "9": 3, "9.5": 3, "10": 2, "10.5": 2 },
      },
    ],
  },
];

/**
 * Everything except the Air Max 90, whose requests are fixed. A style in the
 * catalogue is asked for only while the size was out: until its order came in,
 * or until now.
 */
export const northsideWanted: WantedPlan[] = [
  // Out now.
  {
    style: "Brooks Ghost 16",
    like: "running",
    sizes: ["9", "9.5", "10"],
    from: 16,
    to: 1,
    weight: 4,
  },
  {
    style: "New Balance 574",
    like: "sneakers",
    sizes: ["8.5", "9", "9.5"],
    from: 13,
    to: 1,
    weight: 3,
  },
  {
    style: "Adidas Gazelle",
    like: "sneakers",
    sizes: ["9.5", "10"],
    from: 11,
    to: 1,
    weight: 1,
  },
  {
    style: "Nike Air Force 1",
    like: "sneakers",
    sizes: ["13"],
    from: 24,
    to: 1,
    weight: 1,
  },
  {
    style: "New Balance 990v6",
    like: "sneakers",
    sizes: ["13"],
    from: 30,
    to: 1,
    weight: 1,
  },
  {
    style: "Hoka Bondi 9",
    like: "running",
    sizes: ["7"],
    from: 30,
    to: 1,
    weight: 1,
  },
  {
    style: "Adidas Ultraboost 5",
    like: "running",
    sizes: ["7"],
    from: 30,
    to: 1,
    weight: 1,
  },
  {
    style: "Waterproof Hikers",
    like: "boots",
    sizes: ["7"],
    from: 30,
    to: 1,
    weight: 1,
  },
  // Were out, and have come in since.
  {
    style: "Hoka Clifton 9",
    like: "running",
    sizes: ["8.5", "9", "9.5", "10", "10.5"],
    from: 20,
    to: 1,
    weight: 2,
  },
  {
    style: "Adidas Samba OG",
    like: "sneakers",
    sizes: ["9", "10", "10.5"],
    from: 17,
    to: 3,
    weight: 7,
  },
  {
    style: "Nike Air Force 1",
    like: "sneakers",
    sizes: ["9", "10", "11"],
    from: 30,
    to: 17,
    weight: 3,
  },
  {
    style: "Nike Pegasus 41",
    like: "running",
    sizes: ["8.5", "9.5", "10"],
    from: 30,
    to: 17,
    weight: 3,
  },
  // Not carried by the store.
  {
    style: "On Cloud 6",
    like: "running",
    sizes: ["8", "9", "10"],
    from: 30,
    to: 1,
    weight: 2,
    priceDollars: 150,
  },
  {
    style: "Asics Gel-Kayano 31",
    like: "running",
    sizes: ["9", "10.5"],
    from: 30,
    to: 1,
    weight: 2,
    priceDollars: 165,
  },
  {
    style: "Salomon XT-6",
    like: "running",
    sizes: ["9", "10"],
    from: 30,
    to: 1,
    weight: 1,
    priceDollars: 200,
  },
  {
    style: "Dr. Martens 1460",
    like: "boots",
    sizes: ["8", "9"],
    from: 30,
    to: 1,
    weight: 1,
    priceDollars: 170,
  },
  {
    style: "Converse Chuck 70",
    like: "sneakers",
    sizes: ["8.5", "9"],
    from: 30,
    to: 1,
    weight: 2,
    priceDollars: 100,
  },
  {
    style: "Merrell Moab 3",
    like: "boots",
    sizes: ["9.5", "11"],
    from: 30,
    to: 1,
    weight: 1,
    priceDollars: 120,
  },
];
