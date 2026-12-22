import * as React from "react";
import { cn } from "@/lib/utils";

type Category = "inventory" | "pricing" | "staffing";

const categories: Record<Category, { label: string; className: string }> = {
  inventory: { label: "Inventory", className: "bg-lilac-tint text-lilac-ink" },
  pricing: { label: "Pricing", className: "bg-mustard-tint text-mustard-ink" },
  staffing: {
    label: "Staffing",
    className: "bg-success-tint text-success-ink",
  },
};

type CategoryTagProps = Omit<React.ComponentProps<"span">, "children"> & {
  category: Category;
};

/** The small uppercase tag that says which part of the store a card is about. */
function CategoryTag({ category, className, ...props }: CategoryTagProps) {
  const { label, className: colors } = categories[category];

  return (
    <span
      data-slot="category-tag"
      className={cn(
        "inline-flex w-fit shrink-0 items-center rounded-sm px-2 py-1 text-label whitespace-nowrap uppercase",
        colors,
        className,
      )}
      {...props}
    >
      {label}
    </span>
  );
}

export { CategoryTag };
