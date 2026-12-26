---
paths:
  - "src/**/*.{ts,tsx,css}"
---

# Frontend rules

- Read `docs/02-design-system.md` before building or restyling a screen. The reference images in `docs/design/` show the intended look. They are AI-generated mock-ups, so copy the layout and feel, not their typos or odd numbers.
- Default to Server Components. Add `"use client"` only where a component needs state, effects or browser APIs, and keep those components small.
- Data reads happen in Server Components through `src/lib/supabase/server.ts`. Data changes happen in Server Actions in the feature's `actions.ts`, each validated with zod and each returning a typed result (`{ ok: true, ... }` or `{ ok: false, error }`).
- Format money with `formatMoney(cents, currency)` and times with the helpers in `src/lib/time/`, which take the store's time zone. Never call `new Date().toLocaleString()` in a component.
- Every list, card and page has a loading state, an empty state and an error state. Write the empty state so it tells the owner what to do next.
- Numbers in tables and KPI cards use tabular figures (`tabular-nums`).
- Charts need a text alternative: an `aria-label` that states the main point, and the key number shown as text near the chart.
- Use the tokens from `src/app/globals.css`. If a design needs a color that is not a token, stop and ask.
- Keep components under about 200 lines. Split by responsibility, not by line count alone.
- Write a Vitest test for every function in `src/lib/domain/`, and a Playwright test for each acceptance criterion marked "e2e" in the phase spec.
- Import `cn` from `@/lib/utils`, never from `"cn"`. Ours knows the Jambo class names. The stock one treats `text-body` as a color and silently drops it next to `text-ink`. `shadcn add` writes the `"cn"` import, so change it in every new component. When you add a text size, radius or shadow to `globals.css`, add its name to the list in `src/lib/utils.ts` too.
- shadcn is on Base UI, not Radix. There is no `asChild`: use `render={<Button />}`. After `shadcn add`, restyle the new file to the Jambo tokens.
- The text-size classes (`text-greeting`, `text-kpi`, `text-title`, `text-body`, `text-small`, `text-label`, `text-chip`, `text-caption`) each set size, line height and weight. A `font-*` class on the same element overrides the weight.
- The focus ring is one global `:focus-visible` rule in `globals.css`. Never put `outline-none` on anything a person can click or type in, and remove shadcn's `focus-visible:ring-*` classes from new components.
- Only use the text and background pairs listed in `src/app/globals.test.ts`. `--ink-subtle` is for `--surface` only. Do not fade text with opacity (for example `text-ink/60`), because that makes a pair the contrast test cannot see. If a design needs a new pair, add it to the test.
- `/dev/components` (development only) shows every primitive. Add new primitives and variants to it.
- Every Server Action starts with `supabase.auth.getClaims()` and returns a typed error when nobody is signed in. The proxy does not stop forms.
- A component that reads cookies, the database or the clock sits inside `<Suspense>`, with a placeholder the same size as what replaces it. Never `await` in `src/app/(app)/layout.tsx`.
- In browser tests, never sign out with the shared saved session (`tests/e2e/.auth/owner.json`): every other test uses it. A test that signs in or out makes its own session with `signInAsDemoOwner(page)` from `tests/e2e/helpers.ts`, starting from an empty storage state. Take screenshots only after the page has loaded fully: Playwright hides the text cursor with an inline style, which React reports as a hydration error if it lands first.
- A link styled as a button needs `className={cn(buttonVariants({ variant }))}`. Without `cn` around it, the secondary button loses its border.
- A button that is switched off for a reason uses `ExplainedButton` (`aria-disabled` plus a popover on hover, focus and tap), not the `disabled` attribute: a disabled button cannot be focused, so a keyboard or touch user would never learn why. In Playwright it needs `click({ force: true })`.
- New Select, Textarea, Field, FormError, SwatchPicker, Notice and InfoPopover primitives exist in `src/components/ui/`. Look there before making another.
- Give dnd-kit's `DndContext` a stable `id` from React's `useId`, or its screen-reader ids differ between server and browser and React reports a hydration error.
- The Schedule page renders a print-only table (`print-week.tsx`) that is hidden on screen. jsdom ignores CSS, so a component test of the board sees its text twice: query inside the grid, or expect two matches.
- A Server Action's answer can get lost on the way back. Let the browser choose the id of a new row (as shifts and time off do), so a second press cannot save it twice, and never show "saved" before the answer.
- `shadcn add` can change `package.json`. Use `pnpm dlx shadcn@latest add <name> --view` to read the file first, and copy in only the parts we use.
