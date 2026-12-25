import { expect, test } from 'vitest';
import { cityWorld } from './townworld';
import { greenModels } from './models';
import { Agent } from '../src/ai/Agent';
import { NavGrid } from '../src/nav/NavGrid';
import { closeHouses } from '../src/nav/closed';
import { EDGE } from '../src/maps/viipuri';
const DT = 1 / 60;
/** From every room on the ground floor of every house in Viipuri out to the nearest streets, and back in. */
test('bots get in and out of every house where it stands in the city', async () => {
  const { ph, hf, d, placed } = await cityWorld(['talo_a', 'talo_c', 'talo_d', 'talo_e']), nav = new NavGrid(hf, 0.75), l: { a: Agent; done: boolean; what: string; lost: number }[] = []; closeHouses(nav, d.structures); nav.build(ph, 40); nav.budgetMs = 50; const at = (x: number, y: number, z: number, r: number) => { const i = nav.nearest({ x, y, z }, r); return i < 0 ? null : nav.point(i); };
  for (const p of placed) { const lamps = greenModels.get(p.n)!.marks.lamp; if (!lamps?.length || /^(talo_|lyhty|linnan|kellotorni|pyoreatorni)/.test(p.n) || p.x < EDGE[0] || p.x > EDGE[2]) continue; const R = p.s.radius + 3; for (const [lx, ly, lz] of lamps) { if (ly > 3.8) continue; const w = p.s.toWorld({ x: lx, y: 0, z: lz }), room = at(w.x, w.y, w.z, 2); if (!room) continue; for (const g of [0, 1, 2, 3]) { const out = at(p.x + Math.cos(g * 1.5708) * R, hf.height(p.x, p.z), p.z + Math.sin(g * 1.5708) * R, 5), way = out && nav.find(room, out); if (!out || !way?.length || Math.hypot(way[way.length - 1].x - out.x, way[way.length - 1].z - out.z) > 1) continue; const long = way.reduce((s, q, i) => s + (i ? Math.hypot(q.x - way[i - 1].x, q.z - way[i - 1].z) : 0), 0); if (long > 45) continue; for (const [a, b, n] of [[room, out, 'out of'], [out, room, 'into']] as const) { const m = new Agent(ph, nav, a, 1); m.moveTo(b); l.push({ a: m, done: false, lost: 0, what: `${n} ${p.n} (${p.x.toFixed(0)}, ${p.z.toFixed(0)}) lamp ${lx}, ${lz} side ${g}` }); } } } }
  expect(l.length).toBeGreaterThan(200); for (let t = 0; t < 40 * 60 && l.some((k) => !k.done); t++) { nav.fixed(DT); for (const k of l) if (!k.done) { k.a.step(DT, []); k.lost = Math.max(k.lost, k.a.lost); if (k.a.arrived) k.done = true; } ph.fixed(DT); }
  expect(l.filter((k) => !k.done).map((k) => `${k.what} at ${k.a.body.pos.x.toFixed(1)}, ${k.a.body.pos.z.toFixed(1)}`)).toEqual([]); expect(l.filter((k) => k.lost > 8).map((k) => k.what).length).toBeLessThan(l.length * 0.02);
}, 120000);

test('nothing stands in front of an outer door', async () => {
  const bad = new Set<string>(), { d, placed, hf } = await cityWorld(), named = new Map(placed.map((p) => [p.s, p]));
  for (const p of placed) { if (!greenModels.get(p.n)!.marks.lamp?.length || /^(talo_|lyhty)/.test(p.n)) continue; const w = p.s.pieces.filter((q) => q.def.kind === 'wall').map((q) => q.box), X = Math.max(...w.map((b) => b.max.x)), Z = Math.max(...w.map((b) => b.max.z)), X0 = Math.min(...w.map((b) => b.min.x)), Z0 = Math.min(...w.map((b) => b.min.z));
    for (const q of p.s.pieces) { if (q.def.kind !== 'door') continue; const b = q.box, cx = (b.min.x + b.max.x) / 2, cz = (b.min.z + b.max.z) / 2, e = [[X - cx, 1, 0], [cx - X0, -1, 0], [Z - cz, 0, 1], [cz - Z0, 0, -1]].sort((a, c) => a[0] - c[0])[0]; if (e[0] > 1.7) continue;
      for (const far of [0.7, 1.4]) { const at = p.s.toWorld({ x: e[1] ? (e[1] > 0 ? X : X0) + e[1] * far : cx, y: b.min.y, z: e[2] ? (e[2] > 0 ? Z : Z0) + e[2] * far : cz }), g = Math.max(hf.height(at.x, at.z), at.y - 0.3);
        for (const s of d.structures) { const o = named.get(s); if (s === p.s || (far > 1 && o?.n.startsWith('talo_'))) continue; const l = s.toLocal(at); for (const k of s.pieces) if (l.x > k.box.min.x - 0.35 && l.x < k.box.max.x + 0.35 && l.z > k.box.min.z - 0.35 && l.z < k.box.max.z + 0.35 && s.toWorld({ x: 0, y: k.box.max.y, z: 0 }).y > g + 0.3 && s.toWorld({ x: 0, y: k.box.min.y, z: 0 }).y < g + 1.8) bad.add(`${p.n} (${p.x.toFixed(0)}, ${p.z.toFixed(0)}) ${q.def.id}: ${o?.n} ${k.def.id}`); } } } }
  expect([...bad]).toEqual([]);
}, 60000);

test('nobody gets wedged between a street lamp and a wall', async () => {
  const bad: string[] = [], { ph, placed } = await cityWorld(), all = placed.filter((p) => p.n === 'lyhty'); expect(all.length).toBeGreaterThan(40);
  for (const p of all) { const y = p.s.at.y + 1.3; let near = 9; for (let i = 0; i < 24; i++) { const a = (i * Math.PI) / 12, d = { x: Math.cos(a), y: 0, z: Math.sin(a) }, h = ph.cast({ x: p.s.at.x + d.x * 0.09, y, z: p.s.at.z + d.z * 0.09 }, d, 1); if (h && h.dist > 0.02) near = Math.min(near, h.dist + 0.09); } if (near > 0.3 && near < 0.86) bad.push(`lamp at ${p.x.toFixed(1)}, ${p.z.toFixed(1)}: ${near.toFixed(2)} m`); }
  expect(bad).toEqual([]);
}, 60000);
