import { z } from "zod";

/**
 * The fixed lists the catalogue and money tables use. The database has the same
 * lists as Postgres enums, and catalog-enums.test.ts fails if the two differ.
 */

/** What sort of product a style is. (`style_category`) */
export const styleCategories = [
  "sneakers",
  "running",
  "boots",
  "sandals",
  "kids",
  "accessories",
  "apparel",
] as const;
export const styleCategorySchema = z.enum(styleCategories);
export type StyleCategory = z.infer<typeof styleCategorySchema>;

/**
 * What became of a customer who asked for something the store did not have.
 * "will_wait" means they want to hear when it is back. (`demand_outcome`)
 */
export const demandOutcomes = ["left", "bought_other", "will_wait"] as const;
export const demandOutcomeSchema = z.enum(demandOutcomes);
export type DemandOutcome = z.infer<typeof demandOutcomeSchema>;

/** Where an order with a supplier stands. (`purchase_order_status`) */
export const purchaseOrderStatuses = [
  "sent",
  "part_received",
  "received",
] as const;
export const purchaseOrderStatusSchema = z.enum(purchaseOrderStatuses);
export type PurchaseOrderStatus = z.infer<typeof purchaseOrderStatusSchema>;

/** What a bill is for. (`bill_kind`) */
export const billKinds = [
  "supplier",
  "rent",
  "wages",
  "utilities",
  "other",
] as const;
export const billKindSchema = z.enum(billKinds);
export type BillKind = z.infer<typeof billKindSchema>;

/**
 * What the store spent money on, apart from the goods it sells.
 * (`expense_category`)
 */
export const expenseCategories = [
  "rent",
  "wages",
  "owner_pay",
  "card_fees",
  "freight",
  "marketing",
  "utilities",
  "software",
  "insurance",
  "other",
] as const;
export const expenseCategorySchema = z.enum(expenseCategories);
export type ExpenseCategory = z.infer<typeof expenseCategorySchema>;
