import { Tank } from '../src/physics/Tank';
import { RoadNet } from '../src/battle/roads';
import { VEHICLES, Vehicle, type TankKind } from '../src/vehicles/Vehicle';
import { clamp, wrapAngle, yawOf } from '../src/core/math';
import { BASES } from '../src/maps/raate';
import { winterRoad } from '../src/testrange/raate';
import type { Physics } from '../src/physics/Physics';
type P = { x: number; z: number };
/** Ways from the Finnish camp to the Soviet one, by a few places they pass: the stuck column closes the road between them. */
export const WAYS: Record<string, P[]> = { ice: [{ x: -170, z: 40 }, { x: 0, z: 128 }, { x: 140, z: 80 }], hill: [{ x: -170, z: -120 }, { x: -20, z: -168 }, { x: 170, z: -100 }] };
/** Let a vehicle drive one of the ways as the bots do, and say how it went. */
export function drive(ph: Physics, kind: TankKind, way: string, back: boolean) {
  const net = new RoadNet(winterRoad.war!.roads()), stops = [{ x: BASES.fi.x - 6, z: BASES.fi.z + 6 }, ...WAYS[way], { x: BASES.su.x + 8, z: BASES.su.z - 8 }]; if (back) stops.reverse(); const p: P[] = []; for (let i = 1; i < stops.length; i++) { const s = net.path({ x: stops[i - 1].x, y: 0, z: stops[i - 1].z }, stops[i]); if (!s.length) return `no way from ${JSON.stringify(stops[i - 1])}`; p.push(...(i > 1 ? s.slice(1) : s)); }
  const a = p[0], b = p[3], v = new Vehicle(ph, VEHICLES[kind], { x: a.x, y: ph.terrain!.height(a.x, a.z) + 0.1, z: a.z, yaw: yawOf(b.x - a.x, b.z - a.z) }, 9), t = v.tank as Tank; t.engineOn = true; let at = 0, best = 0, stall = 0, s = 0, tilt = 0, spot = ''; const done = (r: string) => { ph.preStep.delete((t as unknown as { step: (dt: number) => void }).step); ph.removeBody(t.body); return r; };
  for (; s < 60 * 260; s++) {
    const o = t.body.translation(); for (let k = at; k < Math.min(p.length, at + 6); k++) if (Math.hypot(p[k].x - o.x, p[k].z - o.z) < Math.hypot(p[at].x - o.x, p[at].z - o.z)) at = k; if (at >= p.length - 3) return done(`ok ${Math.round(s / 60)} s, steepest lean ${Math.round((tilt * 180) / Math.PI)} degrees at ${spot}`); const D = (k: number) => Math.hypot(p[k].x - o.x, p[k].z - o.z), sp = t.speed, ahead = 4 + Math.abs(sp) * 0.5; let k = at; while (k < p.length - 1 && D(k) < ahead) k++; let f = k; while (f < p.length - 1 && D(f) < ahead + 11) f++; const e = wrapAngle(yawOf(p[k].x - o.x, p[k].z - o.z) - t.yaw), bend = Math.max(Math.abs(e), Math.abs(wrapAngle(yawOf(p[f].x - o.x, p[f].z - o.z) - t.yaw))), want = t.def.topSpeed * clamp(1.05 - bend * 1.1, t.def.car ? 0.25 : 0.2, 0.85); t.steer = clamp(-e * 2.4, -1, 1); t.throttle = sp > want * 1.1 ? 0 : want / t.def.topSpeed; t.brake = sp > want * 1.5; ph.fixed(1 / 60);
    const q = t.body.rotation(), lean = Math.acos(clamp(1 - 2 * (q.x * q.x + q.z * q.z), -1, 1)); if (lean > tilt) { tilt = lean; spot = `${o.x.toFixed(0)}, ${o.z.toFixed(0)}`; } if (at > best) { best = at; stall = 0; } else if (++stall > 60 * 9) return done(`STUCK at ${o.x.toFixed(1)}, ${o.z.toFixed(1)} after ${Math.round(s / 60)} s`);
  } return done('too slow');
}
