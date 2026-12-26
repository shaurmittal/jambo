import {
  CheckIcon,
  OctagonXIcon,
  TriangleAlertIcon,
  XIcon,
} from "lucide-react";
import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

/** Each kind has its own icon as well as its own color. */
const kinds = {
  success: { icon: CheckIcon, className: "bg-success-tint text-success-ink" },
  warning: {
    icon: TriangleAlertIcon,
    className: "bg-mustard-tint text-mustard-ink",
  },
  danger: { icon: OctagonXIcon, className: "bg-danger-tint text-danger-ink" },
} as const;

export type NoticeKind = keyof typeof kinds;

type NoticeProps = {
  kind: NoticeKind;
  onDismiss: () => void;
  children: ReactNode;
  className?: string;
};

/**
 * A message about the page that stays until it is dismissed, for things worth
 * reading slowly. A toast is for what may vanish.
 *
 * Put it inside an element with `role="status"` that is always on the page.
 * That is what makes a screen reader say it when it appears.
 */
function Notice({ kind, onDismiss, children, className }: NoticeProps) {
  const { icon: Icon, className: colors } = kinds[kind];
  return (
    <div
      data-slot="notice"
      className={cn(
        "flex items-start gap-2.5 rounded-panel py-2 pr-2 pl-4 text-body",
        colors,
        className,
      )}
    >
      <Icon aria-hidden className="mt-1.75 size-4 shrink-0" />
      <p className="min-w-0 flex-1 py-1">{children}</p>
      <button
        type="button"
        onClick={onDismiss}
        className="flex size-8 shrink-0 items-center justify-center rounded-control"
      >
        <XIcon aria-hidden className="size-4" />
        <span className="sr-only">Dismiss this message</span>
      </button>
    </div>
  );
}

export { Notice };
