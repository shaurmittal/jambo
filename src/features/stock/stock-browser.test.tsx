// @vitest-environment jsdom
import {
  act,
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import { addDays } from "@/lib/time/calendar-day";
import type { StockItem } from "./queries";
import { StockBrowser } from "./stock-browser";

vi.mock(
  "next/navigation",
  () => import("@/features/pages/test-support/address-bar"),
);

const TODAY = "2027-01-02";

const item = (
  id: string,
  name: string,
  [onHand, sold]: [number, number],
  more: Partial<StockItem> = {},
): StockItem => ({
  id,
  name,
  supplier: "Nike",
  category: "sneakers",
  priceCents: 150_00,
  unitCostCents: 90_00,
  firstStockedOn: addDays(TODAY, -200),
  lastSoldOn: addDays(TODAY, -1),
  sizes: [
    { size: "9", onHand, soldLast28Days: sold },
    { size: "9.5", onHand: 1, soldLast28Days: 1 },
  ],
  weeks: [
    { weekStart: addDays(TODAY, -14), units: 3 },
    { weekStart: addDays(TODAY, -7), units: 2 },
  ],
  orders: [],
  requests: [],
  suggestions: [],
  ...more,
});

const airMax = item("air-max", "Nike Air Max 90", [0, 5], {
  orders: [{ id: "o", number: "PO-7", expectedOn: "2026-12-30", toCome: 12 }],
  suggestions: [{ id: "s", title: "Reorder Nike Air Max 90" }],
  requests: [
    {
      id: "r",
      day: TODAY,
      requestedAt: `${TODAY}T15:00:00Z`,
      styleId: "air-max",
      styleName: "Nike Air Max 90",
      size: "9",
      outcome: "left",
      boughtInstead: null,
      valueCents: 150_00,
      loggedBy: "Priya",
    },
  ],
});
const boots = item("boots", "Fall Boots", [12, 0], {
  supplier: "Heartland",
  category: "boots",
  lastSoldOn: addDays(TODAY, -41),
  sizes: [{ size: "9", onHand: 12, soldLast28Days: 0 }],
});
const samba = item("samba", "Adidas Samba OG", [8, 8], { supplier: "Adidas" });

const show = (address = "/stock") => {
  window.history.replaceState(null, "", address);
  return render(
    <StockBrowser
      items={[airMax, boots, samba]}
      today={TODAY}
      currency="USD"
    />,
  );
};
const names = () =>
  within(screen.getByRole("list", { name: "Styles" }))
    .queryAllByRole("button")
    .map(({ textContent }) => textContent);
const search = () => screen.getByLabelText("Search by style or supplier");
const address = () => window.location.pathname + window.location.search;

beforeEach(() => window.history.replaceState(null, "", "/stock"));
afterEach(cleanup);

describe("filtering", () => {
  test("typing filters at once and keeps the address in step", () => {
    show();
    expect(names()).toHaveLength(3);
    fireEvent.change(search(), { target: { value: "heart" } });
    expect(names()).toEqual(["Fall Boots"]);
    expect(search()).toHaveProperty("value", "heart");
    expect(address()).toBe("/stock?q=heart");
    expect(screen.getByRole("status").textContent).toContain("1 style");
  });

  test("the filter and the category work together", () => {
    show();
    fireEvent.click(screen.getByRole("radio", { name: "Slow" }));
    expect(names()).toEqual(["Fall Boots"]);
    fireEvent.change(screen.getByLabelText("Category"), {
      target: { value: "sneakers" },
    });
    expect(address()).toBe("/stock?show=slow&category=sneakers");
    expect(screen.queryByRole("list", { name: "Styles" })).toBeNull();

    fireEvent.click(screen.getByRole("button", { name: "Show all styles" }));
    expect(names()).toHaveLength(3);
    expect(address()).toBe("/stock");
    // The button is gone, so the keyboard goes to the search box.
    expect(document.activeElement).toBe(search());
  });

  test("the address decides what a reload shows", () => {
    show("/stock?show=sizes_out");
    expect(names()).toEqual(["Nike Air Max 90"]);
    expect(
      screen
        .getByRole("radio", { name: "Sizes out" })
        .getAttribute("aria-checked"),
    ).toBe("true");
  });

  test("a link followed while the page is open is shown", () => {
    show("/stock?show=slow");
    act(() => window.history.replaceState(null, "", "/stock?q=samba"));
    expect(names()).toEqual(["Adidas Samba OG"]);
    expect(search()).toHaveProperty("value", "samba");
  });

  test("only the store's own categories can be picked", () => {
    show();
    const options = within(screen.getByLabelText("Category")).getAllByRole(
      "option",
    );
    expect(options.map(({ textContent }) => textContent)).toEqual([
      "All categories",
      "Sneakers",
      "Boots",
    ]);
  });
});

test("a size that is out says so in words", () => {
  show();
  const sizes = screen.getByRole("list", {
    name: "Nike Air Max 90, in stock by size",
  });
  expect(sizes.textContent).toContain("Size 90: out of stock");
  expect(screen.getByText("1 size out")).toBeTruthy();
});

describe("the sheet", () => {
  test("opens from a row, and Escape gives the keyboard back to it", async () => {
    show("/stock?q=air");
    const row = screen.getByRole("button", { name: "Nike Air Max 90" });
    row.focus();
    fireEvent.click(row);
    const sheet = screen.getByRole("dialog", { name: "Nike Air Max 90" });
    expect(address()).toBe("/stock?q=air&style=air-max");
    await waitFor(() =>
      expect(sheet.contains(document.activeElement)).toBe(true),
    );

    fireEvent.keyDown(document.activeElement!, { key: "Escape" });
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(address()).toBe("/stock?q=air");
    await waitFor(() =>
      expect(document.activeElement?.textContent).toBe("Nike Air Max 90"),
    );
  });

  test("opens from the address, with everything about the style", () => {
    show("/stock?style=air-max");
    const sheet = within(screen.getByRole("dialog"));
    expect(sheet.getByRole("row", { name: "9 0, out 5" })).toBeTruthy();
    expect(sheet.getByText("5 sold")).toBeTruthy();
    expect(sheet.getByText("40%")).toBeTruthy();
    expect(sheet.getByText("12 pairs to come")).toBeTruthy();
    expect(sheet.getByText("3 days late")).toBeTruthy();
    expect(sheet.getByText("1 request")).toBeTruthy();
    expect(sheet.getByText("Reorder Nike Air Max 90")).toBeTruthy();
    expect(
      sheet.getByRole("link", { name: "Decide on Today" }).getAttribute("href"),
    ).toBe("/today");
  });

  test("closing a style that the filters hide still works", async () => {
    show("/stock?show=slow&style=samba");
    fireEvent.click(screen.getByRole("button", { name: "Close" }));
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(address()).toBe("/stock?show=slow");
  });

  test("an unknown style is explained, and the list is there", () => {
    show("/stock?style=nope");
    expect(screen.queryByRole("dialog")).toBeNull();
    expect(screen.getByRole("status").textContent).toContain(
      "isn't in your stock list",
    );
    expect(names()).toHaveLength(3);
    fireEvent.click(
      screen.getByRole("button", { name: "Dismiss this message" }),
    );
    expect(address()).toBe("/stock");
    expect(document.activeElement).toBe(search());
  });
});
