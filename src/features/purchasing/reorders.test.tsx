// @vitest-environment jsdom
import {
  cleanup,
  fireEvent,
  render,
  screen,
  waitFor,
  within,
} from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import {
  approveRecommendation,
  skipRecommendation,
  undoRecommendation,
} from "@/features/recommendations/actions";
import { mapPendingRows } from "@/features/recommendations/map-rows";
import { buildDemoToday } from "@/lib/demo/today";
import { orderText } from "@/lib/domain/purchasing";
import type { ApprovedReorder } from "./approved-reorders";
import type { PendingReorder } from "./queries";
import { Reorders } from "./reorders";

vi.mock("@/features/recommendations/actions", () => ({
  approveRecommendation: vi.fn(),
  skipRecommendation: vi.fn(),
  undoRecommendation: vi.fn(),
}));
const toast = vi.hoisted(() => ({ error: vi.fn(), success: vi.fn() }));
vi.mock("sonner", () => ({ toast }));

const [reorderRow] = buildDemoToday(
  "northside",
  "2027-01-02",
  new Date("2027-01-02T13:00:00Z"),
  { storeId: "store-1", timeZone: "America/New_York" },
).recommendations;
const nike = mapPendingRows(
  [{ ...reorderRow, id: "rec-1" } as never],
  "2027-01-02",
)[0] as PendingReorder;

const approved: ApprovedReorder = {
  id: "rec-1",
  payload: nike.payload,
  isEdited: false,
  approvedOn: "2027-01-02",
  text: orderText(nike.payload, {
    name: "Northside Shoes",
    currency: "USD",
    isDemo: true,
  }),
};

const page = (pending: PendingReorder[], done: ApprovedReorder[] = []) => (
  <Reorders
    pending={pending}
    approved={done}
    currency="USD"
    supplierName={null}
  />
);
const button = (name: string) => screen.getByRole("button", { name });
const approvedList = () =>
  screen.queryByRole("region", { name: "Approved, not sent" });

const writeText = vi.fn();
beforeEach(() => {
  vi.resetAllMocks();
  Object.defineProperty(navigator, "clipboard", {
    configurable: true,
    value: { writeText },
  });
});
afterEach(cleanup);

test("a suggestion shows its evidence, a reason against and three buttons", () => {
  render(page([nike]));
  const list = screen.getByRole("region", { name: "1 reorder to decide on" });
  expect(list.textContent).toContain("7 requests in 10 days");
  expect(list.textContent).toContain("12 pairs · $1,080");
  expect(list.textContent).toContain(`Watch out: ${nike.reasonsAgainst[0]}`);
  expect(list.textContent).toContain("Jambo is still learning this store");
  for (const verb of ["Approve", "Edit", "Skip"]) {
    expect(button(`${verb}: ${nike.title}`)).toBeTruthy();
  }
  expect(approvedList()).toBeNull();
});

test("Approve moves it to the approved list, and Undo brings it back", async () => {
  vi.mocked(approveRecommendation).mockResolvedValue({
    ok: true,
    outcome: "needs_connection",
    message: "Approved. Nothing was sent.",
    weekStart: null,
  });
  vi.mocked(undoRecommendation).mockResolvedValue({ ok: true });
  const { rerender } = render(page([nike]));
  fireEvent.click(button(`Approve: ${nike.title}`));
  // Until the page has the new rows, the place of the card says what happened.
  expect(await screen.findByText("Approved. Nothing was sent.")).toBeTruthy();

  rerender(page([], [approved]));
  expect(screen.queryByText("Approved. Nothing was sent.")).toBeNull();
  const card = approvedList()!;
  expect(card.textContent).toContain("Nike · 12 pairs · $1,080");
  expect(card.textContent).toContain("Approved Sat, Jan 2");
  expect(card.textContent).toContain("Not sent. No supplier is connected yet.");
  expect(
    within(within(card).getByRole("list", { name: "Pairs by size" }))
      .getAllByRole("listitem")
      .map((one) => one.textContent),
  ).toEqual(["Size 8.5 × 2", "Size 9 × 4", "Size 9.5 × 4", "Size 10 × 2"]);

  fireEvent.click(button("Undo: Nike Air Max 90"));
  await waitFor(() =>
    expect(undoRecommendation).toHaveBeenCalledWith({
      recommendationId: "rec-1",
    }),
  );
  rerender(page([nike]));
  expect(
    await screen.findByRole("button", { name: /^Approve: / }),
  ).toBeTruthy();
  expect(approvedList()).toBeNull();
});

test("an undo that is refused says why and changes nothing", async () => {
  vi.mocked(undoRecommendation).mockResolvedValue({
    ok: false,
    error: "There is nothing to undo here.",
  });
  render(page([], [approved]));
  fireEvent.click(button("Undo: Nike Air Max 90"));
  await waitFor(() =>
    expect(toast.error).toHaveBeenCalledWith("There is nothing to undo here."),
  );
  expect(approvedList()).toBeTruthy();
});

test("a skipped one stays as a row with Undo", async () => {
  vi.mocked(skipRecommendation).mockResolvedValue({ ok: true });
  const { rerender } = render(page([nike]));
  fireEvent.click(button(`Skip: ${nike.title}`));
  fireEvent.click(await screen.findByRole("button", { name: "Skip" }));
  expect(await screen.findByText("Skipped.")).toBeTruthy();
  rerender(page([]));
  expect(
    screen.getByRole("heading", { name: "No reorders to decide on" }),
  ).toBeTruthy();
  expect(button(`Undo: ${nike.title}`)).toBeTruthy();
});

test("with one supplier chosen, 'none' is only about them", () => {
  render(
    <Reorders
      pending={[]}
      approved={[]}
      currency="USD"
      supplierName="Brooks"
    />,
  );
  expect(
    screen.getByRole("heading", {
      name: "No reorders from Brooks to decide on",
    }),
  ).toBeTruthy();
});

test("Copy order says Copied only after the browser did it", async () => {
  let finish = () => {};
  writeText.mockReturnValue(
    new Promise<void>((resolve) => {
      finish = resolve;
    }),
  );
  render(page([], [approved]));
  fireEvent.click(button("Copy order: Nike Air Max 90"));
  expect(writeText).toHaveBeenCalledWith(approved.text);
  expect(screen.queryByText("Copied")).toBeNull();
  finish();
  expect(await screen.findByText("Copied")).toBeTruthy();
  expect(screen.queryByRole("textbox")).toBeNull();
});

test.each([
  ["refuses", { writeText: () => Promise.reject(new Error("no")) }],
  ["has no clipboard", undefined],
])("when the browser %s, the text is there to select", async (_, clipboard) => {
  Object.defineProperty(navigator, "clipboard", {
    configurable: true,
    value: clipboard,
  });
  render(page([], [approved]));
  fireEvent.click(button("Copy order: Nike Air Max 90"));
  const box = await screen.findByRole<HTMLTextAreaElement>("textbox", {
    name: /didn't let Jambo copy/,
  });
  expect(box.value).toBe(approved.text);
  expect(screen.queryByText("Copied")).toBeNull();
  box.focus();
  expect(box.selectionEnd - box.selectionStart).toBe(approved.text.length);
});
