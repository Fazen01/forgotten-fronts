import { expect, test } from 'vitest';
import { greenModels } from './models';
import { Structure, type Piece } from '../src/physics/Destruction';
import { THROWABLE } from '../src/physics/Explosions';
import { Character } from '../src/physics/Character';
import { Layer, SOLID, type Physics } from '../src/physics/Physics';
import { NavGrid } from '../src/nav/NavGrid';
import type { V3 } from '../src/core/math';
import { DT, idle } from './world';
import { Rooms, ghosts, lamps, put } from './green';
/** What every house one can go into has to pass, whichever map it stands on. */
const up = (p: Piece) => p.state === 'ok' || p.state === 'hurt';
/** In a high hall the lamps hang far up: the spot below them, as high as a lamp in a room. */
const low = (ph: Physics, l: V3): V3 => { const h = ph.cast(l, { x: 0, y: -1, z: 0 }, 9, Layer.World); return h && h.dist > 3.3 ? { ...l, y: h.point.y + 2.6 } : l; };
/** Into every room, upstairs too, and out again. hollow: spaces under a roof that nobody can look into; high: lamps above this are only reached by a ladder. */
export function roomChecks(names: string[], hollow: Record<string, RegExp> = {}, high: Record<string, number> = {}) {
test.each(names)('%s: one can walk to every lamp and back out, and no room is shut', async (name) => {
  
  const { ph, s } = await put(name), walk = lamps(name).filter((l) => l.y < (high[name] ?? 99)).map((l) => low(ph, l)), r = new Rooms(ph, s), bad: string[] = [], c = new Character(ph, { x: 0, y: 60, z: 0 }), trail: V3[] = []; expect(walk.length).toBeGreaterThan(0); for (const q of r.shut(ph, s, walk)) if (!hollow[name]?.test(q)) bad.push('shut: ' + q);
  for (const l of walk) { const at = `lamp ${l.x.toFixed(1)}, ${l.y.toFixed(1)}, ${l.z.toFixed(1)}`, w = r.way(l); if (!w) { bad.push('no way to ' + at); continue; }
    for (const [way, dir] of [[w, 'in'], [[...w].reverse(), 'out']] as const) { c.teleport({ ...way[0], y: way[0].y + 0.05 }); let i = 0, t = 0, still = 0; trail.length = 0; for (; i < way.length - 1 && still < 90 && t < 60 * 90; t++) { while (i < way.length - 1 && Math.hypot(way[i].x - c.pos.x, way[i].z - c.pos.z) < 0.3 && Math.abs(way[i].y - c.pos.y) < 0.75) { i++; still = 0; } still++; const g = way[i], dx = g.x - c.pos.x, dz = g.z - c.pos.z, k = 0.7 / (Math.hypot(dx, dz) || 1); c.step(DT, { ...idle, x: dx * k, z: dz * k }); ph.fixed(DT); if (t % 5 === 0) trail.push({ ...c.pos }); } if (i < way.length - 1) bad.push(`stuck on the way ${dir} (${at}) at ${c.pos.x.toFixed(1)}, ${c.pos.y.toFixed(1)}, ${c.pos.z.toFixed(1)}`); else if (dir === 'in') for (const g of ghosts(name, trail)) bad.push(`walks through ${g}`); } } expect([...new Set(bad)]).toEqual([]);
}, 60000);
test.each(names.filter((n) => n !== 'kellari'))('bots find a way into the %s, whichever way it faces', async (name) => {
  const bad: string[] = [], home = await put(name), rooms = new Rooms(home.ph, home.s), near = lamps(name).map((l) => low(home.ph, l)).filter((l) => l.y < 3.8).map((l) => rooms.way(l)?.at(-1) ?? l); for (const [ox, oz, yaw] of [[0, 0, 0], [0.2, 0.55, 0.4], [0.6, 0.1, 1.1], [0.3, 0.3, 2.2]]) { const { ph, s } = await put(name, ox, oz, yaw), nav = new NavGrid(ph.terrain!, 0.75); nav.build(ph); for (const l of near) { const g = s.toWorld({ ...l, y: 0 }), p = nav.find({ x: -22, y: 0, z: 22 }, g), e = p?.[p.length - 1]; if (!e || Math.hypot(e.x - g.x, e.z - g.z) > (name === 'kino' ? 2.6 /* between the rows of seats */ : 2)) bad.push(`turned ${yaw}: lamp ${l.x.toFixed(1)}, ${l.z.toFixed(1)} ${e ? Math.hypot(e.x - g.x, e.z - g.z).toFixed(1) + ' m short' : 'no way'}`); } } expect(bad).toEqual([]);
}, 60000);
}
/** Whole, breakable, comfortable to run in. solid: too strong to fall. */
export function houseChecks(names: string[], solid: string[] = []) {
test('no wardrobe, shelf, oven or bed stands in front of a window', () => {
  const bad: string[] = []; for (const n of names) { const s = new Structure(greenModels.get(n)!.def, { x: 0, y: 0, z: 0 }), solid = s.pieces.filter((p) => ['panel', 'chimney'].includes(p.def.kind) && !/st\d$|^ld|tld|sw\d|grd|^g[ewns]|net|crane|kontti/.test(p.def.id)); for (const g of s.pieces.filter((p) => p.def.kind === 'glass')) { const ax = g.half.x < g.half.z ? 'x' : 'z', o = ax === 'x' ? 'z' : 'x'; for (const p of solid) for (const b of p.def.boxes) { const turned = Math.abs(b.q.y) > 0.6, half = { x: turned ? b.h.z : b.h.x, y: b.h.y, z: turned ? b.h.x : b.h.z }, over = (a: 'x' | 'y' | 'z') => Math.min(b.c[a] + half[a], g.box.max[a]) - Math.max(b.c[a] - half[a], g.box.min[a]); if (over(o) > 0.15 && over('y') > 0.35 && -over(ax) < 0.6) { bad.push(`${n}: ${p.def.id} covers ${g.def.id}`); break; } } } } expect(bad).toEqual([]);
});
test.each(names.filter((n) => !solid.includes(n)))('%s can be blown to ruins and nothing is left hanging in the air', async (name) => {
  const r = await put(name), b = r.s.pieces.filter((p) => p.def.kind === 'wall'), xs = b.map((p) => p.at.x), zs = b.map((p) => p.at.z), x0 = Math.min(...xs), x1 = Math.max(...xs), z0 = Math.min(...zs), z1 = Math.max(...zs), base = r.s.pieces.length;
  for (let x = x0 + 1; x < x1 + 1; x += 3.2) for (const z of [z0 * 0.6 + z1 * 0.4, z0 * 0.25 + z1 * 0.75]) { r.ex.explode({ at: { x: Math.min(x, x1 - 0.6), y: 1.1, z }, radius: 8, damage: 900, owner: 1, breach: THROWABLE.satchel.breach, kind: 'satchel' }); r.run(0.3); } r.run(9); for (let i = 0; i < 20 && r.d.busy; i++) r.run(1); const ok = r.s.stable(), left = r.s.pieces.filter((p) => up(p) && p.def.kind !== 'fixed' && p.def.kind !== 'rubble'); expect(left.filter((p) => !ok[p.i]).map((p) => p.def.id)).toEqual([]); expect(left.length / base, `${left.length} of ${base} left`).toBeLessThan(0.6); expect(r.d.busy).toBe(0);
});
test.each(names)('%s: running on its floors is as smooth as running outside', async (name) => {
  const { ph, s } = await put(name), c = new Character(ph, { x: 0, y: 60, z: 0 }), w = s.pieces.filter((p) => p.def.kind === 'wall'), lo = (a: 'x' | 'z') => Math.min(...w.map((p) => p.box.min[a])), hi = (a: 'x' | 'z') => Math.max(...w.map((p) => p.box.max[a])), x0 = lo('x'), x1 = hi('x'), z0 = lo('z'), z1 = hi('z'); let seed = 7, slow = 0, runs = 0; const where: string[] = [], rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let t = 0; t < 1200 && runs < 25; t++) { const a = { x: x0 + rnd() * (x1 - x0), z: z0 + rnd() * (z1 - z0) }, g = rnd() * 6.283, dx = Math.cos(g), dz = Math.sin(g), from = rnd() < 0.5 ? 2.2 : 5.6; let y = -1, ok = true; for (let k = 0; k <= 9 && ok; k++) { const x = a.x + dx * k * 0.2, z = a.z + dz * k * 0.2, h = ph.cast({ x, y: from, z }, { x: 0, y: -1, z: 0 }, 2.6, SOLID, c.body); if (!h || h.dist < 0.6) { ok = false; break; } if (y < -0.5) y = h.point.y; if (Math.abs(h.point.y - y) > 0.01 || ph.overlapsCapsule({ x, y: y + 0.98, z }, 0.55, 0.4, SOLID, c.body) || (y > 3 && !ph.cast({ x, y: y + 1.6, z }, { x: 0, y: 1, z: 0 }, 6, SOLID, c.body)) /* on the roof */) ok = false; } if (!ok) continue; runs++;
    c.teleport({ x: a.x, y: y + 0.03, z: a.z }); for (let i = 0; i < 4; i++) { c.step(DT, idle); ph.fixed(DT); } c.vel.x = dx * 5.9; c.vel.z = dz * 5.9; c.stamina = 1; for (let i = 0; i < 17; i++) { c.step(DT, { ...idle, x: dx, z: dz, sprint: true }); ph.fixed(DT); if (Math.hypot(c.pos.x - c.prev.x, c.pos.z - c.prev.z) / DT < 5 || Math.abs(c.pos.y - c.prev.y) > 0.02) { slow++; where.push(`${c.pos.x.toFixed(2)}, ${c.pos.y.toFixed(2)}, ${c.pos.z.toFixed(2)} going ${dx.toFixed(1)}, ${dz.toFixed(1)}`); } } } expect(slow, `${runs} runs: ${where.join(' | ')}`).toBeLessThan(2); // one step in 400 may hop by itself: the physics rounds off
});
}
