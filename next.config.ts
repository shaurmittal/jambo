import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // This repo keeps its agent instructions in CLAUDE.md, so stop `next dev`
  // (and its upgrade reminders) from generating an AGENTS.md.
  agentRules: false,
  experimental: { agentUpgrade: false },
  cacheComponents: true,
  partialPrefetching: true,
  // The landing page arrives in M8. Until then, "/" opens the app. This is a
  // temporary redirect, so browsers do not remember it once "/" is a page.
  async redirects() {
    return [{ source: "/", destination: "/today", permanent: false }];
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
