import { expect, test } from 'vitest';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync, writeFileSync } from 'node:fs';
import { FILE } from './denchecks';
import { cityWorld } from './townworld';
import { wallDen } from './castle';
import { Agent } from '../src/ai/Agent';
import { Dens, denKey, spotKey } from '../src/battle/Dens';
import { NavGrid } from '../src/nav/NavGrid';
const DT = 1 / 60, env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env, home = cityWorld(['talo_a', 'talo_b', 'talo_c', 'talo_d', 'talo_e', 'talo_g', 'talo_h', 'talo_k']);
/** WRITE=1 works out the places on the walls again, after the castle has changed. */
if (env.WRITE) test('work out the places on the castle walls', async () => { const { ph, placed } = await home, table = JSON.parse(readFileSync(FILE, 'utf8')); for (const k of Object.keys(table)) if (k.startsWith('muuriporras@')) delete table[k]; for (const p of placed) if (p.n === 'muuriporras') table[spotKey(p.s)] = wallDen(ph, p.s); writeFileSync(FILE, `{\n${Object.entries(table).map(([k, v]) => `${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n')}\n}\n`); }, 60000);
test('bots climb the castle: up to every place on the walls, in the hall and in the keep, and down again', async () => {
  const { ph, placed, d, hf } = await home, dens = new Dens(d.structures, ph), table = JSON.parse(readFileSync(FILE, 'utf8')), nav = new NavGrid(hf, 0.75), bad: string[] = []; nav.build(ph, 40); nav.budgetMs = 50; const mine = dens.all.filter((q) => /^(muuriporras|linnanhalli|linnantorni)/.test(q.s.def.name)); expect(mine.length, 'dens in the castle').toBe(5); for (const p of placed) if (p.n === 'linnanhalli') expect(table[denKey(p.s)]).toBeTruthy();
  const from = nav.point(nav.nearest({ x: -80, y: 4.2, z: -17 }, 5)), l = mine.flatMap((q) => q.nests.map((n) => ({ n, q, a: new Agent(ph, nav, from, 1), back: false, t: 0, done: false }))); expect(l.length).toBeGreaterThan(20);
  l.forEach((k) => { k.a.body.teleport(nav.point(nav.nearest({ x: from.x - (l.indexOf(k) % 6) * 1.1, y: 4.2, z: from.z - Math.floor(l.indexOf(k) / 6) * 1.1 + 2 }, 5))); k.a.visit(k.n); });
  for (let i = 0; i < 75 * 60 && l.some((k) => !k.done); i++) { nav.fixed(DT); for (const k of l) { if (k.done) continue; k.a.step(DT, []); const p = k.a.body.pos; if (!k.back && k.a.arrived) { if (Math.hypot(p.x - k.n.pos.x, p.z - k.n.pos.z) > 0.4 || Math.abs(p.y - k.n.pos.y) > 0.4) { bad.push(`up: ${k.q.s.def.name} ${k.n.pos.x.toFixed(1)}, ${k.n.pos.y.toFixed(1)}, ${k.n.pos.z.toFixed(1)} but stands at ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)}`); k.done = true; continue; } k.back = true; k.a.moveTo(from); } else if (k.back && k.a.arrived) k.done = true; else if (k.a.failed) { bad.push(`${k.back ? 'down' : 'up'}: gave up on ${k.q.s.def.name} ${k.n.pos.x.toFixed(1)}, ${k.n.pos.z.toFixed(1)} at ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)}`); k.done = true; } } ph.fixed(DT); }
  for (const k of l) if (!k.done) { const p = k.a.body.pos; bad.push(`${k.back ? 'down' : 'up'}: ${k.q.s.def.name} ${k.n.pos.x.toFixed(1)}, ${k.n.pos.z.toFixed(1)} not there yet, at ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)}`); } expect(bad).toEqual([]);
}, 90000);
