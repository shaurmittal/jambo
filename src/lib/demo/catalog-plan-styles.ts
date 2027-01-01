/**
 * Northside's styles, written by hand. What each entry means is in
 * catalog-plan.ts. The ones with a comment are the story the pages tell.
 */
import type { StyleCategory } from "../domain/catalog-enums.ts";
import type { SizeRun, StylePlan } from "./catalog-plan.ts";

/** A style that sells every week and has enough on the shelf. */
function steady(
  name: string,
  supplier: string,
  category: StyleCategory,
  [priceDollars, costDollars]: [number, number],
  perWeek: number,
  total: number,
  more: {
    sizes?: SizeRun;
    out?: string[];
    trend?: number[];
    lastWeek?: number;
    stockedDaysAgo?: number;
  } = {},
): StylePlan {
  return {
    name,
    supplier,
    category,
    priceDollars,
    costDollars,
    sizes: more.sizes ?? "shoes",
    stockedDaysAgo: more.stockedDaysAgo ?? 420,
    lastSoldDaysAgo: perWeek >= 7 ? 1 : 2,
    sales: { perWeek, trend: more.trend, lastWeek: more.lastWeek },
    stock: { total, out: more.out },
  };
}

/** A style that hardly sells any more. The weeks end in zeros. */
function slow(
  name: string,
  supplier: string,
  category: StyleCategory,
  [priceDollars, costDollars]: [number, number],
  weeks: number[],
  lastSoldDaysAgo: number,
  total: number,
  sizes: SizeRun = "shoes",
): StylePlan {
  return {
    name,
    supplier,
    category,
    priceDollars,
    costDollars,
    sizes,
    stockedDaysAgo: 210,
    lastSoldDaysAgo,
    sales: { weeks },
    stock: { total },
  };
}

const HEARTLAND = "Heartland Footwear Supply";

