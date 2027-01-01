// @vitest-environment jsdom
import {
  act,
  cleanup,
  fireEvent,
  render,
  screen,
  within,
} from "@testing-library/react";
import { Activity, StrictMode } from "react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import type { Answer } from "@/lib/domain/ask/answers/answer";
import { askJambo } from "./actions";
import { AskPage } from "./ask-page";
import { handOver } from "./handoff";
import type { AskResult } from "./types";

vi.mock("./actions", () => ({ askJambo: vi.fn() }));
const action = vi.mocked(askJambo);

const answer = (changes: Partial<Answer> = {}): AskResult => ({
  ok: true,
  reply: {
    kind: "answer",
    answer: {
      text: "You have 3 pairs of Pegasus.",
      numbers: [{ label: "Size 9", value: "Out" }],
      unknown: "Jambo can't see a pair in the wrong box.",
      source: "From the stock on record now.",
      link: { href: "/stock/1", label: "Open Pegasus" },
      suggestion: null,
      ...changes,
    },
  },
});

const scrollIntoView = vi.fn();
beforeEach(() => {
  // jsdom does not lay a page out, so it has nothing to scroll.
  Element.prototype.scrollIntoView = scrollIntoView;
});
afterEach(() => {
  cleanup();
  vi.clearAllMocks();
});

const show = (first: { question: string; result: AskResult } | null = null) =>
  render(
    <AskPage
      opening={["Is my gross margin on target?"]}
      all={["Who is working now?"]}
      first={first}
    />,
  );
const box = () => screen.getByRole("textbox", { name: /Ask Jambo/ });
const log = () => screen.getByRole("log");
const type = (text: string) =>
  fireEvent.change(box(), { target: { value: text } });
const pressEnter = (more = {}) =>
  act(async () => void fireEvent.keyDown(box(), { key: "Enter", ...more }));
const press = (name: string) =>
  act(async () => void fireEvent.click(screen.getByRole("button", { name })));

