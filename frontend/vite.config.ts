import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Custom-domain deployments use the domain root. A repository subpath can be
// supplied explicitly when building for GitHub Pages or another subpath host.
export default defineConfig({
  base: process.env.VITE_BASE_PATH || "/",
  plugins: [react()],
  server: { port: 5173 },
});
