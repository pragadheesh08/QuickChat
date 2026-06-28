import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
        rewrite: (path) => {
          let actual_path = path.replace(/api\//, "");
          const segments = actual_path.split("/")
          const routes = new Set(["auth", "notify", "chat"]);

          if (segments[1] == 'v1' && routes.has(segments[2])) {
            return actual_path;
          }
          return "/notfound";
        },
        ws: true,
      }
    }
  }
})