test("starts with no conversation, and with questions to press", () => {
  show();
  expect(screen.queryByRole("log")).toBeNull();
  expect(
    screen.getByRole("heading", { level: 1, name: /I'm Jambo/ }),
  ).toBeTruthy();
  expect(screen.getByText(/Free conversation comes later/)).toBeTruthy();
});

test("Enter asks, empties the box, and shows all of the answer", async () => {
  action.mockResolvedValue(
    answer({ suggestion: { title: "Reorder Pegasus", href: "/today" } }),
  );
  show();
  type("  how many pegasus? ");
  await pressEnter();
  expect(action).toHaveBeenCalledWith({ text: "how many pegasus?" });
  expect(box()).toHaveProperty("value", "");
  const said = within(log());
  expect(said.getByText("how many pegasus?")).toBeTruthy();
  expect(said.getByText("You have 3 pairs of Pegasus.")).toBeTruthy();
  expect(said.getByText("Out")).toBeTruthy();
  expect(said.getByText(/wrong box/)).toBeTruthy();
  expect(
    said.getByRole("link", { name: "Open Pegasus" }).getAttribute("href"),
  ).toBe("/stock/1");
  expect(said.getByRole("link", { name: "Reorder Pegasus" })).toBeTruthy();
});

test("Shift with Enter does not ask", async () => {
  show();
  type("how many");
  await pressEnter({ shiftKey: true });
  expect(action).not.toHaveBeenCalled();
});

test("an empty box says so and stays focused", async () => {
  show();
  await press("Ask");
  expect(action).not.toHaveBeenCalled();
  expect(screen.getByRole("alert").textContent).toBe("Type a question first.");
  expect(document.activeElement).toBe(box());
  type("s");
  expect(screen.queryByRole("alert")).toBeNull();
});

test("asks one at a time, and keeps what was typed meanwhile", async () => {
  let finish: (result: AskResult) => void = () => {};
  action.mockReturnValue(new Promise((resolve) => (finish = resolve)));
  show();
  await press("Is my gross margin on target?");
  expect(within(log()).getByText("Looking at your numbers…")).toBeTruthy();
  type("and cash?");
  await pressEnter();
  expect(action).toHaveBeenCalledTimes(1);
  expect(box()).toHaveProperty("value", "and cash?");
  await act(async () => finish(answer()));
  expect(within(log()).queryByText("Looking at your numbers…")).toBeNull();
  await pressEnter();
  expect(action).toHaveBeenCalledTimes(2);
  expect(log().querySelectorAll("li p.self-end")).toHaveLength(2);
});

test("a question Jambo can't answer offers others, which ask at once", async () => {
  action.mockResolvedValueOnce({
    ok: true,
    reply: {
      kind: "cannot",
      text: "Jambo can't answer that yet.",
      instead: ["Will we run out of cash?"],
    },
  });
  action.mockResolvedValueOnce(answer());
  show();
  type("what is the weather");
  await pressEnter();
  expect(within(log()).getByText("Jambo can't answer that yet.")).toBeTruthy();
  await press("Will we run out of cash?");
  expect(action).toHaveBeenLastCalledWith({ text: "Will we run out of cash?" });
});

test("a lost connection is said, and asking again replaces it", async () => {
  action.mockRejectedValueOnce(new Error("fetch failed"));
  action.mockResolvedValueOnce(answer());
  show();
  type("how many pegasus");
  await pressEnter();
  expect(within(log()).getByText(/No answer came back/)).toBeTruthy();
  await press("Ask again");
  expect(within(log()).queryByText(/No answer came back/)).toBeNull();
  expect(within(log()).getByText("You have 3 pairs of Pegasus.")).toBeTruthy();
  expect(within(log()).getAllByText("how many pegasus")).toHaveLength(1);
});

test("a question from the address is there on arrival, without a jump", () => {
  show({ question: "how many pegasus", result: answer() });
  expect(within(log()).getByText("how many pegasus")).toBeTruthy();
  expect(action).not.toHaveBeenCalled();
  expect(scrollIntoView).not.toHaveBeenCalled();
});

test("a question typed on Today is asked once, on arrival", async () => {
  action.mockResolvedValue(answer());
  handOver("how many pegasus");
  await act(async () => void show());
  expect(action).toHaveBeenCalledExactlyOnceWith({ text: "how many pegasus" });
  expect(within(log()).getByText("You have 3 pairs of Pegasus.")).toBeTruthy();

  cleanup();
  await act(async () => void show());
  expect(action).toHaveBeenCalledTimes(1);
});

/** The page as Next.js keeps it: hidden when left, and shown again later. */
const kept = (isShown: boolean) => (
  <StrictMode>
    <Activity mode={isShown ? "visible" : "hidden"}>
      <AskPage
        opening={["Is my gross margin on target?"]}
        all={[]}
        first={null}
      />
    </Activity>
  </StrictMode>
);
/** Long enough for what the page does right after it is left or opened. */
const settle = () => act(() => new Promise((done) => setTimeout(done, 5)));

test("leaving the page clears the conversation, so no old number comes back", async () => {
  action.mockResolvedValue(answer());
  const { rerender } = render(kept(true));
  await press("Is my gross margin on target?");
  expect(within(log()).getByText("You have 3 pairs of Pegasus.")).toBeTruthy();
  rerender(kept(false));
  await settle();
  rerender(kept(true));
  await settle();
  expect(screen.queryByRole("log")).toBeNull();
});

test("an answer that arrives after leaving is not shown either", async () => {
  let finish: (result: AskResult) => void = () => {};
  action.mockReturnValue(new Promise((resolve) => (finish = resolve)));
  const { rerender } = render(kept(true));
  await press("Is my gross margin on target?");
  rerender(kept(false));
  await settle();
  await act(async () => finish(answer()));
  rerender(kept(true));
  await settle();
  expect(screen.queryByRole("log")).toBeNull();
});

test("a question from Today is asked once on a page that was left before", async () => {
  action.mockResolvedValue(answer());
  const { rerender } = render(kept(true));
  await press("Is my gross margin on target?");
  rerender(kept(false));
  await settle();
  handOver("how many pegasus");
  rerender(kept(true));
  await settle();
  expect(action).toHaveBeenCalledTimes(2);
  expect(action).toHaveBeenLastCalledWith({ text: "how many pegasus" });
  expect(log().querySelectorAll("li p.self-end")).toHaveLength(1);
});

test("in development's double run it is asked once and stays", async () => {
  action.mockResolvedValue(answer());
  handOver("how many pegasus");
  render(kept(true));
  await settle();
  expect(action).toHaveBeenCalledExactlyOnceWith({ text: "how many pegasus" });
  expect(within(log()).getByText("how many pegasus")).toBeTruthy();
});

test("a question from Today waits for the one before it", async () => {
  let finish: (result: AskResult) => void = () => {};
  action.mockReturnValueOnce(new Promise((resolve) => (finish = resolve)));
  action.mockResolvedValue(answer());
  const page = (isShown: boolean) => (
    <Activity mode={isShown ? "visible" : "hidden"}>
      <AskPage
        opening={["Is my gross margin on target?"]}
        all={[]}
        first={null}
      />
    </Activity>
  );
  const { rerender } = render(page(true));
  await press("Is my gross margin on target?");
  // Away and back at once, before anything was cleared.
  rerender(page(false));
  handOver("how many pegasus");
  rerender(page(true));
  await act(async () => finish(answer()));
  await settle();
  expect(action).toHaveBeenLastCalledWith({ text: "how many pegasus" });
  expect(within(log()).getByText("how many pegasus")).toBeTruthy();
});

test("a question from the address is asked again on coming back", async () => {
  action.mockResolvedValue(answer({ text: "You have 2 pairs of Pegasus." }));
  const page = (isShown: boolean) => (
    <StrictMode>
      <Activity mode={isShown ? "visible" : "hidden"}>
        <AskPage
          opening={[]}
          all={[]}
          first={{ question: "how many pegasus", result: answer() }}
        />
      </Activity>
    </StrictMode>
  );
  const { rerender } = render(page(true));
  await settle();
  expect(within(log()).getByText("You have 3 pairs of Pegasus.")).toBeTruthy();
  expect(action).not.toHaveBeenCalled();
  rerender(page(false));
  await settle();
  rerender(page(true));
  await settle();
  expect(action).toHaveBeenCalledExactlyOnceWith({ text: "how many pegasus" });
  expect(within(log()).queryByText("You have 3 pairs of Pegasus.")).toBeNull();
  expect(within(log()).getByText("You have 2 pairs of Pegasus.")).toBeTruthy();
});

test("while one is being answered, the buttons are off and keep the keyboard", async () => {
  let finish: (result: AskResult) => void = () => {};
  action.mockResolvedValueOnce({
    ok: true,
    reply: {
      kind: "cannot",
      text: "Jambo doesn't place orders from here.",
      instead: ["What should I order?"],
      link: { href: "/purchasing", label: "Open Purchasing" },
    },
  });
  action.mockReturnValueOnce(new Promise((resolve) => (finish = resolve)));
  show();
  type("order 10 pegasus");
  await pressEnter();
  expect(
    within(log())
      .getByRole("link", { name: "Open Purchasing" })
      .getAttribute("href"),
  ).toBe("/purchasing");
  const chip = screen.getByRole("button", { name: "What should I order?" });
  expect(chip.getAttribute("aria-disabled")).toBeNull();
  chip.focus();
  await press("What should I order?");
  expect(chip.getAttribute("aria-disabled")).toBe("true");
  expect(document.activeElement).toBe(chip);
  await press("What should I order?");
  expect(action).toHaveBeenCalledTimes(2);
  await act(async () => finish(answer()));
  expect(chip.getAttribute("aria-disabled")).toBeNull();
});
