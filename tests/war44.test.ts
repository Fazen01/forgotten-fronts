import { afterAll, expect, test } from 'vitest';
import { world, DT } from './world';
import { NavGrid } from '../src/nav/NavGrid';
import { CoverMap } from '../src/nav/Cover';
import { Perception } from '../src/ai/Perception';
import { Ballistics } from '../src/physics/Ballistics';
import { Explosions, Throwables } from '../src/physics/Explosions';
import { Hitboxes } from '../src/physics/Hitboxes';
import { VEHICLES, Vehicle } from '../src/vehicles/Vehicle';
import { War } from '../src/battle/War';
import type { Bot, Hull } from '../src/battle/Bot';
import { setEra } from '../src/weapons/defs';
const road = (z: number) => 14 * Math.sin(z * 0.02);
/** Open fields in the summer of 1944 with a T-34 on one side and a Sturmi on the other. */
async function field(size: number, seed: number) {
  setEra(1944); const ph = await world((x, z) => 1.2 * Math.sin(x * 0.05) * Math.sin(z * 0.04), 6, 384), hf = ph.terrain!, boxes = new Hitboxes(), nav = new NavGrid(hf, 0.75); ph.addEdge(-188, -188, 188, 188); nav.build(ph, 8); const cover = new CoverMap(ph, nav); cover.build(); const sense = new Perception(ph), shots = new Ballistics(ph, boxes), blasts = new Explosions(ph, boxes), throws = new Throwables(ph, blasts), hulls: Hull[] = [], log: Record<string, number> = {}, count = (k: string) => (log[k] = (log[k] ?? 0) + 1);
  for (const [k, z, yaw] of [['t34', 160, 0], ['stug', -160, Math.PI]] as const) { const x = road(z) + 5; hulls.push({ v: new Vehicle(ph, VEHICLES[k], { x, y: hf.height(x, z), z, yaw }, hulls.length + 1), crew: null, you: false, by: 0, arm: '', idle: 0 }); } ph.refresh();
  const line = Array.from({ length: 180 }, (_, i) => ({ x: road(i * 2 - 179), z: i * 2 - 179 })), war = new War({ ph, nav, cover, sense, boxes, shots, throws, hulls }, { size, flags: [{ id: 'a', name: 'North', x: road(-20), z: -20, r: 14 }, { id: 'b', name: 'South', x: road(20), z: 20, r: 14 }] as never, camps: { su: { x: road(165) - 4, z: 165 }, fi: { x: road(-165) - 4, z: -165 } }, roads: [line], seed });
  shots.events.on('body', (e) => { const l = Math.hypot(e.bullet.v.x, e.bullet.v.y, e.bullet.v.z) || 1; war.hurt(e.target, e.damage, { by: e.bullet.shooter, arm: e.bullet.arm, head: e.part.name === 'head', at: e.point, push: { x: e.bullet.v.x / l, y: 0, z: e.bullet.v.z / l }, from: e.bullet.from }); });
  shots.events.on('impact', (e) => { const h = hulls.find((q) => q.v.tank === e.hit.info?.owner), b = e.bullet, l = Math.hypot(b.v.x, b.v.y, b.v.z) || 1; if (h) { const was = h.v.hp; if (b.ammo.armorPen) h.by = b.shooter; h.arm = b.arm; const r = h.v.strike({ point: e.hit.point, normal: e.hit.normal, tag: e.hit.info?.tag }, { x: b.v.x / l, y: b.v.y / l, z: b.v.z / l }, b.ammo, e.speed); if (b.ammo.armorPen) count(`${b.arm} on ${h.v.def.id}: ${r}`); void was; } if (b.ammo.burst && b.alive) { b.alive = false; blasts.explode({ at: e.hit.point, ...b.ammo.burst, owner: b.shooter, arm: b.arm, kind: 'shell' }); } });
  blasts.events.on('blast', (b) => { for (const h of hulls) { const was = h.v.hp; h.v.blast(b); if (h.v.hp < was) { h.by = b.owner; count(`${b.arm ?? b.kind} blast hurt ${h.v.def.id}`); } } }); blasts.events.on('hurt', (e) => war.hurt(e.target, e.damage, { by: e.blast.owner, arm: e.blast.arm ?? e.blast.kind ?? 'Explosion', at: null, push: { x: 0, y: 1, z: 0 }, from: e.blast.at }));
  war.events.on('fire', ({ bot }) => { if (/tube|at/.test(bot.gun.def.kind)) count(`${bot.gun.def.name} fired`); }); war.events.on('lob', ({ id }) => count(`${id} thrown`));
  const step = () => { for (const h of hulls) { for (const e of h.v.step(DT, war.crews.get(h)?.orders(DT) ?? null)) { if (e.type === 'shot' && h.crew) { const t = h.v.tank, q = e.mg ? t.mgAt() : { from: t.muzzle(), dir: t.gunDir() }; count(`${h.v.def.id} ${e.mg ? 'mg' : 'gun'}`); shots.fire({ ...q, ammo: e.ammo, owner: h.crew.hit.id, body: t.body, spread: e.mg ? 0.0024 : 0.0008, arm: h.v.def.name }); if (!e.mg) t.recoil(h.v.def.kick); } else if (e.type === 'dead') { count(`${h.v.def.id} destroyed`); war.wrecked(h, e.blown); } } if (h.v.dead && h.v.deadFor > 30) h.v.reset(); } war.step(DT); nav.fixed(DT); sense.fixed(DT); ph.fixed(DT); shots.fixed(DT); blasts; throws.fixed(DT); }; return { ph, war, hulls, step, log, hf };
}
afterAll(() => setEra(1940));
test('a summer battle: both tanks drive to the front and fight there', async () => {
  const { war, hulls, step, log } = await field(8, 5), far = [0, 0], from = hulls.map((h) => ({ ...h.v.tank.body.translation() })); const did = (k: string) => (log[k + ' mg'] ?? 0) + (log[k + ' gun'] ?? 0) > 1; /* one lucky hit can knock a tank out on the way, then it comes back and tries again */ for (let i = 0; i < 100 * 60 || (i < 260 * 60 && !(did('t34') && did('stug'))); i++) { step(); hulls.forEach((h, k) => { const p = h.v.tank.body.translation(); far[k] = Math.max(far[k], Math.hypot(p.x - from[k].x, p.z - from[k].z)); if (h.v.def.tank.limit) expect(Math.abs(h.v.tank.turretYaw)).toBeLessThanOrEqual(h.v.def.tank.limit + 1e-6); }); }
  console.log(JSON.stringify(log), far.map(Math.round)); expect(Math.min(...far)).toBeGreaterThan(60); expect((log['t34 mg'] ?? 0) + (log['t34 gun'] ?? 0)).toBeGreaterThan(1); expect((log['stug mg'] ?? 0) + (log['stug gun'] ?? 0)).toBeGreaterThan(1); for (const b of war.bots) if (b.tube && !b.down) expect([b.main, b.tube]).toContain(b.gun);
}, 120000);
test('a man with a Panzerfaust takes it out when a T-34 comes close, and hits it', async () => {
  let hits = 0, fired = 0; for (const seed of [3, 4, 5]) { const { war, hulls, step, log, hf } = await field(8, seed), man = war.bots.find((b) => b.tube)!, driver = war.bots.find((b) => b.team === 1 && b.cls === 'rifle')!, h = hulls[0], t = h.v.tank;
    for (const b of war.bots) if (b !== man && b !== driver) { b.out = true; b.hit.active = false; b.a.body.setSolid(false); b.down = 1; war.sense.remove(b.id); }
    hulls.pop(); t.body.setTranslation({ x: 4, y: hf.height(4, 0) + 1, z: 0 }, true); for (const [b, x, z] of [[driver, 6, 4], [man, 40, -58]] as [Bot, number, number][]) { b.down = 0; b.hp = 100; b.a.body.teleport({ x, y: hf.height(x, z) + 0.05, z }); } let held = false; for (let i = 0; i < 40 * 60 && !h.v.dead; i++) { step(); man.hp = 100; if (man.gun === man.tube) held = true; } expect(h.crew || h.v.dead).toBeTruthy(); expect(held).toBe(true); fired += log['Panzerfaust fired'] ?? 0; hits += log['Panzerfaust on t34: through'] ?? 0; console.log(seed, JSON.stringify(log), 'hp', h.v.hp.toFixed(0)); }
  expect(fired).toBeGreaterThan(2); expect(hits).toBeGreaterThan(1);
}, 120000);
