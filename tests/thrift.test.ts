import { expect, test } from 'vitest';
import { Character, type MoveIntent } from '../src/physics/Character';
import { SOLID, type Physics } from '../src/physics/Physics';
import { Rng } from '../src/core/Rng';
import { VEHICLES, Vehicle } from '../src/vehicles/Vehicle';
import { greenWorld } from './greenmap';
import { mapWorld } from './mapworld';
/** Bots leave out collision checks whose answer is known. Twins get the same orders, one with every check and one without: they must do exactly the same. */
const DT = 1 / 60;
interface Pair { a: Character; b: Character; dir: number; t: number; go: boolean; run: boolean; s: 'stand' | 'crouch' | 'prone'; off: number; at: string }
const twins = (ph: Physics, p: { x: number; y: number; z: number }, at: string): Pair => { const a = new Character(ph, p), b = new Character(ph, p); b.thrift = true; return { a, b, dir: 0, t: 0, go: false, run: false, s: 'stand', off: 0, at }; };
const both = (q: Pair, m: MoveIntent, i: number) => { q.a.step(DT, m); q.b.step(DT, m); const d = Math.hypot(q.a.pos.x - q.b.pos.x, q.a.pos.y - q.b.pos.y, q.a.pos.z - q.b.pos.z); if (d > q.off) { if (q.off < 1e-6) q.at += ` ${(i * DT).toFixed(1)} s at ${q.a.pos.x.toFixed(1)}, ${q.a.pos.y.toFixed(1)}, ${q.a.pos.z.toFixed(1)}`; q.off = d; } };
for (const map of ['ruiskoski', 'honkajarvi'] as const) test(`bots walk exactly as before with fewer checks on ${map}`, async () => {
  const w = await (map === 'ruiskoski' ? greenWorld() : mapWorld()), { ph, hf } = w, placed = w.placed as { n: string; x: number; z: number; s: { radius: number } }[], rng = new Rng(5), list: Pair[] = []; ph.refresh();
  for (let k = 0; k < 9000 && list.length < 90; k++) { const p = placed[Math.floor(rng.next() * placed.length)], r = p.s.radius + (rng.chance(0.4) ? 25 : 0), x = p.x + rng.range(-r, r), z = p.z + rng.range(-r, r), g = hf.height(x, z), h = ph.cast({ x, y: g + rng.range(0.8, 5), z }, { x: 0, y: -1, z: 0 }, 7, SOLID); if (!h || h.normal.y < 0.7) continue; const y = Math.max(h.point.y, g); if (ph.overlapsCapsule({ x, y: y + 0.98, z }, 0.56, 0.36, SOLID & ~1)) continue; list.push(twins(ph, { x, y: y + 0.03, z }, p.n)); }
  for (let i = 0; i < 40 * 60; i++) { for (const q of list) { if ((q.t -= DT) <= 0) { q.t = rng.range(0.4, 3); q.dir += rng.gauss(1.1); q.go = rng.chance(0.55); q.run = rng.chance(0.5); q.s = rng.chance(0.2) ? 'crouch' : rng.chance(0.1) ? 'prone' : 'stand'; } both(q, { x: q.go ? Math.cos(q.dir) : 0, z: q.go ? Math.sin(q.dir) : 0, sprint: q.run, jump: q.go && rng.chance(0.02), stance: q.s }, i); } ph.fixed(DT); }
  const sum = (k: 'a' | 'b') => list.reduce((n, q) => n + q[k].asked, 0), share = sum('b') / sum('a'), bad = list.filter((q) => q.off > 1e-6).sort((a, b) => b.off - a.off); expect(bad.map((q) => `${q.off.toFixed(4)} m ${q.at}`)).toEqual([]); expect(list.length).toBe(90); expect(share).toBeLessThan(0.7);
}, 120000);
test('a tank and a truck pass or hit men who stand still in the same way as before', async () => {
  const { ph, hf } = await greenWorld(), out: string[] = []; ph.refresh();
  for (const [kind, x, z] of [['t34', 60, 60], ['zis5', 60, 60]] as const) { const v = new Vehicle(ph, VEHICLES[kind], { x, y: hf.height(x, z), z, yaw: 0 }, 1), men = [-3.4, -2.6, -1.9, -1.2, 0, 0.9, 1.6, 2.2, 3].map((dx, k) => twins(ph, { x: x + dx, y: hf.height(x + dx, z - 14 - k * 0.8), z: z - 14 - k * 0.8 }, `${kind} ${dx}`)); for (let i = 0; i < 60; i++) { v.tank.throttle = 0; for (const q of men) both(q, { x: 0, z: 0, sprint: false, jump: false, stance: 'stand' }, i); v.step(DT, null); ph.fixed(DT); } let far = 0;
    for (let i = 60; i < 60 * 15; i++) { v.tank.engineOn = true; v.tank.brake = false; v.tank.throttle = 1; for (const q of men) both(q, { x: 0, z: 0, sprint: false, jump: false, stance: 'stand' }, i); ph.fixed(DT); far = Math.hypot(v.tank.body.translation().x - x, v.tank.body.translation().z - z); } expect(far, kind).toBeGreaterThan(20); out.push(...men.filter((q) => q.off > 1e-6).map((q) => `${q.off.toFixed(4)} m ${q.at}`)); }
  expect(out).toEqual([]);
}, 120000);
test('one who stands still falls when the floor goes away', async () => {
  const { ph, hf } = await greenWorld(), y = hf.height(60, 60) + 3, floor = ph.addBox({ x: 60, y, z: 60 }, { x: 2, y: 0.1, z: 2 }); ph.refresh(); const q = twins(ph, { x: 60, y: y + 0.12, z: 60 }, 'floor'), idle: MoveIntent = { x: 0, z: 0, sprint: false, jump: false, stance: 'stand' };
  for (let i = 0; i < 120; i++) { both(q, idle, i); ph.fixed(DT); } expect(q.off).toBe(0); expect(q.b.grounded).toBe(true); expect(q.b.asked).toBeLessThan(q.a.asked * 0.4); ph.removeStatic(floor); let a = 0, b = 0;
  for (let i = 0; i < 120; i++) { q.a.step(DT, idle); q.b.step(DT, idle); ph.fixed(DT); if (!a && q.a.pos.y < y - 0.5) a = i; if (!b && q.b.pos.y < y - 0.5) b = i; } expect(a).toBeGreaterThan(0); expect(b - a).toBeGreaterThanOrEqual(0); expect(b - a).toBeLessThan(5); expect(q.b.pos.y).toBeCloseTo(q.a.pos.y, 5);
}, 60000);
test('one who is put somewhere else, or falls from high up, meets walls and floors there at once', async () => {
  const { ph, hf } = await greenWorld(), y = hf.height(60, 60), go = (x: number): MoveIntent => ({ x, z: 0, sprint: true, jump: false, stance: 'stand' }); ph.addBox({ x: 62.4, y: y + 1.5, z: 60 }, { x: 0.1, y: 3, z: 4 }); ph.addBox({ x: 56, y: y + 6, z: 60 }, { x: 1.5, y: 0.1, z: 1.5 }); ph.refresh();
  for (let k = 0; k < 8; k++) { const q = twins(ph, { x: 60 - 20, y: hf.height(40, 60), z: 60 }, 'put'); for (let i = 0; i < 30 + k; i++) { both(q, go(1), i); ph.fixed(DT); } for (const c of [q.a, q.b]) { c.teleport({ x: 61.75, y: y + 0.05, z: 60 }); c.vel.x = 5.9; } for (let i = 0; i < 40; i++) { both(q, go(1), i); ph.fixed(DT); } expect(q.off, q.at).toBeLessThan(1e-6); expect(q.b.pos.x).toBeLessThan(62.05); for (const c of [q.a, q.b]) c.teleport({ x: 56, y: y + 40 + k * 0.13, z: 60 }); for (let i = 0; i < 260; i++) { both(q, go(0), i); ph.fixed(DT); } expect(q.off, q.at).toBeLessThan(1e-6); expect(q.b.pos.y).toBeGreaterThan(y + 6); q.a.dispose(); q.b.dispose(); }
}, 60000);
