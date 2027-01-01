// @vitest-environment jsdom
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { Activity } from "react";
import { afterEach, beforeEach, describe, expect, test, vi } from "vitest";
import type { DemandRequest } from "@/lib/domain/missed-demand";
import { logRequest } from "./actions";
import { DemandPage } from "./demand-page";
import type { AskableStyle } from "./queries";

vi.mock(
  "next/navigation",
  () => import("@/features/pages/test-support/address-bar"),
);
vi.mock("./actions", () => ({ logRequest: vi.fn() }));
const toast = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn() }));
vi.mock("sonner", () => ({ toast }));

const TODAY = "2027-01-02";
const SAMBA = "11111111-1111-4111-8111-111111111111";
const styles: AskableStyle[] = [
  { id: SAMBA, name: "Adidas Samba OG", priceCents: 100_00, sizes: ["8", "9"] },
];

const request = (
  id: string,
  day: string,
  more: Partial<DemandRequest> = {},
): DemandRequest => ({
  id,
  day,
  requestedAt: `${day}T17:00:00Z`,
  styleId: SAMBA,
  styleName: "Adidas Samba OG",
  size: "9",
  outcome: "left",
  boughtInstead: null,
  valueCents: 100_00,
  loggedBy: "Priya",
  ...more,
});
const requests = [
  request("today", TODAY),
  request("yesterday", "2027-01-01"),
  request("unknown", "2026-12-30", {
    styleId: null,
    styleName: "On Cloud 6",
    valueCents: null,
    outcome: "bought_other",
    boughtInstead: "Nike Pegasus 41",
  }),
  request("old", "2026-12-10"),
];

const page = (all = requests) => (
  <DemandPage
    requests={all}
    styles={styles}
    today={TODAY}
    currency="USD"
    timeZone="America/New_York"
  />
);
const show = (address = "/missed-demand", all = requests) => {
  window.history.replaceState(null, "", address);
  return render(page(all));
};
const card = (name: string) =>
  screen.getByText(name, { selector: "dt" }).parentElement!.textContent;

beforeEach(() => {
  vi.clearAllMocks();
  vi.mocked(logRequest).mockResolvedValue({ ok: true, id: "any" });
});
afterEach(cleanup);

describe("the numbers", () => {
  test("stop at yesterday, and say what came in today", () => {
    show();
    expect(card("Requests")).toBe("Requests2and 1 so far today");
    expect(card("Value asked for")).toBe(
      "Value asked for$1001 request without a price, not counted",
    );
    expect(card("Bought something else")).toContain("No price known");
  });

  test("the period changes at once, and is in the address", () => {
    show();
    fireEvent.click(screen.getByRole("radio", { name: "30 days" }));
    expect(card("Requests")).toContain("3");
    expect(window.location.search).toBe("?period=month");
    fireEvent.click(screen.getByRole("radio", { name: "7 days" }));
    expect(window.location.search).toBe("");
  });

  test("the list has today's request, and never shows an unknown price as $0", () => {
    show();
    const list = within(
      screen.getByRole("region", { name: "Requests, newest first" }),
    );
    expect(
      list
        .getAllByRole("heading", { level: 3 })
        .map(({ textContent }) => textContent),
    ).toEqual(["Today", "Yesterday", "Wed, Dec 30"]);
    expect(list.getByText("No price")).toBeTruthy();
    expect(list.getByText("Took Nike Pegasus 41")).toBeTruthy();
    expect(document.body.textContent).not.toContain("$0");
  });

  test("a style links to its sheet, and something not carried does not", () => {
    show();
    const ranking = within(
      screen.getByRole("region", { name: "Asked for most" }),
    );
    expect(
      ranking.getAllByRole("link").map((link) => link.getAttribute("href")),
    ).toEqual([`/stock?style=${SAMBA}`]);
    expect(ranking.getByText("not in your stock list")).toBeTruthy();
  });

  test("a long list is cut, and can be shown in full", () => {
    const many = Array.from({ length: 20 }, (_, index) =>
      request(`r${String(index).padStart(2, "0")}`, "2027-01-01"),
    );
    show("/missed-demand", many);
    const list = within(
      screen.getByRole("region", { name: "Requests, newest first" }),
    );
    expect(list.getByText("12 of 20 shown")).toBeTruthy();
    fireEvent.click(list.getByRole("button", { name: "Show more" }));
    expect(list.getAllByText("Left without buying")).toHaveLength(20);
    expect(list.queryByRole("button", { name: "Show more" })).toBeNull();
  });

  test("the last Show more hands the keyboard to the first new row", () => {
    const many = Array.from({ length: 30 }, (_, index) =>
      request(`r${String(index).padStart(2, "0")}`, "2027-01-01", {
        styleId: null,
        styleName: `Shoe ${String(index + 1).padStart(2, "0")}`,
      }),
    );
    show("/missed-demand", many);
    for (const [name, presses, firstNew] of [
      ["Requests, newest first", 2, "Shoe 25"],
      ["Asked for most", 3, "Shoe 25"],
    ] as const) {
      const region = within(screen.getByRole("region", { name }));
      for (let press = 1; press <= presses; press += 1) {
        const button = region.getByRole("button", { name: "Show more" });
        button.focus();
        fireEvent.click(button);
        // While there is more to show, the button stays and keeps it.
        if (press < presses) expect(document.activeElement).toBe(button);
      }
      expect(region.queryByRole("button", { name: "Show more" })).toBeNull();
      expect(document.activeElement?.textContent).toContain(firstNew);
      // That row alone, and not the whole page.
      expect(document.activeElement?.textContent).not.toContain("Shoe 24");
    }
  });

  test("a store without requests is told what to do", () => {
    show("/missed-demand", []);
    expect(screen.getByText(/press Log a request/)).toBeTruthy();
  });
});

