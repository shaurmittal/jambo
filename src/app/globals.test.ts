import { readFileSync } from "node:fs";
import { describe, expect, test } from "vitest";

// Copied from the color table in docs/02-design-system.md. If a color changes
// there, change it here and in globals.css.
const DESIGN_TOKENS = {
  bg: "#F2EDE5",
  surface: "#FBF8F3",
  "surface-inset": "#F5F0E8",
  border: "#E4DBCD",
  "border-strong": "#8C8378",
  ink: "#1C1A18",
  "ink-muted": "#5F5850",
  "ink-subtle": "#7A7168",
  brand: "#8E5634",
  "brand-tint": "#EBDDD2",
  "brand-ink": "#6E3F22",
  mustard: "#E0A93C",
  "mustard-tint": "#F6E7C6",
  "mustard-ink": "#6B4A0E",
  lilac: "#D3C0D8",
  "lilac-tint": "#EEE5F0",
  "lilac-ink": "#4F3B57",
  success: "#3F6B3A",
  "success-tint": "#E1EDDC",
  "success-ink": "#2F5A2B",
  danger: "#A63A2B",
  "danger-tint": "#F6DEDA",
  "danger-ink": "#8A2A1E",
} as const;

type Token = keyof typeof DESIGN_TOKENS;

// Every text color the design system allows, and the backgrounds it may sit
// on. Mustard and lilac are missing on purpose: they are never text colors.
const TEXT_PAIRS: { text: Token; on: Token[] }[] = [
  {
    text: "ink",
    on: [
      "bg",
      "surface",
      "surface-inset",
      "mustard",
      "lilac",
      "mustard-tint",
      "lilac-tint",
      "brand-tint",
      "success-tint",
      "danger-tint",
    ],
  },
  { text: "ink-muted", on: ["bg", "surface", "surface-inset"] },
  { text: "ink-subtle", on: ["surface"] }, // too faint anywhere else
  // The primary button, and the send button of Ask Jambo.
  { text: "surface", on: ["ink", "brand", "brand-ink"] },
  { text: "brand", on: ["bg", "surface", "surface-inset"] },
  { text: "brand-ink", on: ["brand-tint"] },
  { text: "mustard-ink", on: ["mustard-tint"] },
  { text: "lilac-ink", on: ["lilac-tint"] },
  { text: "success-ink", on: ["success-tint"] },
  { text: "danger-ink", on: ["danger-tint"] },
  { text: "success", on: ["surface"] },
  { text: "danger", on: ["surface", "danger-tint"] },
];

const MIN_TEXT_CONTRAST = 4.5;
const MIN_BORDER_CONTRAST = 3; // WCAG minimum for things that are not text

const tokens = readRootTokens();

/** Reads the hex colors written in the ":root" block of globals.css. */
function readRootTokens(): Map<string, string> {
  const css = readFileSync(new URL("./globals.css", import.meta.url), "utf8");
  const withoutComments = css.replace(/\/\*[\s\S]*?\*\//g, "");
  const root = /:root\s*\{([^}]*)\}/.exec(withoutComments)?.[1];
  if (!root) throw new Error("No :root block found in globals.css");

  const found = new Map<string, string>();
  for (const [, name, hex] of root.matchAll(
    /--([\w-]+):\s*(#[0-9a-f]{6})\s*;/gi,
  )) {
    found.set(name, hex.toUpperCase());
  }
  return found;
}

/** WCAG relative luminance: 0 for black, 1 for white. */
function luminance(hex: string): number {
  const [r, g, b] = [1, 3, 5].map((start) => {
    const channel = parseInt(hex.slice(start, start + 2), 16) / 255;
    return channel <= 0.04045
      ? channel / 12.92
      : ((channel + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrastRatio(hexA: string, hexB: string): number {
  const a = luminance(hexA);
  const b = luminance(hexB);
  return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
}

/** Contrast between two tokens, using the values in globals.css. */
function contrast(a: Token, b: Token): number {
  const hexA = tokens.get(a);
  const hexB = tokens.get(b);
  if (!hexA || !hexB) throw new Error(`Missing token --${hexA ? b : a}`);
  return contrastRatio(hexA, hexB);
}

test("the contrast formula gives the known WCAG values", () => {
  expect(contrastRatio("#000000", "#FFFFFF")).toBeCloseTo(21, 5);
  expect(contrastRatio("#777777", "#FFFFFF")).toBeCloseTo(4.48, 2);
});

describe("tokens match docs/02-design-system.md", () => {
  test.each(Object.entries(DESIGN_TOKENS))("--%s is %s", (name, hex) => {
    expect(tokens.get(name)).toBe(hex);
  });
});

describe("text is readable on every background it is allowed on", () => {
  const pairs = TEXT_PAIRS.flatMap(({ text, on }) =>
    on.map((background) => [text, background] as const),
  );

  test.each(pairs)("%s on %s is at least 4.5 to 1", (text, background) => {
    expect(contrast(text, background)).toBeGreaterThanOrEqual(
      MIN_TEXT_CONTRAST,
    );
  });
});

describe("input borders are visible", () => {
  test.each(["surface", "bg"] as const)(
    "border-strong on %s is at least 3 to 1",
    (background) => {
      expect(contrast("border-strong", background)).toBeGreaterThanOrEqual(
        MIN_BORDER_CONTRAST,
      );
    },
  );
});

describe("mustard and lilac are fills only", () => {
  test.each(["mustard", "lilac"] as const)(
    "%s is too faint to be text",
    (fill) => {
      expect(contrast(fill, "bg")).toBeLessThan(MIN_TEXT_CONTRAST);
      expect(TEXT_PAIRS.map((pair) => pair.text)).not.toContain(fill);
    },
  );
});
