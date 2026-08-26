import path from "node:path";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { "@": path.resolve(__dirname, "./src") },
  },
  server: {
    // Konteyner ICINDE her zaman 5173. Host portu docker-compose eslemesinden
    // gelir (.env -> WEB_PORT). Burada WEB_PORT okunursa vite baska bir portu
    // dinler, esleme 5173'e bakar ve hicbir sey yanit vermez.
    port: 5173,
    host: true,
  },
});
