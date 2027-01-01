"use client";

import { LoadError } from "@/features/pages/load-error";

type DemandErrorProps = { error: unknown; retry: () => void };

/** Shown in place of the page when it cannot be loaded. */
export default function DemandError(props: DemandErrorProps) {
  return <LoadError page="Missed demand" {...props} />;
}
