"use client";

import { LoadError } from "@/features/pages/load-error";

type StockErrorProps = { error: unknown; retry: () => void };

/** Shown in place of the page when it cannot be loaded. */
export default function StockError(props: StockErrorProps) {
  return <LoadError page="Stock and sizes" {...props} />;
}
