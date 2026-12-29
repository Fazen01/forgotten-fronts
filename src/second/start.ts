import { Second, type Port, type Scene } from './Second';
/** How many logical cores this computer has, as far as the browser says. */
export const cores = () => (typeof navigator === 'undefined' ? 0 : navigator.hardwareConcurrency || 0);
/** The other core of the browser, or null where there is none to be had. */
function line(): Port | null {
  try { const w = new Worker(new URL('./worker.ts', import.meta.url), { type: 'module', name: 'second' }); return { post: (m, own) => w.postMessage(m, own), hear: (take, broke) => { w.onmessage = (e) => take(e.data); w.onerror = (e) => { e.preventDefault(); broke(e.message || 'it did not start'); }; w.onmessageerror = () => broke('a message was lost'); }, stop: () => w.terminate() }; } catch { return null; }
}
/** Let the second core come in. Null = this browser has none for us, and everything stays as it is. */
export function second(s: Scene): Second | null { const p = line(); if (!p) return null; const o = new Second(p, s); return o.state === 'gone' ? null : o; }
