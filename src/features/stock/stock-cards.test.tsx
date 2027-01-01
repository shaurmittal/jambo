// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import type { StockStyle } from "@/lib/domain/stock";
import { StockCards } from "./stock-cards";

afterEach(cleanup);

test("without slow styles it does not claim that everything sold", () => {
  // Too new to call slow, and it has not sold yet.
  const justArrived: StockStyle = {
    id: "new",
    name: "Nike Pegasus 41",
    supplier: "Nike",
    category: "sneakers",
    priceCents: 140_00,
    unitCostCents: 70_00,
    firstStockedOn: "2026-12-30",
    lastSoldOn: null,
    sizes: [{ size: "9", onHand: 6, soldLast28Days: 0 }],
  };
  render(
    <StockCards styles={[justArrived]} today="2027-01-02" currency="USD" />,
  );
  const card = screen.getByText("Money in slow stock").parentElement!;
  expect(card.textContent).toBe("Money in slow stock$0No slow styles");
});
