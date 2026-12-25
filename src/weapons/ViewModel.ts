import * as THREE from 'three';
import { clamp, clamp01, damp, DEG, smoothstep } from '../core/math';
import { between, sample, shown, type Clip } from './clips';
import type { Item } from './Arsenal';
import { Arm } from './Arms';
import type { Armoury, GunModel } from './Armoury';
import type { Kind, Nation } from './defs';
/** What the body does right now, as far as it shows in the hands. */
export interface BodyState { speed: number; stride: number; sprint: boolean; air: boolean; low: boolean; rested: boolean; /** Turning since the last frame, radians. */ yaw: number; pitch: number; /** Offset between the view and where the shot goes. */ off: { yaw: number; pitch: number }; lean: number; /** Something solid right in front of the muzzle, 0 to 1. */ wall: number; trigger: boolean; fov: number }
interface Pose { p: [number, number, number]; r: [number, number, number] }
const HIP: Record<Kind, Pose> = { rifle: { p: [0.09, -0.122, -0.235], r: [1.5, 3, 0] }, smg: { p: [0.094, -0.122, -0.25], r: [1.5, 4, -2] }, lmg: { p: [0.105, -0.155, -0.21], r: [1, 3, 0] }, at: { p: [0.115, -0.16, -0.12], r: [0.5, 2, 0] }, pistol: { p: [0.072, -0.098, -0.36], r: [2, 3, 0] }, tube: { p: [0.13, -0.1, -0.17], r: [2.5, 2, 0] } }, RUN: Record<Kind, Pose> = { rifle: { p: [0.03, -0.17, -0.2], r: [10, 44, 16] }, smg: { p: [0.02, -0.16, -0.21], r: [8, 46, 18] }, lmg: { p: [0.03, -0.2, -0.18], r: [4, 42, 14] }, at: { p: [0.06, -0.24, -0.12], r: [-4, 30, 10] }, pistol: { p: [0.09, -0.16, -0.3], r: [42, 14, 6] }, tube: { p: [0.09, -0.2, -0.14], r: [14, 34, 10] } };
/** Project the player's aim through the world camera, including its roll, into the view camera. */
function sightOffset(cam: THREE.Quaternion, s: BodyState, match: number) {
  const aim = new THREE.Euler().setFromQuaternion(cam, 'YXZ');
  aim.x += s.off.pitch; aim.y += s.off.yaw; aim.z = 0;
  const forward = new THREE.Vector3(0, 0, -1), ray = forward.clone().applyEuler(aim).applyQuaternion(cam.clone().invert());
  ray.x *= match; ray.y *= match;
  return new THREE.Quaternion().setFromUnitVectors(forward, ray.normalize());
}
const READY: Pose = { p: [0.104, -0.115, -0.261], r: [1.15, 5.3, -5] }, CARRY: Pose = { p: [0.062, -0.163, -0.255], r: [7, 37, 12] };
/** Distance from the eye to the rear sight. */
const EYE: Record<Kind, number> = { rifle: 0.36, smg: 0.34, lmg: 0.33, at: 0.33, pistol: 0.52, tube: 0.34 }, THROWN: Pose = { p: [0.15, -0.165, -0.36], r: [62, 10, 4] }, MINE: Pose = { p: [0.01, -0.232, -0.47], r: [15, 0, 0] }, BAG: Pose = { p: [0.17, -0.2, -0.36], r: [8, 12, 0] }, AWAY = { R: new THREE.Matrix4().compose(new THREE.Vector3(0.2, -0.5, -0.12), new THREE.Quaternion().setFromEuler(new THREE.Euler(0.5, 0, 0)), new THREE.Vector3(1, 1, 1)), L: new THREE.Matrix4().compose(new THREE.Vector3(-0.2, -0.5, -0.14), new THREE.Quaternion().setFromEuler(new THREE.Euler(0.5, 0, 0)), new THREE.Vector3(1, 1, 1)) }, SOFT = [20, 25, 12, 0, 24, 28, 14, 0, 28, 30, 16, 0, 32, 32, 18, 0, 8, 0, 10, 10];
class Spring { x = 0; v = 0; constructor(private k: number, private c: number) {} hit(v: number) { this.v += v; } step(dt: number, to = 0) { this.v += ((to - this.x) * this.k - this.v * this.c) * dt; this.x += this.v * dt; } }
const rot = (r: ArrayLike<number>, i = 0) => new THREE.Quaternion().setFromEuler(new THREE.Euler(r[i] * DEG, r[i + 1] * DEG, r[i + 2] * DEG, 'YXZ')), vec = (p: ArrayLike<number>, i = 0) => new THREE.Vector3(p[i], p[i + 1], p[i + 2]), ONE = new THREE.Vector3(1, 1, 1);
/** The weapon and gloved arms you see in first person: movements, weight, recoil and sights that point exactly where the shot goes. */
export class ViewModel {
  /** Follows the camera's turning; everything inside is in camera space. */ readonly root = new THREE.Group(); private holder = new THREE.Group(); private model: GunModel | null = null; private arms: { R: Arm; L: Arm } | null = null; private fabric?: THREE.Material; private models = new Map<string, GunModel>(); private fresh = false; private flash = new THREE.PointLight('#ffb878', 0, 3.2, 1.6); private flashT = 0; private lag = { x: new Spring(150, 17), y: new Spring(150, 17), r: new Spring(110, 13) }; private rec = { z: new Spring(260, 22), up: new Spring(230, 19), yaw: new Spring(200, 17), roll: new Spring(210, 15), y: new Spring(180, 18) }; private run = 0; private wall = 0; private bob = 0; private air = 0; private low = 0; private rest = 0; private finger = 0; private time = 0; private ads: { p: THREE.Vector3; q: THREE.Quaternion } | null = null; private want = ''; private buf = [0, 0, 0, 0, 0, 0]; private M = new THREE.Matrix4(); private H = { R: new THREE.Matrix4(), L: new THREE.Matrix4() }; /** Vertical field of view for this layer. */ fov = 58; visible = true; /** Muzzle and ejection opening in camera space, already matched to the wider view of the world. */ readonly muzzle = new THREE.Vector3(); readonly eject = new THREE.Vector3(); readonly q = new THREE.Quaternion();
  constructor(readonly store: Armoury, view: THREE.Scene) { this.root.add(this.holder, this.flash); view.add(this.root); }
  /** Load an outfit off screen. Switch both hands and the held model together, even mid-reload. */
  async equip(n: Nation, ids: string[], fresh: boolean, current: () => string) {
    const [s, models] = await Promise.all([this.store.arms(n, fresh), Promise.all(ids.map((id) => this.store.gun(id, fresh)))]);
    if (this.fabric !== s.mat) {
      const R = new Arm(s.scene, s.mat, 'R'), L = new Arm(s.scene, s.mat, 'L');
      this.arms?.R.dispose(); this.arms?.L.dispose(); this.arms = { R, L }; this.fabric = s.mat;
      this.root.add(R.group, L.group);
    }
    this.fresh = fresh; this.models = new Map(models.map((m) => [m.id, m]));
    this.show(current());
  }
  /** Take a weapon already loaded with the kit. */
  show(id: string) { this.want = id; const m = this.models.get(id); if (!m || this.model === m) return; this.model?.root.removeFromParent(); this.model = m; this.holder.add(m.root); const { eye, front } = m.marks; this.ads = null; if (eye && front) { const d = front.clone().sub(eye).normalize(); this.ads = { p: eye, q: new THREE.Quaternion().setFromUnitVectors(d, new THREE.Vector3(0, 0, -1)) }; } }
  get ready() { return this.model?.id === this.want && !!this.arms; }
  /** A shot: the gun jumps back into the shoulder. */
  fire(k: number, aim: number, kind: Kind) { const a = 1 - aim * 0.62, s = kind === 'pistol' ? 0.6 : 1, r = () => Math.random() * 2 - 1; this.rec.z.hit((0.35 + k * 0.26) * s); this.rec.up.hit((0.3 + k * 0.62) * a * (kind === 'pistol' ? 2.1 : 1)); this.rec.yaw.hit(r() * (0.18 + k * 0.2) * a); this.rec.roll.hit(r() * (0.5 + k * 0.45)); this.rec.y.hit(k * 0.035); this.flashT = 0.05; }
  bump(z: number, up: number) { this.rec.z.hit(z); this.rec.up.hit(up); }
  private piece(c: Clip | null, t: number) { const m = this.model!; for (const [n, p] of m.parts) { const k = c?.parts[n]; if (k) { sample(k, t, this.buf); p.o.position.set(p.home.x + this.buf[0], p.home.y + this.buf[1], p.home.z + this.buf[2]); p.o.quaternion.copy(p.rot).multiply(rot(this.buf, 3)); } else { p.o.position.copy(p.home); p.o.quaternion.copy(p.rot); } p.o.visible = n === 'clip' || n === 'round' ? !!c && shown(c, n, t, false) : c ? shown(c, n, t, true) : !(this.empty && n === 'mag'); } }
  /** A tube that has been fired has nothing at its end. */ private empty = false;
  /** Camera-space matrix and finger angles of a hold. */
  private grip(n: string, side: 'R' | 'L', M: THREE.Matrix4, out: THREE.Matrix4): number[] {
    const g = this.model!.grips[n]; if (!g || n === 'away') { out.copy(AWAY[side]); return SOFT; } if (!g.on) { out.multiplyMatrices(M, g.m); return g.pose; } const p = this.model!.parts.get(g.on)!, L = new THREE.Matrix4().compose(p.o.position, p.o.quaternion, ONE); out.multiplyMatrices(M, L).multiply(g.m);
    if (g.on === 'bolt' && p.o.quaternion.angleTo(p.rot) > 0.01) { const free = new THREE.Matrix4().compose(p.o.position, p.rot, ONE), q = new THREE.Quaternion().setFromRotationMatrix(out), b = new THREE.Quaternion().setFromRotationMatrix(free.premultiply(M).multiply(g.m)), keep = this.fresh && this.model!.id === 'm2830' ? new THREE.Vector3(0.05, -0.0025, -0.001).applyMatrix4(g.m.clone().invert()) : new THREE.Vector3(-0.02, -0.04, -0.1), at = keep.clone().applyMatrix4(out); q.slerp(b, 0.6); const o = at.sub(keep.applyQuaternion(q)); out.compose(o, q, ONE); } return g.pose; // the hand rolls less than the handle it turns
  }
  frame(dt: number, cam: THREE.Quaternion, item: Item, s: BodyState) {
    this.root.quaternion.copy(cam); this.root.visible = this.visible && !!this.model && !!this.arms; if (!this.root.visible) return; this.time += dt; dt = Math.min(dt, 0.05); const m = this.model!, gun = item.kind === 'gun' ? item.w : null, kind: Kind = gun?.def.kind ?? 'pistol', act = m.id === item.id ? item.w.act : null, c = act?.clip ?? null, t = act?.t ?? 0, aim = gun?.aim ?? 0, a = smoothstep(0, 1, aim);
    const revised = this.fresh && m.id === 'm2830', free = revised ? 1 - a : 1;
    this.run = damp(this.run, s.sprint ? 1 : 0, s.sprint ? 7 : 11, dt); this.wall = damp(this.wall, gun && kind !== 'pistol' && a < 0.3 ? s.wall : 0, 9, dt); this.bob = damp(this.bob, s.air ? 0 : Math.min(1, s.speed / 5), 8, dt); this.air = damp(this.air, s.air ? 1 : 0, 6, dt); this.low = damp(this.low, s.low ? 1 : 0, 7, dt); this.rest = damp(this.rest, s.rested ? 1 : 0, 7, dt); this.finger = damp(this.finger, s.trigger && (!act || act.name === 'held') ? 1 : 0, 30, dt);
    const turn = clamp(s.yaw / Math.max(dt, 0.004), -7, 7), tilt = clamp(s.pitch / Math.max(dt, 0.004), -7, 7), soft = 1 - a * 0.8, heavy = kind === 'pistol' ? 0.7 : kind === 'lmg' || kind === 'at' ? 1.4 : 1; for (let n = Math.max(1, Math.ceil(dt / 0.006)), h = dt / n, i = 0; i < n; i++) { this.lag.x.step(h, turn * 0.013 * soft * heavy); this.lag.y.step(h, tilt * 0.011 * soft * heavy); this.lag.r.step(h, turn * 0.016 * soft * heavy); for (const r of Object.values(this.rec)) r.step(h); }
    const run = this.run * (c && act!.name !== 'draw' ? 0.35 : 1), base = revised ? READY : gun ? HIP[kind] : m.grips.fore ? MINE : m.id === 'satchel' ? BAG : THROWN, R = revised ? CARRY : gun ? RUN[kind] : { p: [base.p[0], base.p[1] - 0.06, base.p[2] + 0.04], r: base.r } as Pose, ph = s.stride * (s.sprint ? 2.33 : 3.3), k = this.bob * (1 - a * 0.88), sn = Math.sin(ph), cs = Math.cos(ph), breathe = Math.sin(this.time * 1.7) * 0.0022 * (1 - a * 0.9);
    const pos = vec(base.p).lerp(vec(R.p), run), q = rot(base.r).slerp(rot(R.r), run); pos.y += -this.low * 0.012 * (1 - a) + this.air * 0.02 + breathe - this.wall * 0.05; pos.z += this.wall * 0.12; q.multiply(rot([this.wall * 34, this.wall * 16, 0]));
    if (gun && this.ads && !gun.def.scope) { const w = a, p2 = this.ads.p.clone().applyQuaternion(this.ads.q).negate(); p2.z -= gun.def.load === 'breech' ? 0.19 : revised ? 0.385 : EYE[kind]; pos.lerp(p2, w); q.slerp(this.ads.q, w); const arc = Math.sin(w * Math.PI); pos.y -= arc * (revised ? 0.006 : 0.012); q.multiply(rot([arc * -1.5, 0, arc * (revised ? -2 : -5)])); } else if (gun?.def.scope) { const e = m.marks.scope ?? this.ads!.p, p2 = e.clone().negate(); p2.z -= 0.055; pos.lerp(p2, a); q.slerp(new THREE.Quaternion(), a); }
    // walking and running swing the weapon in a lying eight
    if (revised) {
      // The rifle trails the shoulder. Round off each footfall, including the change into a sprint.
      const sway = this.bob * free * (1 + run * 0.8), rise = Math.sin(2 * ph - 1.15);
      pos.x += (cs * 0.007 + sn * 0.002) * sway + Math.sin(this.time * 0.85) * 0.0012 * free;
      pos.y += (rise * 0.0048 + sn * 0.0011) * sway;
      pos.z += Math.sin(2 * ph - 0.5) * 0.0028 * sway;
      q.multiply(rot([rise * 0.42 * sway, (cs * 0.68 - sn * 0.21) * sway, (cs + sn * 0.38) * sway - s.lean * 4 * free]));
    } else {
      const w1 = k * (1 + run * 1.7) * (kind === 'pistol' ? 0.8 : 1); pos.x += cs * 0.0085 * w1; pos.y += Math.abs(sn) * 0.0115 * w1 - 0.006 * w1; pos.z += sn * 0.003 * w1; q.multiply(rot([Math.abs(sn) * 1.1 * w1, cs * 1.2 * w1, cs * 1.5 * w1 - s.lean * 4 * (1 - a)]));
    }
    const lag = revised ? 0.78 * free : 1;
    pos.x += this.lag.x.x * 0.55 * lag; pos.y -= this.lag.y.x * 0.5 * lag; const swing = new THREE.Quaternion().setFromEuler(new THREE.Euler(-this.lag.y.x * 1.15 * lag, -this.lag.x.x * 1.3 * lag, this.lag.r.x * 1.1 * lag, 'YXZ'));
    this.fov = 58 - a * (gun?.def.scope ? 16 : kind === 'pistol' ? 10 : 20); const match = Math.tan((this.fov * DEG) / 2) / Math.tan((s.fov * DEG) / 2), off = revised && a > 0 ? sightOffset(cam, s, match) : new THREE.Quaternion().setFromEuler(new THREE.Euler(s.off.pitch * match, s.off.yaw * match, 0, 'YXZ'));
    this.M.compose(pos, q, ONE).premultiply(new THREE.Matrix4().makeRotationFromQuaternion(swing.multiply(off))); if (c) { sample(c.gun, t, this.buf); const calm = act!.name === 'cycle' ? 1 - a * 0.45 : 1, b = this.buf; this.M.multiply(new THREE.Matrix4().compose(new THREE.Vector3(b[0] * calm, b[1] * calm, b[2] * calm), rot([b[3] * calm, b[4] * calm, b[5] * calm]), ONE)); }
    if (revised && c) {
      // Small wrist arc, independent of the animation's clock and events.
      const phase = t / c.dur, arc = Math.sin(Math.PI * phase), draw = act!.name === 'draw' || act!.name === 'holster';
      const load = act!.name === 'loadEmpty' || act!.name === 'open' || act!.name === 'close' || act!.name === 'one' || act!.name === 'closeAfterClip';
      if (draw || load) {
        const amount = draw ? arc : clamp01(this.buf[3] / 18);
        this.M.multiply(new THREE.Matrix4().compose(new THREE.Vector3(-0.012 * amount, (draw ? -0.015 : -0.007) * amount, 0.012 * amount), rot([0, (draw ? 3 : -2) * amount, (draw ? -9 : 6) * amount]), ONE));
      }
    }
    const r = this.rec, butt = new THREE.Vector3(0, -0.07, kind === 'pistol' ? 0.12 : 0.37); this.M.multiply(new THREE.Matrix4().makeTranslation(butt.x, butt.y + r.y.x * free, butt.z + r.z.x * (revised ? 0.76 : 0.6))).multiply(new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion().setFromEuler(new THREE.Euler(r.up.x * (revised ? 0.64 * free : 0.8), r.yaw.x * 0.6 * free, r.roll.x * 0.7 * free)))).multiply(new THREE.Matrix4().makeTranslation(-butt.x, -butt.y, -butt.z));
    this.empty = gun?.def.load === 'tube' && !gun.rounds; this.piece(c, t); const gone = c?.ev.find((e) => e[1] === 'let'); m.root.visible = !(gone && t >= gone[0]); const bolt = m.parts.get('bolt'); if (gun && bolt && !c?.parts.bolt) { bolt.o.position.z += (gun.def.mode === 'bolt' ? 0 : gun.def.kind === 'pistol' ? (gun.rounds ? Math.max(0, Math.sin(clamp01(1 - (this.flashT + 0.03) / 0.08) * Math.PI)) * (this.flashT > -0.05 ? 0.03 : 0) : 0.03) : this.flashT > -0.03 ? 0.05 * clamp01((this.flashT + 0.03) / 0.08) : 0); } const tr = m.parts.get('trigger'); if (tr) tr.o.quaternion.copy(tr.rot).multiply(rot([-14 * this.finger, 0, 0]));
    const bp = m.parts.get('bipod'); if (bp && (kind !== 'at' || gun?.def.load === 'breech')) { bp.o.quaternion.copy(bp.rot).multiply(rot([82 * (1 - this.rest), 0, 0])); bp.o.scale.x = 0.3 + 0.7 * this.rest; } this.M.decompose(this.holder.position, this.holder.quaternion, this.holder.scale);
    const arms = this.arms!; for (const side of ['R', 'L'] as const) { const track = c?.[side] ?? [[0, side === 'R' ? 'hold' : gun || m.grips.fore ? 'fore' : 'away'] as [number, string]], [g0, g1, f] = between(track, t), H = this.H[side], pose = [...this.grip(g0, side, this.M, H)]; if (f > 0) { const B = new THREE.Matrix4(), p1 = this.grip(g1, side, this.M, B), pa = new THREE.Vector3(), qa = new THREE.Quaternion(), pb = new THREE.Vector3(), qb = new THREE.Quaternion(), z = new THREE.Vector3(); H.decompose(pa, qa, z); B.decompose(pb, qb, z); const arc = Math.sin(f * Math.PI) * Math.min(0.06, pa.distanceTo(pb) * 0.28), ease = Math.sin(f * Math.PI); pa.lerp(pb, f); pa.y += arc * (revised && side === 'R' && (g0 === 'hold' || g1 === 'hold') ? 0.6 : -0.5); pa.x += (side === 'R' ? 1 : -1) * arc * 0.8; H.compose(pa, qa.slerp(qb, f), ONE); for (let i = 0; i < 20; i++) pose[i] = (pose[i] + (p1[i] - pose[i]) * f) * (1 - ease * 0.35 * (i < 16 ? 1 : 0.4)); }
      if (side === 'R' && g0 === 'hold' && gun) { pose[1] += this.finger * (revised ? 4 : 9); pose[2] += this.finger * (revised ? 2 : 6); } const arm = arms[side]; arm.shoulder.set(side === 'R' ? 0.19 : -0.15, side === 'R' ? -0.3 : -0.42, side === 'R' ? 0.1 : -0.04); arm.set(H, pose, new THREE.Vector3(side === 'R' ? 0.75 : -0.75, -1, 0.25)); }
    const wide = Math.tan((s.fov * DEG) / 2) / Math.tan((this.fov * DEG) / 2), out = (n: string, v: THREE.Vector3) => { v.copy(m.marks[n] ?? new THREE.Vector3()).applyMatrix4(this.M); v.x *= wide; v.y *= wide; }; out('muzzle', this.muzzle); out('eject', this.eject); this.q.setFromRotationMatrix(this.M);
    this.flashT = Math.max(-1, this.flashT - dt); this.flash.intensity = this.flashT > 0 ? 3.4 * (this.flashT / 0.05) : 0; if (m.marks.muzzle) this.flash.position.copy(m.marks.muzzle).applyMatrix4(this.M).add(new THREE.Vector3(0, 0.03, -0.05));
  }
}
