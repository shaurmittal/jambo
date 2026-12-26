import { ArrowLeftIcon } from "lucide-react";
import { useEffect, type ReactNode, type RefObject } from "react";
import { Button } from "@/components/ui/button";
import {
  SheetDescription,
  SheetHeader,
  SheetTitle,
} from "@/components/ui/sheet";

type TeamPanelProps = {
  title: string;
  description: ReactNode;
  /** Goes back to the list. The list itself has none. */
  onBack?: () => void;
  headingRef: RefObject<HTMLHeadingElement | null>;
  children: ReactNode;
};

/**
 * One page of the team sheet: a heading, and what is under it. The list, the
 * form and the time off each fill the sheet in turn.
 *
 * A page with a way back puts the keyboard on its heading when it opens. A
 * screen reader then says where it is, and phones do not open their keyboard.
 */
export function TeamPanel({
  title,
  description,
  onBack,
  headingRef,
  children,
}: TeamPanelProps) {
  const isSubpage = onBack !== undefined;
  useEffect(() => {
    if (isSubpage) headingRef.current?.focus();
  }, [isSubpage, headingRef]);

  return (
    <div className="flex min-h-0 flex-1 flex-col">
      <SheetHeader className="border-b pb-4">
        {onBack && (
          <Button
            variant="ghost"
            size="sm"
            className="mb-1 -ml-2 self-start px-2"
            onClick={onBack}
          >
            <ArrowLeftIcon aria-hidden />
            Back to team
          </Button>
        )}
        <SheetTitle ref={headingRef} tabIndex={-1}>
          {title}
        </SheetTitle>
        <SheetDescription>{description}</SheetDescription>
      </SheetHeader>
      {children}
    </div>
  );
}

/** The part of a page that scrolls, so that what is around it stays put. */
export function TeamPanelBody({ children }: { children: ReactNode }) {
  return (
    <div className="flex min-h-0 flex-1 flex-col gap-5 overflow-y-auto overscroll-contain p-5">
      {children}
    </div>
  );
}
