// @vitest-environment jsdom
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { PrintStoreLine } from "./print-store-line";

afterEach(cleanup);

test("a demo store's paper says that it is demo data", () => {
  render(<PrintStoreLine store={{ name: "Northside Shoes", isDemo: true }} />);
  expect(screen.getByText("Northside Shoes")).toBeTruthy();
  expect(screen.getByText("Demo data")).toBeTruthy();
});

test("a real store's paper does not", () => {
  render(<PrintStoreLine store={{ name: "Real Shoes", isDemo: false }} />);
  expect(screen.getByText("Real Shoes")).toBeTruthy();
  expect(screen.queryByText("Demo data")).toBeNull();
});
