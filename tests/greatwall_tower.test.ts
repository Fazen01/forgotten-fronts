import { expect, test } from 'vitest';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync, writeFileSync } from 'node:fs';
import { FILE } from './denchecks';
import { wallWorld } from './wallworld';
import { Agent } from '../src/ai/Agent';
import { Dens, spotKey, type DenDef } from '../src/battle/Dens';
import { TOWER_AT } from '../src/maps/greatwall';
import { TOWER_HATCH, TOWER_Y, decks, fromTower } from '../src/maps/rampart';
import { NavGrid } from '../src/nav/NavGrid';
import type { Structure } from '../src/physics/Destruction';
const DT = 1 / 60, env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env, home = wallWorld();
/** From the room of a tower up its ladder to the gaps between the battlements: written by hand, because a tower is no house. u along the Wall away from the gate, v towards home. */
function towerDen(s: Structure): DenDef {
  const q = Math.sign(s.at.x * TOWER_AT.x), r = (v: number) => Math.round(v * 100) / 100, at = (u: number, v: number, y: number) => { const [x, z] = fromTower(u, v), p = s.toLocal({ x: x * q, y, z: z * q }); return [r(p.x), r(p.y), r(p.z)] as [number, number, number]; }, up = TOWER_Y.roof + 0.45, K = TOWER_HATCH, nodes: DenDef['nodes'] = [], nests: DenDef['nests'] = [], add = (u: number, v: number, y: number, from: number, lad = 0) => { nodes.push([...at(u, v, y), from, lad]); return nodes.length - 1; };
  const foot = add(K.foot + 0.45, K.v, TOWER_Y.room, -1), top = add(1.45, K.v, up, foot, 1), west = add(-3.2, -2.4, up, top), back = add(-3.2, 1.2, up, west), east = add(2.2, -0.6, up, top), far = add(2.6, 3.3, up, east), side = add(-1.1, 3.7, up, far);
  const nest = (u: number, v: number, du: number, dv: number, from: number) => { const n = add(u, v, up, from), a = nodes[n], [x, , z] = at(u + du, v + dv, up); nests.push({ n, a: r((((Math.atan2(z - a[2], x - a[0]) * 180) / Math.PI + 360) % 360)), w: 3, low: true }); };
  nest(-3.34, -4.72, 0, -1, west); nest(1.11, -4.72, 0, -1, top); nest(-4.72, -1.11, -1, 0, west); nest(-4.72, 3.34, -1, 0, back); nest(4.72, 1.11, 1, 0, east); nest(4.72, 3.34, 1, 0, far); nest(1.11, 4.72, 0, 1, far); nest(-1.11, 4.72, 0, 1, side); return { nodes, nests };
}
/** WRITE=1 writes the places on the towers again, after the towers have changed. */
if (env.WRITE) test('write down the places on the towers', async () => { const { placed } = await home, table = JSON.parse(readFileSync(FILE, 'utf8')); for (const k of Object.keys(table)) if (k.startsWith('tornitikas@')) delete table[k]; for (const p of placed) if (p.n === 'tornitikas') table[spotKey(p.s)] = towerDen(p.s); writeFileSync(FILE, `{\n${Object.entries(table).map(([k, v]) => `${JSON.stringify(k)}: ${JSON.stringify(v)}`).join(',\n')}\n}\n`); }, 60000);
test('bots climb the ladders of the towers to every gap on the roof, and down again', async () => {
  const { ph, d, hf } = await home, dens = new Dens(d.structures, ph), nav = new NavGrid(hf, 0.75, decks), bad: string[] = []; nav.build(ph, 40); nav.budgetMs = 50; const mine = dens.all.filter((q) => q.s.def.name === 'tornitikas'); expect(mine.length).toBe(2);
  const l = mine.flatMap((q) => q.nests.map((n) => { const k = Math.sign(q.s.at.x * TOWER_AT.x), [x, z] = fromTower(-3.4, 0.2), from = { x: x * k, y: TOWER_Y.room, z: z * k }; return { n, q, from, a: new Agent(ph, nav, from, 1), back: false, done: false, t: 0 }; })); expect(l.length).toBe(16);
  l.forEach((k) => k.a.visit(k.n)); for (let i = 0; i < 60 * 60 && l.some((k) => !k.done); i++) { nav.fixed(DT); for (const k of l) { if (k.done) continue; k.a.step(DT, []); const p = k.a.body.pos, s = `${k.n.pos.x.toFixed(1)}, ${k.n.pos.y.toFixed(1)}, ${k.n.pos.z.toFixed(1)}`, me = `${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)}`; if (!k.back && k.a.arrived) { if (Math.hypot(p.x - k.n.pos.x, p.z - k.n.pos.z) > 0.4 || Math.abs(p.y - k.n.pos.y) > 0.4) { bad.push(`up: ${s} but stands at ${me}`); k.done = true; continue; } const e = { x: p.x, y: p.y + 1.64, z: p.z }; if (!ph.clear(e, { x: e.x + k.n.out.x * 14, y: e.y - 1.2, z: e.z + k.n.out.z * 14 })) bad.push(`sees nothing: ${s}`); k.back = true; k.a.moveTo(k.from); } else if (k.back && k.a.arrived) k.done = true; else if (k.a.failed) { bad.push(`${k.back ? 'down' : 'up'}: gave up on ${s} at ${me}`); k.done = true; } } ph.fixed(DT); }
  for (const k of l) if (!k.done) { const p = k.a.body.pos; bad.push(`${k.back ? 'down' : 'up'}: ${k.n.pos.x.toFixed(1)}, ${k.n.pos.z.toFixed(1)} not there yet, at ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, ${p.z.toFixed(1)}`); } expect(bad).toEqual([]);
}, 90000);
test('whoever is called away just as he comes off the ladder finds the way down again', async () => {
  const { ph, d, hf } = await home, dens = new Dens(d.structures, ph), nav = new NavGrid(hf, 0.75, decks); nav.build(ph, 40); nav.budgetMs = 50; const q = dens.all.find((k) => k.s.def.name === 'tornitikas')!, k = Math.sign(q.s.at.x * TOWER_AT.x), [x, z] = fromTower(-3.4, 0.2), from = { x: x * k, y: TOWER_Y.room, z: z * k };
  const men = [0, 0.05, 0.15, 0.3, 0.6, 1.2].map((wait, i) => ({ a: new Agent(ph, nav, from, i), wait, t: 0, up: -1, over: false })); men.forEach((m, i) => { m.a.visit(q.nests[(i * 3) % 8]); });
  for (let i = 0; i < 60 * 50 && men.some((m) => !m.over); i++) { nav.fixed(DT); for (const m of men) { if (m.over) continue; m.a.step(DT, []); if (m.up < 0 && m.a.body.grounded && m.a.body.pos.y > TOWER_Y.roof) m.up = i * DT; if (m.up >= 0 && !m.t && i * DT > m.up + m.wait) { m.t = 1; m.a.moveTo(from); } if (m.t && m.a.arrived) m.over = true; } ph.fixed(DT); }
  expect(men.map((m) => [m.over, Math.abs(m.a.body.pos.y - TOWER_Y.room) < 0.4])).toEqual(men.map(() => [true, true]));
}, 90000);
