import { resolve } from 'node:path';
const here = import.meta.dirname, root = resolve(here, '../../..').replaceAll('\\', '/');
export default { root, configFile: false, publicDir: false, logLevel: 'warn', resolve: { alias: { '@': root + '/src' } }, ssr: { noExternal: true, target: 'node' }, build: { ssr: true, outDir: resolve(here, 'out'), emptyOutDir: false, minify: false, target: 'node22', rollupOptions: { input: Object.fromEntries(['sim','dump','prep','sight', 'load'].map((n) => [n, resolve(here, n + '.ts')])), output: { entryFileNames: '[name].mjs', format: 'es' } } } };
