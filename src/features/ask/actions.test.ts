import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { getViewer } from "@/lib/auth/current-store";
import { askJambo } from "./actions";
import { answerQuestion } from "./answer-question";
import { readStyleNames } from "./read-stock";

vi.mock("server-only", () => ({}));
vi.mock("@/lib/auth/current-store", () => ({ getViewer: vi.fn() }));
vi.mock("@/features/recommendations/read-pending", () => ({
  readPending: async () => [],
}));
vi.mock("./answer-question", () => ({ answerQuestion: vi.fn() }));
vi.mock("./read-stock", () => ({ readStyleNames: vi.fn() }));

const as = (role: "owner" | "manager" | "staff") =>
  vi.mocked(getViewer).mockResolvedValue({
    supabase: {},
    membership: { role, store: { timeZone: "America/Chicago" } },
  } as unknown as Awaited<ReturnType<typeof getViewer>>);

const logged = vi.spyOn(console, "error").mockImplementation(() => {});
beforeEach(() => void vi.mocked(readStyleNames).mockResolvedValue([]));
afterEach(() => vi.clearAllMocks());

test("nobody signed in and staff get no answer, and nothing is read", async () => {
  vi.mocked(getViewer).mockResolvedValue(null);
  expect(await askJambo({ text: "sales yesterday" })).toMatchObject({
    ok: false,
  });
  as("staff");
  expect(await askJambo({ text: "sales yesterday" })).toEqual({
    ok: false,
    error: "Only an owner or a manager can ask about the store.",
  });
  expect(readStyleNames).not.toHaveBeenCalled();
});

test("what is not a question is refused before anything is read", async () => {
  as("owner");
  for (const input of [{ text: " " }, { text: "a".repeat(501) }, { text: 5 }]) {
    expect(await askJambo(input as { text: string })).toMatchObject({
      ok: false,
    });
  }
  expect(await askJambo(undefined as never)).toMatchObject({ ok: false });
  expect(readStyleNames).not.toHaveBeenCalled();
});

test("a question it does not know gets others to ask instead", async () => {
  as("manager");
  const result = await askJambo({ text: "what is the weather in Paris" });
  expect(result).toMatchObject({ ok: true, reply: { kind: "cannot" } });
  expect(answerQuestion).not.toHaveBeenCalled();
});

test("told to do something, it says where that is done", async () => {
  as("owner");
  const result = await askJambo({ text: "order 10 samba" });
  expect(result).toMatchObject({
    ok: true,
    reply: {
      kind: "cannot",
      text: expect.stringContaining("doesn't place"),
      link: { href: "/purchasing" },
    },
  });
  expect(answerQuestion).not.toHaveBeenCalled();
});

test("a failure is logged without the question", async () => {
  as("owner");
  vi.mocked(answerQuestion).mockRejectedValue({
    code: "57014",
    message: "slow",
  });
  const result = await askJambo({ text: "what were my sales yesterday" });
  expect(result).toMatchObject({ ok: false });
  expect(logged).toHaveBeenCalledTimes(1);
  expect(JSON.stringify(logged.mock.calls)).not.toContain("yesterday");
});
