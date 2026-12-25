import { Tank, T26, type TankDef } from '../src/physics/Tank';
import type { Physics } from '../src/physics/Physics';
import { clamp, wrapAngle, yawOf } from '../src/core/math';
import { TANK_ROUTES, type MapData } from '../src/maps/honkajarvi';
/** Let a tank follow a route and say how it went. 'ok 71 s' or where it got stuck. */
export function drive(ph: Physics, m: MapData, route: string, back: boolean, def: TankDef = T26) {
  let p = TANK_ROUTES[route].flatMap(([n]) => m.roads[n].map((k) => ({ x: k.x, z: k.z }))); if (route !== 'middle') { const near = (q: { x: number; z: number }, l: { x: number; z: number }[]) => l.reduce((b, k, i) => (Math.hypot(k.x - q.x, k.z - q.z) < Math.hypot(l[b].x - q.x, l[b].z - q.z) ? i : b), 0); p = [...m.roads.south.slice(12, near(p[0], m.roads.south)), ...p, ...m.roads.north.slice(near(p[p.length - 1], m.roads.north), -12)]; } else p = p.slice(12, -12); if (back) p.reverse();
  const a = p[0], b = p[6], t = new Tank(ph, def, { x: a.x, y: ph.terrain!.height(a.x, a.z) + 0.1, z: a.z }, yawOf(b.x - a.x, b.z - a.z)); let at = 0, best = 0, stall = 0, s = 0, tilt = 0, spot = ''; const done = (r: string) => { ph.preStep.delete((t as unknown as { step: (dt: number) => void }).step); ph.removeBody(t.body); return r; };
  for (; s < 60 * 240; s++) {
    const o = t.body.translation(); for (let k = at; k < Math.min(p.length, at + 14); k++) if (Math.hypot(p[k].x - o.x, p[k].z - o.z) < Math.hypot(p[at].x - o.x, p[at].z - o.z)) at = k; if (at >= p.length - 5) return done(`ok ${Math.round(s / 60)} s, steepest lean ${Math.round((tilt * 180) / Math.PI)} degrees at ${spot}`); const c = p[Math.min(p.length - 1, at + 8)], e = wrapAngle(yawOf(c.x - o.x, c.z - o.z) - t.yaw); t.steer = clamp(-e * 2.4, -1, 1); t.throttle = Math.abs(e) > 0.9 ? 0.25 : Math.abs(e) > 0.35 ? 0.6 : 1; ph.fixed(1 / 60);
    const q = t.body.rotation(); const lean = Math.acos(clamp(1 - 2 * (q.x * q.x + q.z * q.z), -1, 1)); if (lean > tilt) { tilt = lean; spot = `${o.x.toFixed(0)}, ${o.z.toFixed(0)}`; } if (at > best) { best = at; stall = 0; } else if (++stall > 60 * 9) return done(`STUCK at ${o.x.toFixed(1)}, ${o.z.toFixed(1)} after ${Math.round(s / 60)} s`);
  } return done('too slow');
}
