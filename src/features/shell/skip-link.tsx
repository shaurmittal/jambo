/**
 * Lets keyboard users jump past the navigation. It is the first thing Tab
 * reaches, and it stays out of sight until then.
 */
export function SkipLink() {
  return (
    <a
      href="#main"
      className="sr-only rounded-control bg-surface text-body font-medium text-ink shadow-popover focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-50 focus:px-4 focus:py-2 print:hidden"
    >
      Skip to content
    </a>
  );
}
