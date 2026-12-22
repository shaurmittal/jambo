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
