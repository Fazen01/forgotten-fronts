import { expect, test } from 'vitest';
import { models } from './models';
import { Destruction } from '../src/physics/Destruction';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Tank, T26, VICKERS, type TankDef } from '../src/physics/Tank';
import { DT, world } from './world';
/** Drives a tank at a building at full throttle; returns how far it got past the middle, and whether it is still on its tracks. */
async function through(name: string, def: TankDef, a: number, off = 0.8, secs = 14) {
  const ph = await world(), d = new Destruction(ph, new Hitboxes()), s = d.add(models.get(name)!.def, { x: 0, y: -0.03, z: 0 }), R = s.radius + 6, t = new Tank(ph, def, { x: Math.cos(a) * R - Math.sin(a) * off, y: 0.2, z: Math.sin(a) * R + Math.cos(a) * off }, Math.atan2(Math.cos(a), Math.sin(a))); ph.refresh(); for (let i = 0; i < 40; i++) { ph.fixed(DT); d.fixed(DT); }
  let far = -R; t.throttle = 1; for (let i = 0; i < secs * 60 && far < s.radius + 1; i++) { ph.fixed(DT); d.fixed(DT); d.ram(t); const p = t.body.translation(); far = -(p.x * Math.cos(a) + p.z * Math.sin(a)); } const q = t.body.rotation(); return { far, beyond: far > s.radius + 0.9, up: 1 - 2 * (q.x * q.x + q.z * q.z) };
}
test.each(['farmhouse', 'cabin', 'shop', 'church', 'outhouse', 'barn'])('a tank drives up onto the floor of the %s and out on the other side', async (name) => { for (const [k, def] of [T26, VICKERS, T26].entries()) { const r = await through(name, def, k * 1.5708 + 0.06); expect(r.beyond, `side ${k}, got to ${r.far.toFixed(1)}`).toBe(true); expect(r.up).toBeGreaterThan(0.6); } }, 60000);
test.each(['tankstones', 'concrete', 'bunker'])('but %s still stops it', async (name) => { const r = await through(name, T26, 1.5708, 0, 9); expect(r.beyond, `got to ${r.far.toFixed(1)}`).toBe(false); }, 60000);
