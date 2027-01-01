import { PackageIcon, ShirtIcon } from "lucide-react";
import type { StyleCategory } from "@/lib/domain/catalog-enums";
import { cn } from "@/lib/utils";
import { BoxIllustration, SockIllustration } from "./accessories";
import { BootIllustration } from "./boot";
import { KidsShoeIllustration } from "./kids-shoe";
import { SandalIllustration } from "./sandal";
import { SneakerIllustration } from "./sneaker";

type ProductTileProps = {
  /** "Fall Boots". The name often hints at a shape. */
  style: string;
  /** What the catalogue says it is. Left out when only the name is known. */
  category?: StyleCategory;
  /** Counted in pairs, so it is some kind of shoe. */
  isFootwear?: boolean;
  /** "sm" is for a row in a list. The tile gets its own size from `className`. */
  size?: "md" | "sm";
  className?: string;
};

/**
 * Stands in for a product photo. There are none until a POS is connected. When
 * neither the category nor the name gives a hint, it is a plain box and not a
 * guess.
 */
export function ProductTile({
  style,
  category,
  isFootwear = false,
  size = "md",
  className,
}: ProductTileProps) {
  return (
    <div
      data-slot="product-tile"
      className={cn(
        "flex items-center justify-center bg-surface-inset text-brand",
        size === "md" ? "p-3" : "p-1.5",
        className,
      )}
    >
      {category
        ? drawingOf(category, style, size)
        : drawingFor(style, isFootwear)}
    </div>
  );
}

/** The widths that make the drawings look equally large. */
const widths = {
  md: {
    shoe: "w-24",
    boot: "w-20",
    sock: "w-17",
    box: "w-20",
    icon: "size-14",
  },
  sm: { shoe: "w-11", boot: "w-9", sock: "w-8", box: "w-9", icon: "size-8" },
} as const;

function drawingOf(category: StyleCategory, style: string, size: "md" | "sm") {
  const width = widths[size];
  switch (category) {
    case "boots":
      return <BootIllustration className={width.boot} />;
    case "sneakers":
    case "running":
      return <SneakerIllustration className={width.shoe} />;
    case "sandals":
      return <SandalIllustration className={width.shoe} />;
    case "kids":
      // Kids' boots are boots first.
      return /\bboots?\b/i.test(style) ? (
        <BootIllustration className={width.boot} />
      ) : (
        <KidsShoeIllustration className={width.shoe} />
      );
    case "accessories":
      return /\bsocks?\b/i.test(style) ? (
        <SockIllustration className={width.sock} />
      ) : (
        <BoxIllustration className={width.box} />
      );
    case "apparel":
      return (
        <ShirtIcon aria-hidden strokeWidth={1.25} className={width.icon} />
      );
  }
}

function drawingFor(style: string, isFootwear: boolean) {
  if (/\bboots?\b/i.test(style)) return <BootIllustration className="w-20" />;
  if (isFootwear || /\b(shoes?|sneakers?|runners?|trainers?)\b/i.test(style)) {
    return <SneakerIllustration className="w-24" />;
  }
  const Icon = /\b(jackets?|coats?|shirts?|tees?|hoodies?|shells?)\b/i.test(
    style,
  )
    ? ShirtIcon
    : PackageIcon;
  return <Icon aria-hidden strokeWidth={1.25} className="size-14" />;
}
