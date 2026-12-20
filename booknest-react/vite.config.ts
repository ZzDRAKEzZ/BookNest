import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv } from "vite";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  if (
    mode === "development" &&
    (!env.API_TARGET || !env.DEV_HOST || !Number(env.DEV_PORT))
  )
    throw new Error("Заполните .env.local по .env.example");
  return {
    plugins: [react()],
    server: {
      host: env.DEV_HOST,
      port: Number(env.DEV_PORT),
      strictPort: true,
      proxy: {
        "^/(api|auth|loans|health)(/|$)": {
          target: env.API_TARGET,
          changeOrigin: true,
        },
      },
    },
  };
});
