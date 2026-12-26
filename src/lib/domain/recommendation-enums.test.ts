import { expect, test } from "vitest";
import {
  actionStatuses,
  categoryOfKind,
  decisionKinds,
  recommendationCategories,
  recommendationConfidences,
  recommendationGenerators,
  recommendationKinds,
  recommendationStatuses,
  skipReasons,
  weatherConditions,
} from "@/lib/domain/recommendation-enums";
import { Constants } from "@/lib/supabase/database.types";

const inDatabase = Constants.public.Enums;

test.each([
  ["recommendation kind", recommendationKinds, inDatabase.recommendation_kind],
  [
    "recommendation category",
    recommendationCategories,
    inDatabase.recommendation_category,
  ],
  [
    "recommendation confidence",
    recommendationConfidences,
    inDatabase.recommendation_confidence,
  ],
  [
    "recommendation status",
    recommendationStatuses,
    inDatabase.recommendation_status,
  ],
  [
    "recommendation generator",
    recommendationGenerators,
    inDatabase.recommendation_generator,
  ],
  ["decision kind", decisionKinds, inDatabase.decision_kind],
  ["skip reason", skipReasons, inDatabase.skip_reason],
  ["action status", actionStatuses, inDatabase.action_status],
  ["weather condition", weatherConditions, inDatabase.weather_condition],
])("the %s list matches the database", (_name, inCode, inDb) => {
  expect(inCode).toEqual(inDb);
});

test("every kind has a category", () => {
  expect(Object.keys(categoryOfKind).sort()).toEqual(
    [...recommendationKinds].sort(),
  );
  for (const category of Object.values(categoryOfKind)) {
    expect(recommendationCategories).toContain(category);
  }
});
