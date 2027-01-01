"use client";

import { LoadError } from "@/features/pages/load-error";

type ErrorProps = { error: unknown; retry: () => void };

export default function PurchasingError(props: ErrorProps) {
  return <LoadError page="Purchasing" {...props} />;
}
