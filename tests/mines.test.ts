import { expect, test } from 'vitest';
import { Bot } from '../src/battle/Bot';
import { Agent } from '../src/ai/Agent';
import { Explosions } from '../src/physics/Explosions';
import { Hitboxes } from '../src/physics/Hitboxes';
import { MOST, Mines, type Roller } from '../src/physics/Mines';
import { VEHICLES, Vehicle, type TankKind } from '../src/vehicles/Vehicle';
import { Arsenal, type Hands } from '../src/weapons/Arsenal';
import { KITS_ALL, THROWS, lays, type ThrowId } from '../src/weapons/defs';
import type { Ev } from '../src/weapons/Weapon';
import { SOLID } from '../src/physics/Physics';
import { Destruction } from '../src/physics/Destruction';
import { greenModels, models } from './models';
import { world } from './world';
/** Anti-tank mines: only a moving tank or truck of the other side sets one off, and it is always the end of it. */
const DT = 1 / 60, item = (id: 'm36' | 'tm35' = 'm36') => ({ id, def: THROWS[id].def, base: THROWS[id].base });
async function field() { const ph = await world(() => 0, 1, 256), ex = new Explosions(ph, new Hitboxes()), mines = new Mines(ph, ex), on: Roller[] = []; mines.rollers = () => on; const cars: Vehicle[] = []; ex.events.on('blast', (b) => cars.forEach((v) => v.blast(b))); const put = (x: number, z: number, team: number | null = 0, owner = 7) => mines.lay({ ...item(), at: { x, y: 0.03, z }, up: { x: 0, y: 1, z: 0 }, yaw: 0, owner, team }); const car = (k: TankKind, x: number, z: number, team: number | null) => { const v = new Vehicle(ph, VEHICLES[k], { x, y: 0, z, yaw: 0 }, cars.length + 1); cars.push(v); on.push({ v, team }); return v; }; const run = (t: number, gas = 0) => { for (let i = 0; i < t * 60; i++) { for (const v of cars) { if (!v.dead) { v.tank.engineOn = true; v.tank.brake = !gas; v.tank.throttle = gas; } v.step(DT, null); } ph.fixed(DT); mines.fixed(DT); } }; return { ph, ex, mines, on, put, car, run }; }
test.each(['t26', 'vickers', 't34', 'stug', 'zis5', 'sisu'] as TankKind[])('a mine is the end of a %s, wherever under it it lies', async (k) => {
  for (const x of [0, 0.9, -0.6]) for (const back of [false, true]) { const f = await field(), v = f.car(k, 0, back ? -9 : 9, 1); f.put(x, 0); f.run(2); expect(f.mines.all.length).toBe(1); f.run(9, back ? -1 : 1); expect(v.dead, `${x} ${back}`).toBe(true); expect(f.mines.all.length).toBe(0); }
}, 60000);
test('your own vehicles, empty ones, ones that stand still and ones beside it do not set it off', async () => {
  let f = await field(), v = f.car('stug', 0, 9, 0); f.put(0.9, 0); f.run(2); f.run(6, 1); expect(v.dead).toBe(false); expect(v.hp).toBe(100); expect(f.mines.all.length).toBe(1); expect(v.tank.body.translation().z).toBeLessThan(-5);
  f = await field(); v = f.car('t34', 0, 9, null); f.put(0, 0); f.run(2); f.run(6, 1); expect(v.dead).toBe(false); f = await field(); v = f.car('t34', 0, 0, 1); f.run(1.5); f.put(0, 0); f.run(6); expect(v.dead).toBe(false); expect(f.mines.all.length).toBe(1); f.run(3, 1); expect(v.dead).toBe(true);
  f = await field(); v = f.car('t34', 0, 9, 1); f.put(2.1, 0); f.run(2); f.run(6, 1); expect(v.dead).toBe(false); expect(f.mines.all.length).toBe(1); f = await field(); v = f.car('t34', 0, 9, 1); f.put(0, 0, null); f.run(2); f.run(6, 1); expect(v.dead).toBe(true); // without teams any vehicle will do
}, 60000);
test('other explosions set it off, each mine once, and nobody has more than a handful out', async () => {
  const f = await field(); let n = 0; f.mines.events.on('boom', () => n++); for (let i = 0; i < 4; i++) f.put(i, 0); f.put(20, 0); f.ex.explode({ at: { x: 0, y: 0.2, z: 0.5 }, radius: 8, damage: 200, owner: 1, kind: 'frag' }); expect(n).toBe(0); f.run(2); expect(n).toBe(4); expect(f.mines.all.length).toBe(1); f.ex.explode({ at: { x: 20, y: 0.2, z: 0 }, radius: 3.5, damage: 60, owner: 1, kind: 'fire' }); f.run(1); expect(f.mines.all.length).toBe(1);
  f.mines.clear(); const first = f.put(0, 30).mine; for (let i = 1; i < MOST; i++) expect(f.put(i, 30).old).toBeNull(); f.put(0, 50, 1, 8); expect(f.put(9, 30).old).toBe(first); expect(f.mines.all.filter((m) => m.owner === 7).length).toBe(MOST); expect(f.mines.all.length).toBe(MOST + 1);
});
test('a mine on a floor comes down with it', async () => { const f = await field(), c = f.ph.addBox({ x: 0, y: 2, z: 0 }, { x: 2, y: 0.1, z: 2 }); f.ph.refresh(); const m = f.mines.lay({ ...item(), at: { x: 0, y: 2.136, z: 0 }, up: { x: 0, y: 1, z: 0 }, yaw: 0, owner: 7, team: 0 }).mine, r = { x0: -3, z0: -3, x1: 3, z1: 3 }; f.mines.loosen(r); expect(m.at.y).toBeCloseTo(2.136); f.ph.removeStatic(c); f.ph.refresh(); f.mines.loosen(r); expect(m.at.y).toBeCloseTo(0.036, 2); });
const hold: Hands = { trigger: false, aim: false, reload: false, blocked: false, speed: 0, stance: 'stand', grounded: true, rested: false, slot: null, wheel: 0, grenade: false };
test('tank hunters of both armies carry mines on both maps, everything has a number key, and bots leave them alone', async () => {
  const ph = await world(); for (const [era, kits] of Object.entries(KITS_ALL)) for (const n of ['fi', 'su'] as const) for (const c of kits[n]) { const m = c.throws.filter(([id]) => lays(id)); expect(m.length, `${era} ${n} ${c.id}`).toBe(c.id === 'at' ? 1 : 0); expect(c.guns.length + c.throws.length).toBeLessThanOrEqual(5); if (m.length) expect(m[0]).toEqual([n === 'fi' ? 'm36' : 'tm35', 3]); const b = new Bot(new Agent(ph, null as never, { x: 0, y: 0, z: 0 }, 1), 'X', c, { id: 1 } as never, 0); expect(b.throws.some((t) => lays(t.id))).toBe(false); expect(b.throws.length).toBe(c.throws.length - m.length); }
});
test('laying one: both hands down, it leaves them once, then the next one, and at the end the gun comes back', () => {
  for (const n of ['fi', 'su'] as const) { const a = new Arsenal(n, 'at'), k = a.items.findIndex((i) => lays(i.id)), go = (s: number, o: Partial<Hands> = {}) => { const ev: Ev[] = []; for (let i = 0; i < s * 60; i++) ev.push(...a.step(DT, { ...hold, ...o, trigger: !!o.trigger && !i, slot: i ? null : (o.slot ?? null), grenade: !!o.grenade && !i })); return ev.filter((e) => e.type === 'throw'); }; go(2); expect(a.lacks(a.items[k].id)).toBeNull(); go(1.5, { slot: k }); expect(a.i).toBe(k); expect(go(3, { aim: true }).length).toBe(0);
    for (let left = 2; left >= 0; left--) { const ev = go(2.2, { trigger: true }); expect(ev.length).toBe(1); expect((ev[0] as { item: { id: ThrowId } }).item.id).toBe(a.items[k].id); expect((a.items[k].w as { count: number }).count).toBe(left); } expect(a.i).toBe(0); expect(a.lacks(a.items[k].id)).not.toBeNull(); expect(a.refill()).toBe(true); expect((a.items[k].w as { count: number }).count).toBe(3);
    for (const q of a.items) if (q.kind === 'throw' && !lays(q.id)) q.w.count = 0; go(1); expect(go(5, { grenade: true }).length).toBe(0); expect(a.i).toBe(0); }
});
test('a mine on a bridge does not take the bridge with it', async () => {
  for (const [src, name] of [[models, 'bridge'], [greenModels, 'kivisilta'], [greenModels, 'ratasilta'], [greenModels, 'ojasilta']] as const) { const m = src.get(name); expect(m, name).toBeDefined(); const ph = await world(() => -3), boxes = new Hitboxes(), d = new Destruction(ph, boxes), s = d.add(m!.def, { x: 0, y: 0, z: 0 }), ex = new Explosions(ph, boxes); ex.events.on('blast', (b) => d.blast(b)); ph.refresh(); let hit = 0; for (const [x, z] of [[0, 0], [1, 0], [-1, 1.5], [0.4, -1.6]]) { const h = ph.cast({ x, y: 9, z }, { x: 0, y: -1, z: 0 }, 11.5, SOLID); if (!h) continue; hit++; const { radius, damage, force, kind, breach } = THROWS.m36.def; ex.explode({ at: { x, y: h.point.y + 0.11, z }, radius, damage, force, kind, breach, owner: 1 }); for (let i = 0; i < 40; i++) { ph.fixed(DT); d.fixed(DT); } } expect(hit, name).toBeGreaterThan(2); expect(s.pieces.filter((p) => p.state !== 'ok' && p.state !== 'hurt').map((p) => p.def.id), name).toEqual([]); }
});
