"use client";

import { SearchIcon } from "lucide-react";
import type { Ref } from "react";
import { Input } from "@/components/ui/input";
import { SegmentedControl } from "@/components/ui/segmented-control";
import { Select } from "@/components/ui/select";
import type { StyleCategory } from "@/lib/domain/catalog-enums";
import { stockFilters, type StockChoice } from "@/lib/domain/stock";
import { categoryNames, filterNames } from "./stock-words";

type StockToolbarProps = {
  choice: StockChoice;
  /** The categories this store has. */
  categories: readonly StyleCategory[];
  searchRef: Ref<HTMLInputElement>;
  onChange: (change: Partial<StockChoice>) => void;
};

/** Search, what to look at, and a category. */
export function StockToolbar({
  choice: { query, show, category },
  categories,
  searchRef,
  onChange,
}: StockToolbarProps) {
  return (
    <div
      role="search"
      aria-label="Styles"
      className="flex flex-wrap items-center gap-3"
    >
      <div className="relative w-full sm:w-64">
        <SearchIcon
          aria-hidden
          className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-ink-muted"
        />
        <Input
          ref={searchRef}
          type="search"
          aria-label="Search by style or supplier"
          placeholder="Search a style"
          autoComplete="off"
          className="pl-9"
          value={query}
          onChange={(event) => onChange({ query: event.target.value })}
        />
      </div>
      <SegmentedControl
        aria-label="Show"
        className="max-sm:w-full max-sm:*:px-2"
        options={stockFilters.map((value) => ({
          value,
          label: filterNames[value],
        }))}
        value={show}
        onValueChange={(value) =>
          onChange({ show: stockFilters.find((one) => one === value) })
        }
      />
      <div className="w-full sm:w-44">
        <Select
          aria-label="Category"
          value={category ?? ""}
          onChange={(event) =>
            onChange({
              category:
                categories.find((one) => one === event.target.value) ?? null,
            })
          }
        >
          <option value="">All categories</option>
          {categories.map((one) => (
            <option key={one} value={one}>
              {categoryNames[one]}
            </option>
          ))}
        </Select>
      </div>
    </div>
  );
}
