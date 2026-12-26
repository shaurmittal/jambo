"use client";

import { CopyIcon, Trash2Icon } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuGroup,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { ExplainedButton } from "@/components/ui/explained-button";
import { InfoPopover } from "@/components/ui/info-popover";
import { Notice } from "@/components/ui/notice";
import {
  Popover,
  PopoverContent,
  PopoverDescription,
  PopoverHeader,
  PopoverTitle,
  PopoverTrigger,
} from "@/components/ui/popover";
import { SegmentedControl } from "@/components/ui/segmented-control";
import {
  Sheet,
  SheetClose,
  SheetContent,
  SheetDescription,
  SheetFooter,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from "@/components/ui/sheet";
import { SwatchPicker } from "@/components/ui/swatch-picker";
import { InitialCircle } from "@/features/schedule/initial-circle";
import { Row } from "./section";

const ranges = [
  { value: "today", label: "Today" },
  { value: "week", label: "Week" },
  { value: "month", label: "Month" },
];

export function SegmentedControlDemo() {
  const [range, setRange] = useState("today");

  return (
    <Row>
      <SegmentedControl
        aria-label="Time range"
        options={ranges}
        value={range}
        onValueChange={setRange}
      />
      <span className="text-small text-ink-muted">Selected: {range}</span>
    </Row>
  );
}

export function ExplainedButtonDemo() {
  const [isOff, setIsOff] = useState(true);
  const whyOff = isOff
    ? { title: "Nothing to post yet", reason: "This week has no shifts yet." }
    : null;

  return (
    <Row label="Explained">
      <ExplainedButton whyOff={whyOff}>Post</ExplainedButton>
      <ExplainedButton variant="secondary" whyOff={whyOff}>
        <CopyIcon />
        Copy
      </ExplainedButton>
      <Button variant="ghost" onClick={() => setIsOff(!isOff)}>
        Turn them {isOff ? "on" : "off"}
      </Button>
    </Row>
  );
}

const notices = [
  { kind: "success", text: "Copied 24 shifts." },
  {
    kind: "warning",
    text: "No shifts were copied. Skipped 1: Sam is off Monday.",
  },
  {
    kind: "danger",
    text: "Nothing was copied. Look at the week, then try again.",
  },
] as const;

export function NoticeDemo() {
  const [shown, setShown] = useState<readonly string[]>(
    notices.map(({ kind }) => kind),
  );

  return (
    <div role="status" className="flex flex-col gap-3">
      {notices
        .filter(({ kind }) => shown.includes(kind))
        .map(({ kind, text }) => (
          <Notice
            key={kind}
            kind={kind}
            onDismiss={() => setShown(shown.filter((other) => other !== kind))}
          >
            {text}
          </Notice>
        ))}
    </div>
  );
}

const colors = [
  { value: "brand", label: "Brown" },
  { value: "mustard", label: "Mustard" },
  { value: "lilac", label: "Lilac" },
  { value: "success", label: "Green" },
] as const;

export function SwatchPickerDemo() {
  const [color, setColor] =
    useState<(typeof colors)[number]["value"]>("mustard");

  return (
    <div className="flex max-w-md flex-col gap-1.5 rounded-card border bg-surface p-5">
      <p id="demo-swatch-picker" className="text-small font-medium">
        Color on the schedule
      </p>
      <SwatchPicker
        aria-labelledby="demo-swatch-picker"
        value={color}
        onValueChange={setColor}
        options={colors.map((option) => ({
          ...option,
          swatch: <InitialCircle name="Sam Carter" color={option.value} />,
        }))}
      />
    </div>
  );
}

export function DialogDemo() {
  return (
    <Dialog>
      <DialogTrigger render={<Button variant="secondary" />}>
        Open dialog
      </DialogTrigger>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Post this week to the team?</DialogTitle>
          <DialogDescription>
            Five people will see their shifts for Dec 21 to 27.
          </DialogDescription>
        </DialogHeader>
        <DialogFooter>
          <DialogClose render={<Button variant="secondary" />}>
            Cancel
          </DialogClose>
          <DialogClose render={<Button />}>Post to team</DialogClose>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

export function SheetDemo({ side }: { side: "left" | "right" }) {
  return (
    <Sheet>
      <SheetTrigger render={<Button variant="secondary" />}>
        Open {side} sheet
      </SheetTrigger>
      <SheetContent side={side}>
        <SheetHeader>
          <SheetTitle>Edit shift</SheetTitle>
          <SheetDescription>Sam, Saturday 12 to 4 PM</SheetDescription>
        </SheetHeader>
        <div className="px-5">The form goes here.</div>
        <SheetFooter>
          <SheetClose render={<Button />}>Save</SheetClose>
        </SheetFooter>
      </SheetContent>
    </Sheet>
  );
}

export function PopoverDemo() {
  return (
    <Popover>
      <PopoverTrigger render={<Button variant="secondary" />}>
        Open popover
      </PopoverTrigger>
      <PopoverContent>
        <PopoverHeader>
          <PopoverTitle>Why skip?</PopoverTitle>
          <PopoverDescription>
            Optional. It helps Jambo suggest better next time.
          </PopoverDescription>
        </PopoverHeader>
        <Button size="sm" className="self-end">
          Skip
        </Button>
      </PopoverContent>
    </Popover>
  );
}

export function InfoPopoverDemo() {
  return (
    <InfoPopover
      title="More detail"
      content={
        <p className="text-small text-ink-muted">
          Opens on hover, on keyboard focus and on a tap.
        </p>
      }
      trigger={<Button variant="secondary" />}
    >
      Info popover
    </InfoPopover>
  );
}

export function DropdownMenuDemo() {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger render={<Button variant="secondary" />}>
        Open menu
      </DropdownMenuTrigger>
      <DropdownMenuContent>
        <DropdownMenuGroup>
          <DropdownMenuLabel>Sam, Saturday 12 to 4 PM</DropdownMenuLabel>
          <DropdownMenuItem onClick={() => toast("Shift copied.")}>
            <CopyIcon />
            Copy shift
          </DropdownMenuItem>
          <DropdownMenuItem disabled>Move shift, disabled</DropdownMenuItem>
        </DropdownMenuGroup>
        <DropdownMenuSeparator />
        <DropdownMenuItem onClick={() => toast("Shift deleted.")}>
          <Trash2Icon />
          Delete shift
        </DropdownMenuItem>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}

export function ToastDemo() {
  return (
    <Row>
      <Button variant="secondary" onClick={() => toast("Shift saved.")}>
        Plain toast
      </Button>
      <Button
        variant="secondary"
        onClick={() =>
          toast("Shift moved to Friday.", {
            action: {
              label: "Undo",
              onClick: () => toast("Shift moved back to Saturday."),
            },
          })
        }
      >
        Toast with Undo
      </Button>
      <Button
        variant="secondary"
        onClick={() =>
          toast.success("Week posted.", {
            description: "Five people can see their shifts.",
          })
        }
      >
        Success toast
      </Button>
      <Button
        variant="secondary"
        onClick={() =>
          toast.error("Sam already has a shift then.", {
            description: "Pick another time or another person.",
            closeButton: true,
          })
        }
      >
        Error toast
      </Button>
    </Row>
  );
}
