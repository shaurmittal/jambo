"use server";

import { asScheduler, refuse } from "@/features/schedule/actions/as-scheduler";
import { firstName } from "@/lib/domain/shift-messages";
import {
  logRequestSchema,
  type LogRequestInput,
  type LogRequestResult,
} from "./schema";

/** Postgres's code for "this id is taken". */
const UNIQUE_VIOLATION = "23505";

/**
 * Writes down something a customer asked for. Rows are only ever added, so
 * there is no edit and no undo.
 *
 * The server decides the moment, who wrote it and, for a style from the
 * catalogue, its name and price. Those are facts, and not for a browser to say.
 */
export async function logRequest(
  input: LogRequestInput,
): Promise<LogRequestResult> {
  return asScheduler(
    "what customers asked for",
    logRequestSchema,
    input,
    async ({ supabase, user, store }, values) => {
      const { requestId, styleId, asked, amount, ...rest } = values;
      const [style, profile] = await Promise.all([
        styleId === null
          ? null
          : supabase
              .from("styles")
              .select("name, price_cents")
              .eq("id", styleId)
              .eq("store_id", store.id)
              .maybeSingle()
              .throwOnError(),
        supabase
          .from("profiles")
          .select("full_name")
          .eq("id", user.id)
          .maybeSingle()
          .throwOnError(),
      ]);
      if (style && !style.data) {
        return refuse(
          "That style isn't in your stock list any more. Reload the page, or type it in your own words.",
        );
      }

      const { error } = await supabase.from("demand_requests").insert({
        id: requestId,
        store_id: store.id,
        requested_at: new Date().toISOString(),
        style_id: styleId,
        style_name: style?.data?.name ?? asked,
        size: rest.size,
        outcome: rest.outcome,
        bought_instead: rest.boughtInstead,
        value_cents: style?.data ? style.data.price_cents : amount,
        // First names, as the team is called everywhere else. 80 is the
        // database's limit, and an email address can be longer.
        logged_by_name: (
          firstName(profile.data?.full_name ?? "") || user.email
        ).slice(0, 80),
      });
      // Saved before, but the answer got lost on the way and somebody pressed
      // Save again. What they changed since is not saved, so say so.
      if (error?.code === UNIQUE_VIOLATION) {
        return refuse(
          "This request is already in the list. Close this to see it.",
        );
      }
      if (error) throw error;
      return { ok: true, id: requestId };
    },
  );
}
