"use client";

import { LoadError } from "@/features/pages/load-error";

/** Shown in place of the page when it cannot be loaded. */
export default function AskError(props: { error: unknown; retry: () => void }) {
  return <LoadError page="Ask Jambo" {...props} />;
}
