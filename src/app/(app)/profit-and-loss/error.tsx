"use client";

import { LoadError } from "@/features/pages/load-error";

/** Shown in place of the page when it cannot be loaded. */
export default function ProfitError(props: {
  error: unknown;
  retry: () => void;
}) {
  return <LoadError page="Profit and loss" {...props} />;
}
