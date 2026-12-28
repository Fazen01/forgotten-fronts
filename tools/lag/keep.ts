import { appendFileSync, existsSync, mkdirSync, statSync } from 'node:fs';
import type { IncomingMessage, ServerResponse } from 'node:http';
/** One file for every time a map is played, named by the game (src/ui/LagLog.ts). Anything else is refused. */
export const fileOf = (url: string) => /^\/lag\?file=(\d{4}-\d\d-\d\d_\d\d-\d\d-\d\d_[a-z0-9]{2,20}\.jsonl)$/.exec(url)?.[1] ?? null;
/** Only the game's own page on this computer may write: no other computer and no other web page that happens to be open. */
export const mayWrite = (host = '', origin = '', site = '') => /^(localhost|127\.0\.0\.1|\[::1\]):\d+$/.test(host) && (origin ? origin === `http://${host}` : site === 'same-origin'); // a browser that leaves out where a page comes from says at least that it is the same place
const MOST = 2e6, ONCE = 1e6;
/** Writes what the game notes about slow moments into a folder. */
export const keepLag = (dir = 'lag') => {
  const take = (q: IncomingMessage, r: ServerResponse, next: () => void) => {
    if (q.method !== 'POST' || !q.url?.startsWith('/lag?')) return next(); const file = fileOf(q.url), done = (n: number) => { r.statusCode = n; r.end(); }; if (!file || !mayWrite(q.headers.host, q.headers.origin, String(q.headers['sec-fetch-site'] ?? ''))) return done(403);
    const parts: Buffer[] = []; let size = 0; q.on('data', (b: Buffer) => { if ((size += b.length) <= ONCE) parts.push(b); }); q.on('error', () => done(400)); q.on('end', () => { if (size > ONCE) return done(413); try { const p = `${dir}/${file}`; mkdirSync(dir, { recursive: true }); if (!existsSync(p) || statSync(p).size + size < MOST) appendFileSync(p, Buffer.concat(parts)); done(204); } catch { done(500); } });
  };
  type Server = { middlewares: { use(f: typeof take): unknown } }; const on = (s: Server) => { s.middlewares.use(take); }; return { name: 'keep-lag', configureServer: on, configurePreviewServer: on };
};
