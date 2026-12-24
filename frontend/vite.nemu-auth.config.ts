import { defineConfig } from "vite";

export default defineConfig({
  build: {
    outDir: "public/nemu-original/auth-runtime",
    emptyOutDir: true,
    copyPublicDir: false,
    lib: {
      entry: "src/services/nemuAuth.ts",
      formats: ["es"],
      fileName: () => "auth.js",
    },
  },
});
