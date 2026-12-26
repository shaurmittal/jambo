"use client";

import { PrinterIcon } from "lucide-react";
import { Button } from "@/components/ui/button";

/**
 * Opens the browser's print dialog. What comes out is `PrintWeek`.
 *
 * On a tablet it is only the icon, with its name for screen readers. With the
 * word, the buttons beside it would need a second line there.
 */
export function PrintButton() {
  return (
    <Button
      variant="secondary"
      className="md:max-lg:w-10 md:max-lg:px-0"
      onClick={() => window.print()}
    >
      <PrinterIcon aria-hidden />
      <span className="md:max-lg:sr-only">Print</span>
    </Button>
  );
}
