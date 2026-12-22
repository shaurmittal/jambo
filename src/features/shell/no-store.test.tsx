// @vitest-environment jsdom
import {
  act,
  cleanup,
  fireEvent,
  render,
  screen,
} from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { signOut } from "@/features/auth/actions";
import { NoStore } from "./no-store";

// The real one runs on the server and needs a request.
vi.mock("@/features/auth/actions", () => ({ signOut: vi.fn() }));

const button = () => screen.getByRole("button");

beforeEach(() => {
  render(<NoStore email="theo.park@example.com" />);
});
afterEach(() => {
  cleanup();
  vi.resetAllMocks();
});

test("says what is wrong, what to do, and who is signed in", () => {
  expect(screen.getByRole("heading", { level: 1 }).textContent).toBe(
    "Your account isn't linked to a store yet",
  );
  expect(screen.getByText(/Ask the person who invited you/)).toBeTruthy();
  expect(screen.getByText("theo.park@example.com")).toBeTruthy();
});

test("Sign out calls the action once and says it is busy", async () => {
  let finish = () => {};
  vi.mocked(signOut).mockReturnValue(
    new Promise((resolve) => {
      finish = resolve;
    }),
  );
  fireEvent.click(button());
  await vi.waitFor(() => expect(button().textContent).toBe("Signing out…"));
  fireEvent.click(button());
  expect(signOut).toHaveBeenCalledTimes(1);

  // React waits for one unfinished action before it settles the next, so an
  // action left hanging here would break the test below.
  await act(async () => finish());
  expect(button().textContent).toBe("Sign out");
});

test("a failed sign out says so and can be tried again", async () => {
  vi.mocked(signOut).mockRejectedValue(new Error("no connection"));
  // `act` waits until everything the click set off has finished.
  await act(async () => fireEvent.click(button()));
  expect(screen.getByRole("alert").textContent).toContain(
    "We couldn't sign you out",
  );
  expect(button().textContent).toBe("Sign out");
});
