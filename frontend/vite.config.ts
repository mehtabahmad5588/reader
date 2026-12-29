import { fileURLToPath, URL } from "node:url";

import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) },
  },
  server: {
    port: 5173,
    // In development the browser talks to Vite, and Vite forwards /api to the Spring Boot backend.
    proxy: {
      "/api": { target: "http://localhost:8080", changeOrigin: true },
    },
  },
});