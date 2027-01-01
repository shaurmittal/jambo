// @vitest-environment jsdom
import { cleanup, fireEvent, render, screen } from "@testing-library/react";
import type { ComponentProps } from "react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { SupplierFilter } from "./supplier-filter";

// The real link needs Next's router around it.
vi.mock("next/link", () => ({
  default: ({ onClick, ...link }: ComponentProps<"a">) => (
    <a
      {...link}
      onClick={(event) => {
        event.preventDefault();
        onClick?.(event);
      }}
    />
  ),
}));
const router = vi.hoisted(() => ({ replace: vi.fn() }));
vi.mock("next/navigation", () => ({ useRouter: () => router }));

const suppliers = [
  { id: "a", name: "Adidas" },
  { id: "b", name: "Brooks" },
];

beforeEach(() => vi.clearAllMocks());
afterEach(cleanup);

test("choosing a supplier puts it in the address, and everyone takes it out", () => {
  render(<SupplierFilter suppliers={suppliers} selectedId={null} />);
  const select = screen.getByLabelText<HTMLSelectElement>("Supplier");
  expect(select.selectedOptions[0].textContent).toBe("All suppliers");
  // Nothing to clear.
  expect(screen.queryByRole("link")).toBeNull();

  fireEvent.change(select, { target: { value: "b" } });
  expect(router.replace).toHaveBeenLastCalledWith("/purchasing?supplier=b", {
    scroll: false,
  });
  fireEvent.change(select, { target: { value: "" } });
  expect(router.replace).toHaveBeenLastCalledWith("/purchasing", {
    scroll: false,
  });
});

test("a chosen supplier can be cleared with a link", () => {
  render(<SupplierFilter suppliers={suppliers} selectedId="b" />);
  expect(screen.getByLabelText<HTMLSelectElement>("Supplier").value).toBe("b");
  expect(
    screen
      .getByRole("link", { name: "Show all suppliers" })
      .getAttribute("href"),
  ).toBe("/purchasing");
});

test("clearing keeps the keyboard at the filter, because the link goes away", () => {
  render(<SupplierFilter suppliers={suppliers} selectedId="b" />);
  const link = screen.getByRole("link", { name: "Show all suppliers" });
  link.focus();
  fireEvent.click(link);
  expect(document.activeElement).toBe(screen.getByLabelText("Supplier"));
});
