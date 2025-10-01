import path from "path";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// https://vitejs.dev/config/
export default defineConfig({
    plugins: [react()],
    build: {
        outDir: "../backend/static",
        emptyOutDir: true,
        sourcemap: true
    },
    resolve: {
        preserveSymlinks: true,
        alias: {
            "@": path.resolve(__dirname, "./src")
        }
    },
    server: {
        port: 5173,
        proxy: {
            "/realtime": {
                target: "ws://localhost:8765",
                ws: true,
                rewriteWsOrigin: true
            },
            "/make-call": {
                target: "http://localhost:8765",
                changeOrigin: true,
                secure: false,
                configure: (proxy, options) => {
                    proxy.on("error", (err, req, res) => {
                        console.log("proxy error", err);
                    });
                    proxy.on("proxyReq", (proxyReq, req, res) => {
                        console.log("Sending Request to the Target:", req.method, req.url);
                    });
                    proxy.on("proxyRes", (proxyRes, req, res) => {
                        console.log("Received Response from the Target:", proxyRes.statusCode, req.url);
                    });
                }
            },
            "/outgoing-call": {
                target: "http://localhost:8765",
                changeOrigin: true
            },
            "/recording-status": {
                target: "http://localhost:8765",
                changeOrigin: true
            },
            "/send-sms": {
                target: "http://localhost:8765",
                changeOrigin: true
            },
            "/appointments": {
                target: "http://localhost:8765",
                changeOrigin: true
            },
            "/coaches": {
                target: "http://localhost:8765",
                changeOrigin: true
            }
        }
    }
});
