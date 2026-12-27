import { expect, test } from 'vitest';
import { world, DT } from './world';
import { NavGrid } from '../src/nav/NavGrid';
import { CoverMap } from '../src/nav/Cover';
import { Perception } from '../src/ai/Perception';
import { Ballistics } from '../src/physics/Ballistics';
import { Explosions, Throwables } from '../src/physics/Explosions';
import { Hitboxes } from '../src/physics/Hitboxes';
import { VEHICLES, Vehicle } from '../src/vehicles/Vehicle';
import { War } from '../src/battle/War';
import type { Fighter, Hull } from '../src/battle/Bot';
import type { Haul } from '../src/battle/Haul';
const road = (z: number) => 14 * Math.sin(z * 0.02);
export async function field(size = 6, wreck?: [number, number, number]) {
  const ph = await world((x, z) => 1.2 * Math.sin(x * 0.05) * Math.sin(z * 0.04), 6, 384), hf = ph.terrain!, boxes = new Hitboxes(), nav = new NavGrid(hf, 0.75); ph.addEdge(-188, -188, 188, 188); nav.build(ph, 8); const cover = new CoverMap(ph, nav); cover.build(); const sense = new Perception(ph), shots = new Ballistics(ph, boxes), throws = new Throwables(ph, new Explosions(ph, boxes)), hulls: Hull[] = [];
  for (const [k, z, yaw] of [['zis5', 160, 0], ['sisu', -160, Math.PI]] as const) { const x = road(z) + 5; hulls.push({ v: new Vehicle(ph, VEHICLES[k], { x, y: hf.height(x, z), z, yaw }, hulls.length + 1), crew: null, you: false, by: 0, arm: '', idle: 0 }); }
  if (wreck) { const [side, z, turn] = wreck, x = road(z) + side, v = new Vehicle(ph, VEHICLES.stug, { x, y: hf.height(x, z), z, yaw: turn }, 9); v.dead = true; hulls.push({ v, crew: null, you: false, by: 0, arm: '', idle: 0 }); } ph.refresh();
  const line = Array.from({ length: 180 }, (_, i) => ({ x: road(i * 2 - 179), z: i * 2 - 179 })), war = new War({ ph, nav, cover, sense, boxes, shots, throws, hulls }, { size, flags: [{ id: 'a', name: 'North', x: road(-20), z: -20, r: 14 }, { id: 'b', name: 'South', x: road(20), z: 20, r: 14 }] as never, camps: { su: { x: road(165) - 4, z: 165 }, fi: { x: road(-165) - 4, z: -165 } }, roads: [line], seed: 5 });
  const step = () => { for (const h of hulls) for (const e of h.v.step(DT, war.crews.get(h)?.orders(DT) ?? null)) if (e.type === 'dead') war.wrecked(h); war.step(DT); nav.fixed(DT); sense.fixed(DT); ph.fixed(DT); shots.fixed(DT); throws.fixed(DT); }; return { ph, war, hulls, step };
}
test('bots fill the trucks, drive to the front, and everyone gets off there', async () => {
  const { war, hulls, step } = await field(); const most = [0, 0], out: number[] = [], ends: { z: number; t: number }[] = []; for (let i = 0; i < 75 * 60; i++) { const was = hulls.map((h) => !!h.crew); step(); hulls.forEach((h, k) => { most[k] = Math.max(most[k], h.riders?.length ?? 0); if (was[k] && !h.crew) { ends.push({ z: h.v.tank.body.translation().z, t: war.time }); out.push(h.riders?.length ?? 0); } }); }
  console.log('riders', most, 'ends', ends.map((e) => `${e.z.toFixed(0)} @${e.t.toFixed(0)}s`).join(', ')); expect(Math.min(...most)).toBeGreaterThanOrEqual(2); expect(ends.length).toBeGreaterThanOrEqual(2); for (const e of ends.slice(0, 2)) { expect(Math.abs(e.z)).toBeLessThan(105); expect(e.t).toBeLessThan(60); } expect(out.every((n) => n === 0)).toBe(true);
  for (const b of war.bots) if (!b.down && !b.ride) expect(b.hit.active).toBe(true);
}, 20000); // 75 seconds of driving: 2 s alone, more when all tests run at once
test('your men climb on when you stop beside them, and get off when you do', async () => {
  const { war, hulls, step } = await field(), h = hulls[0], t = h.v.tank, you: Fighter = { id: 9000, hit: war.f.boxes.add({ team: 2, pos: { x: 0, y: 0, z: 0 }, bound: 1, parts: [], active: false }), team: 1, name: 'You', role: '', you: true, hp: 100, down: 0, out: false, hurtAt: -9, loud: 0, kills: 0, deaths: 0, flags: 0, points: 0, ride: h, seat: 0, pos: { ...t.body.translation() } }; war.enlist(you); h.you = true; t.engineOn = true; t.brake = true;
  for (let i = 0; i < 14 * 60; i++) { Object.assign(you.pos, t.body.translation()); step(); } expect(h.riders!.length).toBeGreaterThanOrEqual(2); const men = [...h.riders!]; for (const b of men) expect(Math.hypot(b.pos.x - t.body.translation().x, b.pos.z - t.body.translation().z)).toBeLessThan(3.4);
  h.you = false; you.ride = null; step(); step(); expect(h.riders!.length).toBe(0); for (const b of men) { expect(b.ride).toBe(null); expect(b.hit.active).toBe(true); expect(t.gap({ x: b.pos.x, y: b.pos.y + 0.8, z: b.pos.z })).toBeGreaterThan(0.2); }
});
test('men in the open bed can be shot, and a burning truck empties', async () => {
  const { war, hulls, step } = await field(), h = hulls[0]; for (let i = 0; i < 20 * 60 && (h.riders?.length ?? 0) < 2; i++) step(); const b = h.riders![0]; war.hurt(b.hit, 200, { by: 0, arm: 'x', at: null, push: { x: 0, y: 0, z: 0 } }); expect(b.down).toBeGreaterThan(0); expect(b.ride).toBe(null); expect(h.riders!.includes(b)).toBe(false); h.v.ignite(9); for (let i = 0; i < 7 * 60; i++) { step(); if (i > 150 && h.v.fire > 0) { expect(h.crew).toBe(null); expect(h.riders!.length).toBe(0); } } expect(h.v.fire).toBeGreaterThan(0);
});
test('a truck left behind with a dead engine comes back to its camp as good as new', async () => {
  const { hulls, step, war } = await field(1), h = hulls[0], t = h.v.tank; for (const b of war.bots) war.hurt(b.hit, 500, { by: 0, arm: 'x', at: null, push: { x: 0, y: 0, z: 0 } }); t.put({ x: 60, y: war.f.ph.terrain!.height(60, 60), z: 60 }, 0); t.vigour = 0.1; for (let i = 0; i < 100 * 60 && Math.abs(t.body.translation().z - 160) > 3; i++) step(); expect(Math.abs(t.body.translation().z - 160)).toBeLessThan(3); expect(h.v.lame).toBe(false);
});
test.each([[0, 105, 0], [0.8, 105, 0.5], [-1, 95, 1.5]])('a wreck on the road does not stop a truck: it drives around (%s, %s, %s)', async (side, z, turn) => {
  const { hulls, step } = await field(6, [side, z, turn]), t = hulls[0].v.tank; let near = 1e9, past = 0; for (let i = 0; i < 60 * 60 && !past; i++) { step(); const o = t.body.translation(); near = Math.min(near, hulls[2].v.tank.gap(o)); if (o.z < z - 14) past = i / 60; }
  console.log('past the wreck after', past.toFixed(0), 's, nearest', near.toFixed(1), 'm, hp', hulls[0].v.hp.toFixed(0)); expect(past).toBeGreaterThan(0); expect(hulls[0].v.hp).toBeGreaterThan(80);
}); export type _ = Haul;
test('nobody survives inside a destroyed truck, whoever jumped off in time does', async () => {
  const { war, hulls, step } = await field(), h = hulls[0]; for (let i = 0; i < 20 * 60 && (h.riders?.length ?? 0) < 3; i++) step(); const out = h.riders![0], driver = h.crew!; expect(h.riders!.length).toBeGreaterThanOrEqual(3); expect(driver).toBeTruthy();
  const you: Fighter = { id: 9000, hit: war.f.boxes.add({ team: 2, pos: { x: 0, y: 0, z: 0 }, bound: 1, parts: [], active: false }), team: driver.team, name: 'You', role: '', you: true, hp: 100, down: 0, out: false, hurtAt: -9, loud: 0, kills: 0, deaths: 0, flags: 0, points: 0, ride: h, seat: 99, pos: { ...h.v.tank.body.translation() } }; war.enlist(you); (war as unknown as { jumpOff(b: unknown, h: unknown): void }).jumpOff(out, h); const men = [...h.riders!]; expect(men.includes(out)).toBe(false);
  h.v.harm(5000); step(); step(); expect(h.v.dead).toBe(true); for (const b of [driver, ...men, you]) { expect(b.down, b.name).toBeGreaterThan(0); expect(b.ride).toBe(null); } expect(out.down).toBe(0); expect(h.crew).toBe(null); expect(h.riders!.length).toBe(0);
});
