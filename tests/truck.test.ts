import { describe, expect, it } from 'vitest';
import type { SurfaceId } from '../src/physics/Heightfield';
import { world as ground } from './world';
import { Vehicle, VEHICLES } from '../src/vehicles/Vehicle';
import type { Truck } from '../src/physics/Truck';
async function world(h: (x: number, z: number) => number, surface: SurfaceId = 6, yaw = 0, at = { x: 0, z: 0 }) {
  const ph = await ground(h, surface, 256), v = new Vehicle(ph, VEHICLES.zis5, { x: at.x, y: h(at.x, at.z), z: at.z, yaw }, 3), t = v.tank as Truck; const run = (sec: number, gas = 0, steer = 0, brake = false) => { t.engineOn = true; for (let i = 0; i < sec * 60; i++) { t.throttle = gas; t.steer = steer; t.brake = brake; v.step(1 / 60, { fire: false, pick: null, reload: false }); ph.fixed(1 / 60); } }; return { ph, v, t, run, at: () => t.body.translation() };
}
describe('truck', () => {
  it('stands still at the right height, also on a slope', async () => {
    const w = await world(() => 0); w.run(2, 0, 0, true); expect(Math.abs(w.at().y - 0.95)).toBeLessThan(0.08); expect(Math.hypot(w.at().x, w.at().z)).toBeLessThan(0.1);
    const s = await world((_, z) => z * 0.2); s.run(1, 0, 0, true); const a = { ...s.at() }; s.run(4, 0, 0, true); expect(Math.hypot(s.at().x - a.x, s.at().z - a.z)).toBeLessThan(0.4);
  });
  it('gets up to speed on a road and is much slower on a field', async () => {
    const a = await world(() => 0, 6, 0, { x: 0, z: 110 }); a.run(3, 1); expect(a.t.speed).toBeGreaterThan(6); a.run(9, 1); expect(a.t.speed).toBeGreaterThan(12); expect(a.t.speed).toBeLessThan(15.5);
    const b = await world(() => 0, 8, 0, { x: 0, z: 110 }); b.run(10, 1); expect(b.t.speed).toBeGreaterThan(4); expect(b.t.speed).toBeLessThan(8);
  });
  it('stops quickly, and backs up', async () => { const w = await world(() => 0, 6, 0, { x: 0, z: 110 }); w.run(9, 1); const z = w.at().z; w.run(3, 0, 0, true); expect(Math.abs(w.t.speed)).toBeLessThan(0.3); expect(z - w.at().z).toBeLessThan(18); w.run(4, -1); expect(w.t.speed).toBeLessThan(-2.5); });
  it('turns to the side you steer, and does not fall over at full speed', async () => {
    const w = await world(() => 0, 6, 0, { x: 0, z: 40 }); w.run(2.5, 0.4, 0); w.run(4, 0.4, 1); expect(w.at().x).toBeGreaterThan(4); const f = await world(() => 0, 6, 0, { x: 0, z: 110 }); f.run(9, 1); f.run(4, 1, -1); const up = f.t.world({ x: 0, y: 1, z: 0 }).y - f.at().y; expect(up).toBeGreaterThan(0.93); expect(f.at().x).toBeLessThan(-8);
  });
  it('turns round in a small place', async () => { const w = await world(() => 0, 6); w.run(1, 0.35, 1); let turned = 0, last = w.t.yaw; for (let i = 0; i < 12 * 10; i++) { w.run(0.1, 0.35, 1); const d = w.t.yaw - last; turned += Math.atan2(Math.sin(d), Math.cos(d)); last = w.t.yaw; } expect(Math.abs(turned)).toBeGreaterThan(3); });
  it('climbs hills and gets out of ditches', async () => {
    const hill = await world((_, z) => Math.max(0, Math.min(14, (40 - z) * 0.28)), 5, 0, { x: 0, z: 60 }); hill.run(24, 1); expect(hill.at().y).toBeGreaterThan(12);
    for (const [deep, wide] of [[0.7, 2.2], [1.1, 3.5], [1.6, 6]]) { const d = await world((_, z) => -deep * Math.max(0, 1 - Math.abs(z) / wide), 5, 0, { x: 0, z: 14 }); d.run(16, 1); expect(d.at().z, `ditch ${deep}`).toBeLessThan(-wide - 2); }
  });
  it('is stopped by a wall and hurt by it, and wears out under fire', async () => {
    const w = await world(() => 0, 6, 0, { x: 0, z: 60 }); w.ph.addBox({ x: 0, y: 2, z: 0 }, { x: 8, y: 3, z: 0.4 }, { material: 'concrete' }); w.run(10, 1); expect(w.at().z).toBeGreaterThan(2.3); expect(w.v.hp).toBeLessThan(75); expect(w.v.dead).toBe(false);
    for (let i = 0; i < 200 && !w.v.dead; i++) w.v.pierced('engine', 3400, VEHICLES.t26.mg); expect(w.v.dead).toBe(true);
  });
  it('rolls back onto its wheels', async () => { const w = await world(() => 0); w.t.body.setTranslation({ x: 0, y: 1.3, z: 0 }, true); w.t.body.setRotation({ x: 0, y: 0, z: Math.SQRT1_2, w: Math.SQRT1_2 }, true); w.run(12, 1); expect(w.t.world({ x: 0, y: 1, z: 0 }).y - w.at().y).toBeGreaterThan(0.8); });
});
