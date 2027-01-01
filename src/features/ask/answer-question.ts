import "server-only";
import { readDemand } from "@/features/missed-demand/read-demand";
import {
  readCashAhead,
  readEarnings,
  readStyleSales,
} from "@/features/profit/read";
import { readOrders } from "@/features/purchasing/read-orders";
import { readPending } from "@/features/recommendations/read-pending";
import type { PendingRecommendation } from "@/features/recommendations/types";
import { readWeekInput } from "@/features/schedule/read-week";
import { readFloor, readKpis } from "@/features/today/read-parts";
import type { CurrentStore, Viewer } from "@/lib/auth/current-store";
import type { Answer, OpenSuggestion } from "@/lib/domain/ask/answers/answer";
import {
  bestSupplierAnswer,
  onTheWayAnswer,
  supplierAnswer,
} from "@/lib/domain/ask/answers/buying";
import {
  missedDemandAnswer,
  sizesAskedAnswer,
  whatToOrderAnswer,
} from "@/lib/domain/ask/answers/demand";
import {
  bestStylesAnswer,
  cashAnswer,
  marginAnswer,
  profitAnswer,
  salesAnswer,
  worstStylesAnswer,
} from "@/lib/domain/ask/answers/money";
import {
  sizesOutAnswer,
  slowStockAnswer,
  stockTotalAnswer,
  styleStockAnswer,
} from "@/lib/domain/ask/answers/stock";
import { onNowAnswer, staffingAnswer } from "@/lib/domain/ask/answers/team";
import type { Asked } from "@/lib/domain/ask/match";
import {
  dayAsked,
  demandPeriod,
  isAboutToday,
  salesPeriod,
} from "@/lib/domain/ask/wordings";
import { styleProfits, stylesUnderTarget } from "@/lib/domain/profit";
import type { StoreRole } from "@/lib/domain/roles";
import { supplierSummaries } from "@/lib/domain/suppliers";
import { startOfWeek } from "@/lib/time/calendar-day";
import { businessDayOf } from "@/lib/time/zoned";
import { readStockStyles } from "./read-stock";

/** Who is asking, in which store, and what time it is there. */
export type AskReader = {
  supabase: Viewer["supabase"];
  role: StoreRole;
  store: CurrentStore;
  now: Date;
  /** The calendar day it is now in the store. */
  today: string;
};

/**
 * Reads what one question needs, and nothing else, and hands it to the function
 * that writes the answer. Every read and every sum is the one the page with the
 * same number uses, so an answer and its page cannot disagree.
 */
