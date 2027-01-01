"use client";

import { PlusIcon } from "lucide-react";
import { useLayoutEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { LogRequestForm } from "./log-request-form";
import type { AskableStyle } from "./queries";

type LogRequestButtonProps = {
  styles: readonly AskableStyle[];
  currency: string;
};

/** Opens the form. The one thing on this page that saves something. */
export function LogRequestButton(props: LogRequestButtonProps) {
  const [isOpen, setIsOpen] = useState(false);
  // A page that was left must not come back with this open.
  useLayoutEffect(() => () => setIsOpen(false), []);
  return (
    <Dialog open={isOpen} onOpenChange={setIsOpen}>
      <DialogTrigger render={<Button />}>
        <PlusIcon aria-hidden />
        Log a request
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Log a request</DialogTitle>
          <DialogDescription>
            Something a customer asked for and you couldn&apos;t sell them. Once
            it is saved it can&apos;t be changed.
          </DialogDescription>
        </DialogHeader>
        {/* It goes when the dialog closes, so the next one starts empty and has
            an id of its own. */}
        <LogRequestForm {...props} onClose={() => setIsOpen(false)} />
      </DialogContent>
    </Dialog>
  );
}
