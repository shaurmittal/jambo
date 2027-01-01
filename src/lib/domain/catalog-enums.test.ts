import { expect, test } from "vitest";
import {
  billKinds,
  demandOutcomes,
  expenseCategories,
  purchaseOrderStatuses,
  styleCategories,
} from "@/lib/domain/catalog-enums";
import { Constants } from "@/lib/supabase/database.types";

const inDatabase = Constants.public.Enums;

test.each([
  ["style category", styleCategories, inDatabase.style_category],
  ["demand outcome", demandOutcomes, inDatabase.demand_outcome],
  [
    "purchase order status",
    purchaseOrderStatuses,
    inDatabase.purchase_order_status,
  ],
  ["bill kind", billKinds, inDatabase.bill_kind],
  ["expense category", expenseCategories, inDatabase.expense_category],
])("the %s list matches the database", (_name, inCode, inDb) => {
  expect(inCode).toEqual(inDb);
});
