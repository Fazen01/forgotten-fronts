import { defineConfig } from 'vite';
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';
import { keepLag } from './tools/lag/keep.ts';
/** Models shrink to a third when gzipped, and GitHub Pages does not do that by itself for this file type. The game unpacks them. */
const packModels = { name: 'pack-models', apply: 'build' as const, closeBundle() { const d = 'dist/assets/models/'; for (const f of readdirSync(d)) if (f.endsWith('.ffm')) { const b = readFileSync(d + f); if (b[0] !== 0x1f || b[1] !== 0x8b) writeFileSync(d + f, gzipSync(b, { level: 9 })); } } };
// Relative base: the build works from any folder, including a GitHub Pages project site.
export default defineConfig({
  base: './',
  plugins: [packModels, keepLag()],
  server: { port: 5188, strictPort: true, headers: { 'Document-Policy': 'js-profiling' } }, // lets tools/look/speed.js see where the time goes
  build: { target: 'es2022', chunkSizeWarningLimit: 4000 },
});
