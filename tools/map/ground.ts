import { warWorld } from '../../tests/warworld';
import { Ground } from '../../src/nav/Ground';
// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
/** What the soldiers know of the ground, as a picture and in numbers: MAP=kholm OUT=file.json (see ground.py) */
const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
const w = await warWorld(4, 1, false, {}, (env.MAP ?? 'kholm') as 'kholm'), g = new Ground(w.ph, w.nav, () => w.leaves), t0 = performance.now(); let worst = 0; for (let more = true; more; ) { const t = performance.now(); more = g.work(1.5); worst = Math.max(worst, performance.now() - t); }
const ms = performance.now() - t0; let wide = 0, land = 0; for (let i = 0; i < g.n * g.n; i++) { const k = w.nav.index(g.x(i), g.z(i)); if (w.nav.cost[k]) { land++; wide += g.open[i]; } }
let t = performance.now(), k = 0; for (let i = 0; i < 2000; i++) { const p = w.war.battle.points[i % w.war.battle.points.length]; g.view({ x: p.x + (i % 47) * 1.7 - 40, y: w.hf.height(p.x, p.z), z: p.z + (i % 31) * 2.3 - 35 }); k++; } const each = (performance.now() - t) / k;
console.log(env.MAP, 'squares', g.n, 'x', g.n, 'learned in', ms.toFixed(0), 'ms, longest piece', worst.toFixed(1), 'ms; mean openness', (wide / land).toFixed(0), '; one view', (each * 1000).toFixed(0), 'us');
if (env.OUT) writeFileSync(env.OUT, JSON.stringify({ n: g.n, cell: g.cell, open: [...g.open], bare: [...g.bare], roof: [...g.roof], veil: [...g.veil], tall: [...g.top].map((h, i) => +(h - g.floor[i]).toFixed(1)), walk: [...g.open].map((_, i) => (w.nav.cost[w.nav.index(g.x(i), g.z(i))] ? 1 : 0)), points: w.war.battle.points.map((p) => [p.x, p.z, p.r, p.name]) }));
