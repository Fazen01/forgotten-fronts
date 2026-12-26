import { RAPIER, Layer, SOLID } from './Physics';
import type { SurfaceId } from './Heightfield';
import { T26, Tank, cross, dot, rot, type TankDef } from './Tank';
import { approach, clamp, type V3 } from '../core/math';
/** Half a length of the truck between its axles, and where men sit: the driver first, then beside him, then on the two benches. y = where the feet stand. */
export const AXLE = 1.9, SEATS: readonly { x: number; y: number; z: number; yaw: number }[] = [{ x: -0.36, y: -0.12, z: -0.2, yaw: 0 }, { x: 0.36, y: -0.12, z: -0.2, yaw: 0 }, ...[2.12, 1.42, 2.82, 0.72].flatMap((z) => [-1, 1].map((s) => ({ x: s * 0.8, y: 0.17, z, yaw: (s * Math.PI) / 2 })))];
/** Where you stand when you ride along: behind the cab, looking over its roof. */
export const STAND: V3 = { x: 0, y: 0.17, z: 0.66 };
const NONE = { ...T26, armor: { front: 1, side: 1, rear: 1, top: 1, turret: 1 } };
export const ZIS5: TankDef = { ...NONE, name: 'ZIS-5 truck', mass: 3600, half: { x: 1.0, y: 0.5, z: 3 }, gauge: 0.9, wheels: 2, base: AXLE * 2, wheelR: 0.42, rest: 0.3, topSpeed: 14.5, reverse: 4, power: 72000, turnRate: 0, turret: { x: 0, y: 0.95, z: -0.4 }, ring: 0, tall: 0.1, car: { lock: 0.62 } };
export const SISU: TankDef = { ...ZIS5, name: 'Sisu truck', mass: 3500, topSpeed: 15.5, power: 78000 };
/** How much of its speed a truck keeps on each kind of ground, and how well its tyres hold. */
const PACE: Record<SurfaceId, [pace: number, grip: number]> = { 0: [0.5, 0.5], 1: [1, 0.85], 2: [0.6, 0.18], 3: [0.42, 0.5], 4: [0.7, 0.8], 5: [0.68, 0.68], 6: [1, 0.82], 7: [0.55, 0.62], 8: [0.46, 0.55], 9: [0.4, 0.55], 10: [0.74, 0.7], 11: [1, 0.8], 12: [1, 0.82], 13: [0.92, 0.78], 14: [0.55, 0.62], 15: [0.5, 0.6], 16: [0.5, 0.55], 17: [0.88, 0.76], 18: [0.96, 0.8] };
/** A truck on four sprung wheels: it steers with the front ones, leans in bends and is slow off the road. People in it can be hit through its thin sides. */
export class Truck extends Tank {
  /** How far the front wheels are turned, to the right. */ lock = 0; prevLock = 0; /** How hard it just ran into something: metres a second lost at once. */ crash = 0; private was: V3 = { x: 0, y: 0, z: 0 };
  protected override build() {
    const box = (x: number, y: number, z: number, cx: number, cy: number, cz: number, tag: string, mat = 'steel', m = 0.012) => this.shape(RAPIER.ColliderDesc.cuboid(x, y, z), { x: cx, y: cy, z: cz }, m, tag, mat);
    box(0.4, 0.36, 0.6, 0, 0.28, -1.66, 'engine'); box(0.98, 0.2, 0.74, 0, -0.14, -1.86, 'nose', 'tin'); box(0.8, 0.03, 0.55, 0, -0.15, -0.41, 'cab', 'tin'); for (const s of [-1, 1]) { box(0.02, 0.33, 0.54, s * 0.79, 0.19, -0.41, 'cab', 'tin'); box(0.025, 0.28, 1.53, s * 1.05, 0.44, 1.73, 'bed', 'wood'); box(0.16, 0.13, 0.36, s * 0.82, -0.22, 0.72, 'box', 'tin'); }
    box(0.79, 0.33, 0.02, 0, 0.19, -0.955, 'cab', 'tin'); box(0.79, 0.31, 0.008, 0, 0.87, -0.955, 'pane', 'glass', 0.001); box(0.8, 0.66, 0.02, 0, 0.54, 0.135, 'cab', 'tin'); box(0.83, 0.03, 0.62, 0, 1.25, -0.42, 'cab', 'tin'); box(1.04, 0.03, 1.53, 0, 0.13, 1.73, 'bed', 'wood'); box(1.04, 0.4, 0.025, 0, 0.55, 0.21, 'bed', 'wood'); box(1.04, 0.28, 0.025, 0, 0.44, 3.27, 'bed', 'wood'); box(0.45, 0.12, 2.6, 0, -0.18, 0.4, 'frame'); box(0.98, 0.2, 0.42, 0, -0.32, AXLE, 'axle');
    const d = this.def; for (const side of [-1, 1] as const) for (const z of [-AXLE, AXLE]) this.wheels.push({ side, at: { x: side * (z < 0 ? 0.74 : 0.8), y: -0.333, z }, len: d.rest / 2, contact: false });
  }
  protected override drive(dt: number) {
    const { body: b, def: d } = this, q = b.rotation(), pos = b.translation(), lv = b.linvel(), av = b.angvel(), com = b.worldCom(), up = rot(q, { x: 0, y: 1, z: 0 }), fwd = rot(q, { x: 0, y: 0, z: -1 }), right = rot(q, { x: 1, y: 0, z: 0 }), M = d.mass, n = this.wheels.length, load = (M * 9.81) / n, sp = this.speed, land = this.ph.terrain;
    // a hard stop against a wall or tree
    const lost = Math.hypot(this.was.x, this.was.z) - Math.hypot(lv.x, lv.z); this.crash = lost > 2.2 ? lost : 0; this.was = { x: lv.x, y: lv.y, z: lv.z };
    const lim = Math.min(d.car!.lock, Math.atan((d.base * 5.2) / Math.max(1, sp * sp))); this.prevLock = this.lock; this.lock = approach(this.lock, clamp(this.steer, -1, 1) * lim, dt * (Math.abs(this.steer) < 0.1 ? 1.9 : 1.25));
    let pace = 0, drag = 0; for (const w of this.wheels) { const p = this.world({ ...w.at, y: -0.9 }), s = PACE[land ? land.surface(p.x, p.z) : 1]; pace += s[0] / n; } const gas = this.engineOn && this.vigour > 0 && !this.brake ? this.throttle : 0, want = gas * (gas >= 0 ? d.topSpeed * pace : d.reverse) * (0.25 + 0.75 * this.vigour), turnBack = gas && Math.sign(gas) !== Math.sign(sp) && Math.abs(sp) > 0.6, halt = this.brake || !!turnBack;
    if (gas && !turnBack) { const e = want - sp; drag = Math.abs(want) >= Math.abs(sp) ? clamp(e * 2.4, -1, 1) * Math.min(3.4, (d.power * this.vigour) / M / Math.max(2.5, Math.abs(sp))) : clamp(e, -2.6, 2.6); } else if (!halt) drag = -clamp(sp * 1.5, -1, 1) * (0.7 + (1 - pace) * 2.4);
    this.track.l = this.track.r = halt && Math.abs(sp) > 1 ? sp * 0.35 : sp; this.roll.l += this.track.l * dt; this.roll.r += this.track.r * dt; const f = Math.abs(sp) / d.topSpeed, gear = f < 0.16 ? f / 0.16 : f < 0.36 ? 0.35 + ((f - 0.16) / 0.2) * 0.65 : f < 0.64 ? 0.4 + ((f - 0.36) / 0.28) * 0.6 : 0.45 + ((f - 0.64) / 0.36) * 0.55; this.rpm = approach(this.rpm, this.engineOn ? clamp(0.2 + 0.62 * gear + Math.abs(gas) * 0.18, 0, 1) : 0, dt * 1.3);
    const reach = d.rest + d.wheelR, k = (load / d.rest) * 2.1, c = 2 * 0.6 * Math.sqrt(k * (M / n)); let feet = 0; const hits = this.wheels.map((w) => { const r = rot(q, w.at), o = { x: pos.x + r.x, y: pos.y + r.y, z: pos.z + r.z }, h = this.ph.cast(o, { x: -up.x, y: -up.y, z: -up.z }, reach + 0.12, SOLID & ~Layer.Vehicle, b); w.contact = !!h && h.normal.y > 0.2; if (w.contact) feet++; return { w, o, h }; });
    for (const { w, o, h } of hits) {
      if (!h || !w.contact) { w.len = approach(w.len, d.rest + 0.06, dt * 2); continue; } w.len = clamp(h.dist - d.wheelR, 0.02, d.rest + 0.06);
      const arm = { x: o.x - com.x, y: o.y - com.y, z: o.z - com.z }, va = cross(av, arm), vp = { x: lv.x + va.x, y: lv.y + va.y, z: lv.z + va.z }, comp = d.rest + 0.04 - w.len; let F = k * comp - c * dot(vp, up); if (w.len < 0.07) F += k * (0.07 - w.len) * 8; F = clamp(F, 0, load * 5);
      const a = w.at.z < 0 ? this.lock : 0, s = Math.sin(a), cs = Math.cos(a), dir = { x: fwd.x * cs + right.x * s, y: fwd.y * cs + right.y * s, z: fwd.z * cs + right.z * s }, nn = h.normal, t = dot(dir, nn), g0 = { x: dir.x - nn.x * t, y: dir.y - nn.y * t, z: dir.z - nn.z * t }, l = Math.hypot(g0.x, g0.y, g0.z) || 1, gf = { x: g0.x / l, y: g0.y / l, z: g0.z / l }, gs = cross(gf, nn), pt = h.point, a2 = { x: pt.x - com.x, y: pt.y - com.y, z: pt.z - com.z }, vb = cross(av, a2), vc = { x: lv.x + vb.x, y: lv.y + vb.y, z: lv.z + vb.z };
      const mu = land && h.info?.tag === 'terrain' ? PACE[land.surface(pt.x, pt.z)][1] : 0.8, most = Math.max(mu, 0.42) * F * dt, vf = dot(vc, gf), m = M / n, parked = !gas && Math.abs(sp) < 0.5; let jl = halt || parked ? -vf * m * (parked ? 0.5 : 1) : (drag * M * dt) / Math.max(1, feet), js = -dot(vc, gs) * m * 0.42; const e = Math.hypot(jl, js); if (e > most) { jl *= most / e; js *= most / e; }
      const at = { x: pt.x + up.x * 0.42, y: pt.y + up.y * 0.42, z: pt.z + up.z * 0.42 }; b.applyImpulseAtPoint({ x: up.x * F * dt, y: up.y * F * dt, z: up.z * F * dt }, o, true); b.applyImpulseAtPoint({ x: gf.x * jl + gs.x * js, y: gf.y * jl + gs.y * js, z: gf.z * jl + gs.z * js }, at, true);
    }
    // never stuck with the bumper in a bank or the tail hanging on an edge: the ground pushes the ends up
    if (land && up.y > 0.3) for (const s of [-1, 1]) for (const e of [-2.6, 3.1]) { const r = rot(q, { x: s * 0.8, y: -0.5, z: e }), p = { x: pos.x + r.x, y: pos.y + r.y, z: pos.z + r.z }, pen = land.height(p.x, p.z) + 0.05 - p.y; if (pen <= 0 || pen > 1.2) continue; const nn = land.normal(p.x, p.z), ar = { x: p.x - com.x, y: p.y - com.y, z: p.z - com.z }, va = cross(av, ar), v = { x: lv.x + va.x, y: lv.y + va.y, z: lv.z + va.z }, F = clamp((M * 9.81 * 0.6 * pen) / 0.2 - dot(v, nn) * M * 1.4, 0, M * 9.81); b.applyImpulseAtPoint({ x: nn.x * F * dt, y: nn.y * F * dt, z: nn.z * F * dt }, p, true); }
    this.right(dt, up, fwd, av);
  }
  override put(at: V3, yaw: number) { super.put(at, yaw); this.lock = this.prevLock = 0; this.was = { x: 0, y: 0, z: 0 }; }
  override gap(p: V3) { const l = this.local(p), out = (v: number, a: number, b: number) => Math.max(a - v, 0, v - b); return Math.hypot(out(l.x, -1.04, 1.04), out(l.y, -0.7, l.z < -1 ? 0.65 : l.z < 0.15 ? 1.28 : 0.72), out(l.z, -2.62, 3.28)); }
  /** Place of a seat in the world. */
  seat(i: number): V3 { return this.world(SEATS[i]); }
}
