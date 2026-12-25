import { expect } from 'vitest';
import { Agent } from '../src/ai/Agent';
import { Rng } from '../src/core/Rng';
import { NavGrid } from '../src/nav/NavGrid';
import { closeHouses } from '../src/nav/closed';
import type { Heightfield } from '../src/physics/Heightfield';
import { SOLID, type Physics } from '../src/physics/Physics';
import type { Structure } from '../src/physics/Destruction';
const DT = 1 / 60;
/** Men walk, run, jump and crawl about at random in, on and around everything that stands on a map, and then want to go to a flag. Returns those who could not get away. */
export function wander(world: { ph: Physics; hf: { height(x: number, z: number): number }; placed: { n: string; x: number; z: number; s: Structure }[]; d?: { structures: readonly Structure[] } }, flags: readonly { x: number; z: number }[], men: number, seed: number, edge: readonly number[] = [-1e9, -1e9, 1e9, 1e9]) {
    const { ph, hf, placed } = world, rng = new Rng(seed), nav = new NavGrid(hf as Heightfield, 0.75), list: { a: Agent; from: string; dir: number; t: number; s: 'stand' | 'crouch' | 'prone'; run: boolean; to: { x: number; y: number; z: number }; mid: { x: number; z: number } }[] = [], big = placed.filter((p) => p.s.radius > 1.2 && !/tree|pole|sign|fence|muuntamo/.test(p.n) /* the transformer house is shut on all sides */); if (world.d) closeHouses(nav, world.d.structures); nav.build(ph, 40); nav.budgetMs = 50;
    for (let k = 0; k < 9000 && list.length < men; k++) { const p = big[Math.floor(rng.next() * big.length)], r = p.s.radius * 0.9, x = p.x + rng.range(-r, r), z = p.z + rng.range(-r, r), g = hf.height(x, z), h = ph.cast({ x, y: g + rng.range(0.8, 5), z }, { x: 0, y: -1, z: 0 }, 7, SOLID); if (!h || h.normal.y < 0.7 || x < edge[0] + 2 || z < edge[1] + 2 || x > edge[2] - 2 || z > edge[3] - 2 || nav.isShut(x, z)) continue; const y = Math.max(h.point.y, g); if (ph.overlapsCapsule({ x, y: y + 0.98, z }, 0.56, 0.36, SOLID & ~1)) continue; list.push({ a: new Agent(ph, nav, { x, y: y + 0.03, z }, list.length), from: p.n, dir: rng.range(0, 6.28), t: 0, s: 'stand', run: false, to: { x: 0, y: 0, z: 0 }, mid: { x: 0, z: 0 } }); }
    for (let i = 0; i < 25 * 60; i++) { for (const q of list) { if ((q.t -= DT) <= 0) { q.t = rng.range(0.4, 2.2); q.dir += rng.gauss(1.1); q.run = rng.chance(0.4); q.s = rng.chance(0.12) ? 'crouch' : rng.chance(0.05) ? 'prone' : 'stand'; } q.a.body.step(DT, { x: Math.cos(q.dir), z: Math.sin(q.dir), sprint: q.run, jump: rng.chance(0.025), stance: q.s }); } ph.fixed(DT); }
    for (const q of list) { const p = q.a.body.pos, g = flags.map((f) => ({ x: f.x + 5, z: f.z + 5, d: Math.hypot(f.x + 5 - p.x, f.z + 5 - p.z) })).filter((k) => k.d > 14).sort((a, b) => a.d - b.d)[0]; q.mid = { ...p }; q.to = nav.point(nav.nearest({ x: g.x, y: hf.height(g.x, g.z), z: g.z }, 6)); q.a.sprint = true; q.a.moveTo(q.to); }
    const left = new Set(list); for (let i = 0; i < 40 * 60 && left.size; i++) { nav.fixed(DT); for (const q of left) { const p = q.a.body.pos; q.a.body.stamina = 1; q.a.step(DT, []); if (Math.hypot(p.x - q.mid.x, p.z - q.mid.z) > 13) left.delete(q); else if (q.a.failed && i % 30 === 0) q.a.moveTo(q.to); } ph.fixed(DT); }
    const where = [...left].map((q) => ({ from: q.from, up: q.a.body.pos.y - hf.height(q.a.body.pos.x, q.a.body.pos.z), x: +q.a.body.pos.x.toFixed(1), z: +q.a.body.pos.z.toFixed(1) })); expect(list.length).toBe(men); return where;
}
