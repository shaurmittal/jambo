"use client";

import { XIcon } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { startTransition, useId, useOptimistic, useRef } from "react";
import { buttonVariants } from "@/components/ui/button";
import { Select } from "@/components/ui/select";
import { cn } from "@/lib/utils";

type SupplierFilterProps = {
  suppliers: readonly { id: string; name: string }[];
  /** `null` is everyone. */
  selectedId: string | null;
};

/**
 * Narrows the page to one supplier. The choice is in the address, so a reload
 * keeps it and the Suppliers page can link to it.
 */
export function SupplierFilter({ suppliers, selectedId }: SupplierFilterProps) {
  const id = useId();
  const router = useRouter();
  const select = useRef<HTMLSelectElement>(null);
  const [shown, setShown] = useOptimistic(selectedId);
  return (
    <div className="flex items-center gap-2 max-sm:w-full">
      {shown !== null && (
        <Link
          href="/purchasing"
          // The link goes away with the filter. Without this the keyboard would
          // start again at the top of the page.
          onClick={() => select.current?.focus()}
          className={cn(buttonVariants({ variant: "ghost" }), "px-3")}
        >
          <XIcon aria-hidden />
          Show all <span className="sr-only">suppliers</span>
        </Link>
      )}
      <label htmlFor={id} className="sr-only">
        Supplier
      </label>
      <div className="w-56 max-sm:flex-1">
        <Select
          ref={select}
          id={id}
          value={shown ?? ""}
          onChange={({ target }) => {
            const next = target.value || null;
            startTransition(() => {
              setShown(next);
              // Replace, so that Back leaves the page and not only the filter.
              router.replace(
                next ? `/purchasing?supplier=${next}` : "/purchasing",
                { scroll: false },
              );
            });
          }}
        >
          <option value="">All suppliers</option>
          {suppliers.map(({ id: supplierId, name }) => (
            <option key={supplierId} value={supplierId}>
              {name}
            </option>
          ))}
        </Select>
      </div>
    </div>
  );
}
