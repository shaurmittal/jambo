import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // This repo keeps its agent instructions in CLAUDE.md, so stop `next dev`
  // (and its upgrade reminders) from generating an AGENTS.md.
  agentRules: false,
  experimental: { agentUpgrade: false },
  cacheComponents: true,
  partialPrefetching: true,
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
