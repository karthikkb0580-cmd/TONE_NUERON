import { defineConfig, loadEnv } from "vite";
import { resolve } from "node:path";

export default defineConfig(({ mode }) => {
    const env = loadEnv(mode, process.cwd(), "VITE_");

    const apiUrl = env.VITE_API_BASE_URL?.trim();

    if (!apiUrl) {
        throw new Error("VITE_API_BASE_URL is missing.");
    }

    const parsed = new URL(apiUrl);

    if (!["http:", "https:"].includes(parsed.protocol)) {
        throw new Error("Invalid API URL.");
    }

    console.log("NEMU authentication API:", apiUrl);

    return {
        define: {
            "import.meta.env.VITE_API_BASE_URL": JSON.stringify(apiUrl)
        },
        build: {
            lib: {
                entry: resolve(process.cwd(), "src/services/nemuAuth.ts"),
                formats: ["es"],
                fileName: () => "auth.js"
            },
            outDir: "public/nemu-original/auth-runtime",
            emptyOutDir: true,
            copyPublicDir: false
        }
    };
});
