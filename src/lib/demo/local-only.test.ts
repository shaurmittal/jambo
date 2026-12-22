import { describe, expect, test } from "vitest";
import { isLocalSupabaseUrl } from "./local-only";

describe("isLocalSupabaseUrl", () => {
  test("accepts Supabase running on this computer", () => {
    expect(isLocalSupabaseUrl("http://127.0.0.1:54321")).toBe(true);
    expect(isLocalSupabaseUrl("http://localhost:54321")).toBe(true);
    expect(isLocalSupabaseUrl("http://[::1]:54321")).toBe(true);
  });

  test("refuses a hosted project", () => {
    expect(isLocalSupabaseUrl("https://abcdefgh.supabase.co")).toBe(false);
    expect(isLocalSupabaseUrl("https://db.example.com")).toBe(false);
  });

  test("refuses addresses dressed up to look local", () => {
    expect(isLocalSupabaseUrl("http://127.0.0.1.example.com")).toBe(false);
    expect(isLocalSupabaseUrl("http://localhost.example.com")).toBe(false);
    expect(isLocalSupabaseUrl("http://localhost@example.com")).toBe(false);
    expect(isLocalSupabaseUrl("https://localhost:54321")).toBe(false);
  });

  test("refuses a missing or broken address", () => {
    expect(isLocalSupabaseUrl(undefined)).toBe(false);
    expect(isLocalSupabaseUrl("")).toBe(false);
    expect(isLocalSupabaseUrl("not an address")).toBe(false);
  });
});