export async function answerQuestion(
  asked: Asked,
  reader: AskReader,
): Promise<Answer> {
  const { store, today } = reader;
  const context = {
    today,
    currency: store.currency,
    timeZone: store.timeZone,
  };
  const { style } = asked;

  switch (asked.id) {
    case "sales":
      return salesAnswer(
        await readKpis(reader, salesPeriod(asked)),
        context,
        isAboutToday(asked),
      );
    case "margin": {
      const [yesterday, month, sales] = await Promise.all([
        readKpis(reader, "today"),
        readKpis(reader, "month"),
        readStyleSales(reader),
      ]);
      const target = month.grossMargin?.targetPct;
      return marginAnswer(
        {
          yesterday,
          month,
          under: target === undefined ? null : stylesUnderTarget(sales, target),
        },
        context,
      );
    }
    case "profit":
      return profitAnswer((await readEarnings(reader)).statement, context);
    case "best_styles":
      return bestStylesAnswer(
        styleProfits(await readStyleSales(reader)),
        context,
      );
    case "worst_styles":
      return worstStylesAnswer(
        styleProfits(await readStyleSales(reader)),
        context,
      );
    case "cash":
      return cashAnswer(await readCashAhead(reader), context);
    case "style_stock": {
      const [styles, orders, pending] = await Promise.all([
        readStockStyles(reader),
        readOrders(reader),
        readPending(reader),
      ]);
      const own = styles.find(({ id }) => id === style?.id);
      if (!own) throw new Error("The style is gone since it was asked about");
      return styleStockAnswer(
        {
          style: own,
          size: asked.size,
          orders,
          suggestion: firstAbout(pending, ["reorder", "markdown"], own.name),
        },
        context,
      );
    }
    case "stock_total":
      return stockTotalAnswer(await readStockStyles(reader), context);
    case "sizes_out":
    case "slow_stock": {
      const [styles, pending] = await Promise.all([
        readStockStyles(reader),
        readPending(reader),
      ]);
      return asked.id === "sizes_out"
        ? sizesOutAnswer(
            { styles, suggestion: firstAbout(pending, ["reorder"]) },
            context,
          )
        : slowStockAnswer(
            { styles, suggestion: firstAbout(pending, ["markdown"]) },
            context,
          );
    }
    case "sizes_asked":
      return sizesAskedAnswer(
        {
          requests: await readDemand(reader),
          style,
          period: demandPeriod(asked, "month"),
        },
        context,
      );
    case "missed_demand":
      return missedDemandAnswer(
        await readDemand(reader),
        demandPeriod(asked, "week"),
        context,
      );
    case "what_to_order": {
      const [requests, styles, pending] = await Promise.all([
        readDemand(reader),
        readStockStyles(reader),
        readPending(reader),
      ]);
      return whatToOrderAnswer(
        {
          season: asked.season,
          style,
          requests,
          styles,
          suggestion: firstAbout(pending, ["reorder"], style?.name),
        },
        context,
      );
    }
    case "on_the_way":
      return onTheWayAnswer(await readOrders(reader), context);
    case "suppliers":
    case "best_supplier": {
      const [suppliers, orders] = await Promise.all([
        readSuppliers(reader),
        readOrders(reader),
      ]);
      // The answer says nothing about bills, so they are not read.
      const summaries = supplierSummaries({
        suppliers,
        orders,
        bills: [],
        today,
      });
      return asked.id === "suppliers"
        ? supplierAnswer(summaries)
        : bestSupplierAnswer(summaries);
    }
    case "staffing": {
      const day = dayAsked(asked, today);
      const weekStart = startOfWeek(day, store.weekStartsOn);
      const [input, pending] = await Promise.all([
        readWeekInput(reader, weekStart, today),
        readPending(reader),
      ]);
      const shift = pending.find(
        (one) =>
          one.kind === "add_shift" &&
          businessDayOf(new Date(one.payload.startsAt), store.timeZone) === day,
      );
      return staffingAnswer(
        {
          input,
          day,
          suggestion: shift
            ? { title: shift.title, href: `/schedule?week=${weekStart}` }
            : null,
        },
        context,
      );
    }
    case "on_now":
      return onNowAnswer(await readFloor(reader));
  }
}

/** The first waiting suggestion of these kinds, for one style if it is named. */
function firstAbout(
  pending: readonly PendingRecommendation[],
  kinds: readonly ("reorder" | "markdown")[],
  styleName?: string,
): OpenSuggestion | null {
  const found = pending.find(
    (one) =>
      one.kind !== "add_shift" &&
      kinds.includes(one.kind) &&
      (styleName === undefined || one.payload.style === styleName),
  );
  return found ? { title: found.title, href: "/today" } : null;
}

async function readSuppliers({ supabase, store }: AskReader) {
  const { data } = await supabase
    .from("suppliers")
    .select(
      "id, name, lead_time_days, payment_terms_days, minimum_order_cents, order_email, notes",
    )
    .eq("store_id", store.id)
    .throwOnError();
  return data.map((row) => ({
    id: row.id,
    name: row.name,
    leadTimeDays: row.lead_time_days,
    paymentTermsDays: row.payment_terms_days,
    minimumOrderCents: row.minimum_order_cents,
    orderEmail: row.order_email,
    notes: row.notes,
  }));
}
