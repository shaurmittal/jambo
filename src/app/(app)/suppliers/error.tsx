"use client";

import { LoadError } from "@/features/pages/load-error";

type ErrorProps = { error: unknown; retry: () => void };

export default function SuppliersError(props: ErrorProps) {
  return <LoadError page="Suppliers" {...props} />;
}
