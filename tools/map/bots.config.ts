import { defineConfig } from 'vite';
/** Packs bots.ts into one file that Node starts in a moment. */
export default defineConfig({ publicDir: false, build: { target: 'es2022', minify: false, chunkSizeWarningLimit: 9000 } });