export const northsideStyles: StylePlan[] = [
  // The story of the reorder suggestion: 30 pairs came 42 days ago, 27 sold in
  // six weeks (5 a week, until the four best sizes ran out 6 days ago), and
  // the 3 pairs left are in sizes few people ask for.
  {
    name: "Nike Air Max 90",
    supplier: "Nike",
    category: "sneakers",
    priceDollars: 150,
    costDollars: 90,
    sizes: "shoes",
    stockedDaysAgo: 42,
    lastSoldDaysAgo: 6,
    sales: { weeks: [0, 0, 0, 0, 0, 0, 5, 6, 4, 5, 5, 2] },
    soldBySize: { "8": 1, "8.5": 2, "9": 5, "9.5": 5, "10": 2, "11": 1 },
    stock: { bySize: { "8": 1, "11": 1, "12": 1 } },
  },
  steady("Nike Air Force 1", "Nike", "sneakers", [115, 60], 18, 118, {
    out: ["13"],
  }),
  steady("Nike Pegasus 41", "Nike", "running", [140, 74], 13, 88),
  steady("Nike Court Vision Low", "Nike", "sneakers", [80, 42], 10, 64),
  slow(
    "Nike Killshot 2",
    "Nike",
    "sneakers",
    [90, 48],
    [4, 4, 3, 3, 3, 2, 2, 1, 0, 0, 0, 0],
    31,
    22,
  ),
  steady("Adidas Samba OG", "Adidas", "sneakers", [100, 52], 22, 142, {
    trend: [0.9, 1.1],
    lastWeek: 0.8,
  }),
  // Low in the middle sizes, with nothing on order.
  {
    name: "Adidas Gazelle",
    supplier: "Adidas",
    category: "sneakers",
    priceDollars: 100,
    costDollars: 52,
    sizes: "shoes",
    stockedDaysAgo: 300,
    lastSoldDaysAgo: 1,
    sales: { perWeek: 12, lastWeek: 0.7 },
    stock: {
      bySize: {
        "7": 3,
        "7.5": 4,
        "8": 4,
        "8.5": 2,
        "9": 1,
        "10.5": 2,
        "11": 5,
        "12": 3,
        "13": 2,
      },
    },
  },
  steady("Adidas Stan Smith", "Adidas", "sneakers", [95, 50], 8, 62),
  steady("Adidas Ultraboost 5", "Adidas", "running", [180, 96], 6, 44, {
    out: ["7"],
  }),
  // Low in the middle sizes. More is on an order that came only in part.
  {
    name: "New Balance 574",
    supplier: "New Balance",
    category: "sneakers",
    priceDollars: 90,
    costDollars: 47,
    sizes: "shoes",
    stockedDaysAgo: 510,
    lastSoldDaysAgo: 1,
    sales: { perWeek: 16, lastWeek: 0.6 },
    stock: {
      bySize: {
        "7": 2,
        "7.5": 4,
        "8": 3,
        "10": 1,
        "10.5": 2,
        "11": 4,
        "12": 3,
        "13": 2,
      },
    },
  },
  steady("New Balance 990v6", "New Balance", "sneakers", [200, 108], 6, 46, {
    out: ["13"],
  }),
  steady("New Balance 9060", "New Balance", "sneakers", [150, 80], 10, 76, {
    trend: [0.8, 1.2],
    stockedDaysAgo: 190,
  }),
  steady("New Balance 1080", "New Balance", "running", [165, 88], 7, 52),
  // Ran low, and 12 pairs arrived today: 2, 3, 3, 2 and 2 in sizes 8.5 to
  // 10.5. None of those have sold yet.
  {
    name: "Hoka Clifton 9",
    supplier: "Deckers",
    category: "running",
    priceDollars: 145,
    costDollars: 77,
    sizes: "shoes",
    stockedDaysAgo: 340,
    lastSoldDaysAgo: 1,
    sales: { perWeek: 11, lastWeek: 0.5 },
    stock: {
      bySize: {
        "7": 2,
        "7.5": 3,
        "8": 3,
        "8.5": 2,
        "9": 3,
        "9.5": 3,
        "10": 2,
        "10.5": 2,
        "11": 4,
        "12": 3,
        "13": 2,
      },
    },
  },
  steady("Hoka Bondi 9", "Deckers", "running", [170, 90], 9, 68, {
    out: ["7"],
  }),
  steady("UGG Classic Short", "Deckers", "boots", [180, 97], 8, 46, {
    trend: [0.7, 1.3],
  }),
  steady("UGG Neumel", "Deckers", "boots", [150, 80], 6, 38, {
    trend: [0.8, 1.2],
  }),
  slow(
    "Teva Hurricane",
    "Deckers",
    "sandals",
    [80, 42],
    [6, 5, 4, 3, 3, 2, 1, 0, 0, 0, 0, 0],
    38,
    26,
  ),
  // Low in the middle sizes. The order that would fix it is 8 days late.
  {
    name: "Brooks Ghost 16",
    supplier: "Brooks",
    category: "running",
    priceDollars: 140,
    costDollars: 74,
    sizes: "shoes",
    stockedDaysAgo: 380,
    lastSoldDaysAgo: 1,
    sales: { perWeek: 15, lastWeek: 0.5 },
    stock: {
      bySize: {
        "7": 3,
        "7.5": 4,
        "8": 3,
        "8.5": 1,
        "10.5": 1,
        "11": 4,
        "12": 4,
        "13": 3,
      },
    },
  },
  steady("Brooks Adrenaline GTS", "Brooks", "running", [140, 74], 8, 54),
  steady("Brooks Glycerin 22", "Brooks", "running", [165, 88], 5, 42),
  // Overstocked: 30 weeks of sales on the shelf.
  steady("Vans Old Skool", "Vans", "sneakers", [70, 37], 5, 150, {
    trend: [1.1, 0.9],
  }),
  steady("Vans Classic Slip-On", "Vans", "sneakers", [60, 32], 8, 58),
  slow(
    "Vans Sk8-Hi",
    "Vans",
    "sneakers",
    [80, 42],
    [5, 4, 4, 3, 3, 2, 2, 1, 0, 0, 0, 0],
    33,
    34,
  ),
  steady("Birkenstock Boston", "Birkenstock", "sandals", [165, 88], 8, 60, {
    sizes: "european",
  }),
  steady("Birkenstock Arizona", "Birkenstock", "sandals", [110, 58], 3, 24, {
    sizes: "european",
    trend: [1.3, 0.7],
  }),
  // The story of the markdown suggestion. Mostly the largest and smallest
  // sizes are left. The last 8 weeks are the ones on the Today card.
  {
    name: "Fall Boots",
    supplier: HEARTLAND,
    category: "boots",
    priceDollars: 120,
    costDollars: 62,
    sizes: "shoes",
    stockedDaysAgo: 128,
    lastSoldDaysAgo: 41,
    sales: { weeks: [9, 11, 8, 7, 6, 3, 1, 0, 0, 0, 0, 0] },
    stock: {
      bySize: {
        "7": 4,
        "7.5": 4,
        "8": 3,
        "8.5": 2,
        "9": 1,
        "9.5": 2,
        "10": 2,
        "10.5": 3,
        "11": 4,
        "12": 3,
        "13": 3,
      },
    },
  },
  steady("Chelsea Boots", HEARTLAND, "boots", [130, 68], 8, 56),
  steady("Waterproof Hikers", HEARTLAND, "boots", [125, 65], 5, 40, {
    out: ["7"],
  }),
  slow(
    "Rubber Rain Boots",
    HEARTLAND,
    "boots",
    [70, 36],
    [3, 5, 4, 3, 3, 2, 2, 1, 0, 0, 0, 0],
    35,
    28,
  ),
  steady("Nike Revolution Kids", "Nike", "kids", [60, 32], 9, 62, {
    sizes: "kids",
  }),
  steady("Light-Up Sneakers", HEARTLAND, "kids", [45, 24], 13, 88, {
    sizes: "kids",
  }),
  steady("Kids' Snow Boots", HEARTLAND, "kids", [55, 29], 11, 60, {
    sizes: "kids",
    trend: [0.7, 1.3],
  }),
  steady("Kids' School Shoes", HEARTLAND, "kids", [50, 26], 8, 70, {
    sizes: "kids",
  }),
  steady("Crew Socks, 3 pairs", HEARTLAND, "accessories", [16, 7], 74, 480, {
    sizes: "letters",
  }),
  steady("Cushioned Insoles", HEARTLAND, "accessories", [28, 12], 18, 130, {
    sizes: "letters",
  }),
  steady("Shoe Care Kit", HEARTLAND, "accessories", [18, 8], 21, 140, {
    sizes: "one",
  }),
  steady("Waterproof Spray", HEARTLAND, "accessories", [14, 6], 38, 260, {
    sizes: "one",
  }),
];
