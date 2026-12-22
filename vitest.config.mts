import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react()],
  // Reads the "@/*" alias from tsconfig.json.
  resolve: { tsconfigPaths: true },
  test: {
    // Component tests opt in to a browser-like environment by starting the
    // file with "// @vitest-environment jsdom".
    environment: "node",
    include: ["src/**/*.test.{ts,tsx}"],
    exclude: ["tests/e2e/**"],
  },
});
