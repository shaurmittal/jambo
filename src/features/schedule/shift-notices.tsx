import { OctagonXIcon, TriangleAlertIcon } from "lucide-react";
import type { ReactNode } from "react";
import { cn } from "@/lib/utils";
import type { ShiftProblems } from "./shift-text";

/**
 * What is wrong with the shift being typed. An error and a warning differ in
 * their icon and their first words as well as in color.
 */
export function ShiftNotices({
  id,
  problems: { errors, warnings },
  isSuggestion = false,
}: {
  id: string;
  problems: ShiftProblems;
  /** In the form of a suggestion, which is approved and not saved. */
  isSuggestion?: boolean;
}) {
  return (
    // Always there, so that a screen reader says what appears in it.
    <div
      id={id}
      aria-live="polite"
      className="flex flex-col gap-2 empty:hidden"
    >
      {errors.length > 0 && (
        <Notice
          title={
            isSuggestion ? "This can't be approved" : "This can't be saved"
          }
          sentences={errors}
          icon={<OctagonXIcon />}
          className="bg-danger-tint text-danger-ink"
        />
      )}
      {warnings.length > 0 && (
        <Notice
          title={
            errors.length > 0
              ? "Also worth a look"
              : `Worth a look. You can still ${isSuggestion ? "approve" : "save"}.`
          }
          sentences={warnings}
          icon={<TriangleAlertIcon />}
          className="bg-mustard-tint text-mustard-ink"
        />
      )}
    </div>
  );
}

function Notice({
  title,
  sentences,
  icon,
  className,
}: {
  title: string;
  sentences: string[];
  icon: ReactNode;
  className: string;
}) {
  return (
    <div
      className={cn(
        "flex items-start gap-2 rounded-control px-3 py-2.5 text-small",
        className,
      )}
    >
      <span aria-hidden className="mt-0.5 shrink-0 [&_svg]:size-4">
        {icon}
      </span>
      <div className="min-w-0">
        <p className="font-medium">{title}</p>
        <ul>
          {sentences.map((sentence) => (
            <li key={sentence}>{sentence}</li>
          ))}
        </ul>
      </div>
    </div>
  );
}
