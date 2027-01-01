import { z } from "zod";

/**
 * The fixed lists the recommendation tables use. The database has the same
 * lists as Postgres enums, and recommendation-enums.test.ts fails if the two
 * differ.
 */

/** What Jambo proposes to do. (`recommendation_kind`) */
export const recommendationKinds = [
  "reorder",
  "markdown",
  "add_shift",
] as const;
export const recommendationKindSchema = z.enum(recommendationKinds);
export type RecommendationKind = z.infer<typeof recommendationKindSchema>;

/** The tag on the card. (`recommendation_category`) */
export const recommendationCategories = [
  "inventory",
  "pricing",
  "staffing",
] as const;
export const recommendationCategorySchema = z.enum(recommendationCategories);
export type RecommendationCategory = z.infer<
  typeof recommendationCategorySchema
>;

/** Which tag each kind of recommendation carries. */
export const categoryOfKind: Record<
  RecommendationKind,
  RecommendationCategory
> = {
  reorder: "inventory",
  markdown: "pricing",
  add_shift: "staffing",
};

/** How sure Jambo is. (`recommendation_confidence`) */
export const recommendationConfidences = ["early", "medium", "high"] as const;
export const recommendationConfidenceSchema = z.enum(recommendationConfidences);
export type RecommendationConfidence = z.infer<
  typeof recommendationConfidenceSchema
>;

/**
 * Where a recommendation stands. "edited" is approved with changes, and
 * "expired" is no longer needed. (`recommendation_status`)
 */
export const recommendationStatuses = [
  "pending",
  "approved",
  "edited",
  "skipped",
  "expired",
] as const;
export const recommendationStatusSchema = z.enum(recommendationStatuses);
export type RecommendationStatus = z.infer<typeof recommendationStatusSchema>;

/** Demo data, simple rules, or a trained model. (`recommendation_generator`) */
export const recommendationGenerators = ["seed", "rules", "model"] as const;
export const recommendationGeneratorSchema = z.enum(recommendationGenerators);
export type RecommendationGenerator = z.infer<
  typeof recommendationGeneratorSchema
>;

/** One line of the decision log. (`decision_kind`) */
export const decisionKinds = [
  "approved",
  "edited",
  "skipped",
  "undone",
] as const;
export const decisionKindSchema = z.enum(decisionKinds);
export type DecisionKind = z.infer<typeof decisionKindSchema>;

/** Why the owner skipped, as they picked it. (`skip_reason`) */
export const skipReasons = [
  "not_now",
  "disagree_with_numbers",
  "already_handled",
  "other",
] as const;
export const skipReasonSchema = z.enum(skipReasons);
export type SkipReason = z.infer<typeof skipReasonSchema>;

/**
 * What became of an approval. "needs_connection" means nothing was sent,
 * because nothing is connected. (`action_status`)
 */
export const actionStatuses = [
  "pending",
  "done",
  "failed",
  "needs_connection",
  "undone",
] as const;
export const actionStatusSchema = z.enum(actionStatuses);
export type ActionStatus = z.infer<typeof actionStatusSchema>;

/** The weather in a word. (`weather_condition`) */
export const weatherConditions = [
  "sunny",
  "mostly_sunny",
  "partly_cloudy",
  "cloudy",
  "fog",
  "rain",
  "snow",
  "thunderstorm",
] as const;
export const weatherConditionSchema = z.enum(weatherConditions);
export type WeatherCondition = z.infer<typeof weatherConditionSchema>;