describe("Log a request", () => {
  function open() {
    show();
    fireEvent.click(screen.getByRole("button", { name: "Log a request" }));
    return within(screen.getByRole("dialog"));
  }
  const type = (
    dialog: ReturnType<typeof open>,
    label: RegExp | string,
    value: string,
  ) => fireEvent.change(dialog.getByLabelText(label), { target: { value } });
  const save = (dialog: ReturnType<typeof open>) =>
    fireEvent.click(dialog.getByRole("button", { name: "Save request" }));

  test("is closed when somebody leaves the page and comes back", () => {
    window.history.replaceState(null, "", "/missed-demand");
    // Next.js keeps a page that was left, hidden, with its state.
    const at = (mode: "visible" | "hidden") => (
      <Activity mode={mode}>{page()}</Activity>
    );
    const { rerender } = render(at("visible"));
    fireEvent.click(screen.getByRole("button", { name: "Log a request" }));
    expect(screen.getByRole("dialog")).toBeTruthy();
    rerender(at("hidden"));
    rerender(at("visible"));
    expect(screen.queryByRole("dialog")).toBeNull();
  });

  test("a style from the list is sent by its id, without a price to type", async () => {
    const dialog = open();
    type(dialog, "Price (optional)", "75");
    type(dialog, "What did they ask for?", "adidas samba og");
    expect(dialog.getByText("In your stock list at $100.")).toBeTruthy();
    expect(dialog.queryByLabelText("Price (optional)")).toBeNull();
    type(dialog, "Size (optional)", "9");
    fireEvent.click(dialog.getByLabelText("Left without buying"));
    save(dialog);

    await waitFor(() => expect(logRequest).toHaveBeenCalledTimes(1));
    expect(logRequest).toHaveBeenCalledWith({
      requestId: expect.stringMatching(/^[0-9a-f-]{36}$/),
      styleId: SAMBA,
      asked: "adidas samba og",
      size: "9",
      outcome: "left",
      boughtInstead: "",
      amount: "",
    });
    await waitFor(() => expect(screen.queryByRole("dialog")).toBeNull());
    expect(toast.success).toHaveBeenCalledWith("Request saved.");
  });

  test("free text goes as it was typed, with what they took instead", async () => {
    const dialog = open();
    type(dialog, "What did they ask for?", "Red boots");
    type(dialog, "Price (optional)", "89.50");
    expect(dialog.queryByLabelText(/take instead/)).toBeNull();
    fireEvent.click(dialog.getByLabelText("Bought something else"));
    type(dialog, /take instead/, "Fall Boots");
    save(dialog);
    await waitFor(() =>
      expect(logRequest).toHaveBeenCalledWith(
        expect.objectContaining({
          styleId: null,
          asked: "Red boots",
          outcome: "bought_other",
          boughtInstead: "Fall Boots",
          amount: "89.50",
        }),
      ),
    );
  });

  test("says what is missing, and sends nothing", async () => {
    const dialog = open();
    type(dialog, "Price (optional)", "0");
    save(dialog);
    expect(await dialog.findByText("Write what they asked for.")).toBeTruthy();
    expect(dialog.getByText("Choose what happened.")).toBeTruthy();
    expect(
      dialog.getByText("Leave the price empty if you don't know it."),
    ).toBeTruthy();
    expect(logRequest).not.toHaveBeenCalled();
  });

  test("a no from the server keeps the form and what is in it", async () => {
    vi.mocked(logRequest).mockResolvedValue({ ok: false, error: "No." });
    const dialog = open();
    type(dialog, "What did they ask for?", "Red boots");
    fireEvent.click(dialog.getByLabelText("Will wait for it"));
    save(dialog);
    expect(await dialog.findByText("No.")).toBeTruthy();
    expect(dialog.getByLabelText("What did they ask for?")).toHaveProperty(
      "value",
      "Red boots",
    );
    expect(toast.success).not.toHaveBeenCalled();

    // The same request again keeps its id, so it cannot be counted twice.
    save(dialog);
    await waitFor(() => expect(logRequest).toHaveBeenCalledTimes(2));
    const [first, second] = vi.mocked(logRequest).mock.calls;
    expect(second[0].requestId).toBe(first[0].requestId);
  });
});
