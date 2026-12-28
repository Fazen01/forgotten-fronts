// Draws the plan of the hedge country from src/maps/bocageplan.ts: node tools/map/bocage_plan.mjs out.svg
import { writeFileSync } from 'node:fs';
import * as P from '../../src/maps/bocageplan.ts';
const K = 3.2, X = (x) => ((x + 222) * K).toFixed(1), Z = (z) => ((z + 160) * K).toFixed(1), path = (l) => l.map(([x, z], i) => (i ? 'L' : 'M') + X(x) + ' ' + Z(z)).join(''), o = [];
const line = (l, c, w, more = '') => o.push(`<path d="${path(l)}" fill="none" stroke="${c}" stroke-width="${(w * K).toFixed(1)}" ${more}/>`), text = (x, z, s, size = 12, c = '#222', more = '') => o.push(`<text x="${X(x)}" y="${Z(z)}" font-size="${size}" fill="${c}" text-anchor="middle" ${more}>${s}</text>`);
line(P.smooth(P.BROOK), '#7fa9bf', 5); line(P.ROUTE, '#d9d2bd', 17); line(P.ROUTE, '#a9a28e', 6);
for (const l of P.LANES) line(P.smooth(l.pts), '#b08d57', 3.6);
const walls = P.walls ? P.walls() : [...P.WALLS.map((w) => ({ pts: P.smooth(w.pts), rim: w.rim }))]; for (const w of walls) { let run = []; const end = () => { if (run.length > 1) line(run, w.rim ? '#8a9a76' : '#3d5a2a', 2.2); run = []; }; w.pts.forEach((p, i) => (w.at[i] >= 0 ? end() : run.push(p))); end(); }
const C = { gate: '#e8dcae', gap: '#c9803e', breach: '#c9803e', window: '#e34f3c', stile: '#9ad4ff' }; for (const [x, z, k] of P.HOLES) o.push(`<circle cx="${X(x)}" cy="${Z(z)}" r="${k === 'gate' ? 6 : k === 'gap' ? 5.5 : 4}" fill="${C[k]}" stroke="#222"/>`);
for (const [x0, z0, x1, z1, c, name] of P.MASSES ?? []) { o.push(`<rect x="${X(Math.min(x0, x1))}" y="${Z(Math.min(z0, z1))}" width="${Math.abs(x1 - x0) * K}" height="${Math.abs(z1 - z0) * K}" fill="${c ?? '#a8564a'}" stroke="#222"/>`); if (name) text((x0 + x1) / 2, (z0 + z1) / 2 + 1, name, 9, '#fff'); }
for (const f of P.FLAGS) { o.push(`<circle cx="${X(f.x)}" cy="${Z(f.z)}" r="${15 * K}" fill="none" stroke="#c22" stroke-width="1.5" stroke-dasharray="5 4"/><circle cx="${X(f.x)}" cy="${Z(f.z)}" r="6" fill="${f.side === 'us' ? '#3a6fd0' : f.side === 'de' ? '#444' : '#fff'}" stroke="#111" stroke-width="2"/>`); text(f.x, f.z - 6, f.name, 14, '#111', 'font-weight="bold" stroke="#f3efe0" stroke-width="3" paint-order="stroke"'); }
for (const [k, b] of Object.entries(P.BASES)) { o.push(`<rect x="${+X(b.x) - 22}" y="${+Z(b.z) - 14}" width="44" height="28" fill="${k === 'us' ? '#3a6fd0' : '#444'}"/>`); text(b.x, b.z + 1.5, k.toUpperCase(), 14, '#fff'); }
for (const [x, z, s] of P.NAMES ?? []) text(x, z, s, 11, '#445', 'font-style="italic"');
for (let x = -200; x <= 200; x += 50) text(x, -154, x, 10, '#777'); for (let z = -150; z <= 150; z += 50) text(-216, z, z, 10, '#777'); o.push(`<path d="M${X(-150)} ${Z(156)}h${50 * K}" stroke="#222" stroke-width="3"/>`); text(-125, 154, '50 m', 11);
writeFileSync(process.argv[2], `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${444 * K} ${320 * K}" font-family="Georgia, serif"><rect width="100%" height="100%" fill="#dfe3c4"/>${o.join('\n')}</svg>`);
