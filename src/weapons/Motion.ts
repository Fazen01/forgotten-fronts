import * as THREE from 'three';
import { clamp, damp, DEG, smoothstep } from '../core/math';
import type { Kind } from './defs';
/** What the body does right now, as far as it shows in the hands. */
export interface BodyState { speed: number; stride: number; sprint: boolean; air: boolean; low: boolean; rested: boolean; /** Turning since the last frame, radians. */ yaw: number; pitch: number; /** Offset between the view and where the shot goes. */ off: { yaw: number; pitch: number }; lean: number; /** Something solid right in front of the muzzle, 0 to 1. */ wall: number; trigger: boolean; fov: number; /** Speed to the right, ahead and up, seen from where you look. */ side?: number; ahead?: number; rise?: number }
export interface Pose { p: [number, number, number]; r: [number, number, number] }
export class Spring { x = 0; v = 0; constructor(private k: number, private c: number) {} hit(v: number) { this.v += v; } step(dt: number, to = 0) { this.v += ((to - this.x) * this.k - this.v * this.c) * dt; this.x += this.v * dt; } }
export const rot = (r: ArrayLike<number>, i = 0) => new THREE.Quaternion().setFromEuler(new THREE.Euler(r[i] * DEG, r[i + 1] * DEG, r[i + 2] * DEG, 'YXZ')), vec = (p: ArrayLike<number>, i = 0) => new THREE.Vector3(p[i], p[i + 1], p[i + 2]);
/** The new look: held a little turned in, so that you see the side as well as the top of the weapon. */
export const HIP: Record<Kind, Pose> = { rifle: { p: [0.096, -0.117, -0.25], r: [1.2, 4.2, -6] }, smg: { p: [0.096, -0.118, -0.262], r: [1.5, 5, -6.5] }, lmg: { p: [0.106, -0.15, -0.222], r: [1, 4, -4] }, at: { p: [0.115, -0.158, -0.13], r: [0.5, 2.5, -2.5] }, pistol: { p: [0.07, -0.096, -0.365], r: [2.4, 3.5, -4] }, tube: { p: [0.13, -0.1, -0.17], r: [2.5, 2, -1] } };
/** Weapons that need their own place, so that you see their side and not only their back. */
export const HOLD: Record<string, Pose> = { thompson: { p: [0.122, -0.136, -0.262], r: [2.6, 8, -8] }, type38: { p: [0.108, -0.127, -0.3], r: [1.4, 4.6, -6.5] }, type97: { p: [0.108, -0.13, -0.29], r: [1.4, 4.6, -6.5] }, l39: { p: [0.142, -0.205, -0.13], r: [0.8, 2.5, -3.5] } };
const RUN: Record<Kind, Pose> = { rifle: { p: [0.052, -0.166, -0.245], r: [5, 40, 13] }, smg: { p: [0.04, -0.158, -0.25], r: [4, 42, 14] }, lmg: { p: [0.04, -0.2, -0.2], r: [2, 38, 11] }, at: { p: [0.06, -0.235, -0.13], r: [-4, 29, 9] }, pistol: { p: [0.085, -0.155, -0.31], r: [38, 14, 5] }, tube: { p: [0.09, -0.195, -0.15], r: [12, 32, 9] } };
const WEIGHT: Record<Kind, number> = { rifle: 1, smg: 1.05, lmg: 1.45, at: 1.5, pistol: 0.65, tube: 1.1 };
export interface Holding { kind: Kind; id?: string; /** Not a gun: how it is held instead. */ base: Pose | null; /** Sights: where the eye goes, and how the weapon must turn. */ ads: { p: THREE.Vector3; q: THREE.Quaternion } | null; /** Metres from the eye to the rear sight. */ eye: number; scope: THREE.Vector3 | null; /** Aiming, 0 to 1. */ aim: number; /** Reloading or the like, so the run shows less. */ busy: boolean; fov: number }
/** Where the player's aim points, through the world camera with its roll, in the space of the hands. */
function sightOffset(cam: THREE.Quaternion, s: BodyState, match: number) {
  const aim = new THREE.Euler().setFromQuaternion(cam, 'YXZ'); aim.x += s.off.pitch; aim.y += s.off.yaw; aim.z = 0;
  const forward = new THREE.Vector3(0, 0, -1), ray = forward.clone().applyEuler(aim).applyQuaternion(cam.clone().invert()); ray.x *= match; ray.y *= match; return new THREE.Quaternion().setFromUnitVectors(forward, ray.normalize());
}
/** How a weapon hangs in the hands: it is heavy, so it comes a little late when you turn, sinks when you land, and swings with your steps. When you aim, the sights are exactly where the shot goes. */
export class Motion {
  private yaw = new Spring(125, 16); private pitch = new Spring(135, 17); private roll = new Spring(85, 11); private side = new Spring(60, 11); private fore = new Spring(60, 12); private tilt = new Spring(55, 9); private drop = new Spring(150, 14); private run = 0; private wall = 0; private bob = 0; private low = 0; private lift = 0; private tx = 0; private ty = 0; private time = 0; private ph = 0; private was = 0; private fell = 0; private flew = false; readonly at = new THREE.Vector3(); readonly q = new THREE.Quaternion();
  place(M: THREE.Matrix4, dt: number, cam: THREE.Quaternion, s: BodyState, h: Holding) {
    const { sin, cos, PI, max, min } = Math, a = smoothstep(0, 1, h.aim), free = 1 - a, heavy = WEIGHT[h.kind], gun = !h.base; this.time += dt; const t = this.time;
    this.run = damp(this.run, s.sprint ? 1 : 0, s.sprint ? 6.5 : 10, dt); this.wall = damp(this.wall, gun && h.kind !== 'pistol' && a < 0.3 ? s.wall : 0, 9, dt); this.bob = damp(this.bob, s.air ? 0 : min(1, s.speed / 4.6), 7, dt); this.low = damp(this.low, s.low ? 1 : 0, 6, dt); this.lift = damp(this.lift, s.air ? clamp(-(s.rise ?? 0) * 0.006, -0.022, 0.026) : 0, 9, dt);
    if (s.air) this.fell = min(this.fell, s.rise ?? 0); else { if (this.flew) this.drop.hit(-clamp(0.25 - this.fell * 0.13, 0.25, 1.1)); this.fell = 0; } this.flew = s.air;
    this.tx = damp(this.tx, clamp(s.yaw / max(dt, 0.004), -7, 7), 26, dt); this.ty = damp(this.ty, clamp(s.pitch / max(dt, 0.004), -7, 7), 26, dt); const vs = clamp(s.side ?? 0, -5, 5), va = clamp(s.ahead ?? 0, -5, 7);
    for (let n = max(1, Math.ceil(dt / 0.006)), k = dt / n, i = 0; i < n; i++) { this.yaw.step(k, this.tx * 0.0145 * heavy); this.pitch.step(k, this.ty * 0.012 * heavy); this.roll.step(k, this.tx * 0.02 * heavy); this.side.step(k, vs); this.fore.step(k, va); this.tilt.step(k, vs); this.drop.step(k); }
    // its own clock for the steps, so that nothing jumps when a walk becomes a run
    const run = smoothstep(0, 1, this.run) * (h.busy ? 0.35 : 1); let d = s.stride - this.was; if (Math.abs(d) > 1) d = 0; this.was = s.stride; this.ph += d * (3.3 - 0.97 * this.run); const ph = this.ph, base = h.base ?? HOLD[h.id ?? ''] ?? HIP[h.kind], R: Pose = gun ? RUN[h.kind] : { p: [base.p[0], base.p[1] - 0.06, base.p[2] + 0.04], r: base.r };
    const p = vec(base.p).lerp(vec(R.p), run), q = rot(base.r).slerp(rot(R.r), run), k = this.bob * free, w = k * (1 + 0.9 * run) * (h.kind === 'pistol' ? 0.8 : 1), up2 = sin(2 * ph - 1.2), sw = cos(ph), b1 = sin(t * 1.55), b2 = sin(t * 0.83 + 1.3), b3 = sin(t * 2.35 + 0.4);
    p.y += this.low * free * 0.006 + this.lift + this.drop.x * 0.42 * (1 - a * 0.7) - this.wall * 0.05; p.x -= this.low * free * 0.008; p.z += this.wall * 0.12 + this.low * free * 0.01; q.multiply(rot([this.wall * 34, this.wall * 16, -this.low * free * 3.5]));
    if (gun && h.scope) { const to = h.scope.clone().negate(); to.z -= 0.055; p.lerp(to, a); q.slerp(new THREE.Quaternion(), a); } else if (gun && h.ads) { const to = h.ads.p.clone().applyQuaternion(h.ads.q).negate(); to.z -= h.eye; p.lerp(to, a); q.slerp(h.ads.q, a); const arc = sin(a * PI); p.y -= arc * 0.009; p.z += arc * 0.006; q.multiply(rot([arc * -1.4, arc * 0.8, arc * -4])); }
    // steps, breath, and the weight that wants to stay where it was
    p.x += (sw * 0.0068 + sin(ph + 0.6) * 0.010 * run) * w + b2 * 0.0012 * free - this.side.x * 0.0021 * free; p.y += (up2 * 0.0046 + sin(ph) * 0.0010) * w + (b1 * 0.0017 + b3 * 0.0005) * free - Math.abs(this.side.x) * 0.0007 * free; p.z += sin(2 * ph - 0.5) * 0.0030 * w + this.fore.x * 0.0016 * free;
    q.multiply(rot([(up2 * (0.42 + 1.3 * run)) * w + b1 * 0.17 * free + this.drop.x * 26 * free, (cos(ph - 0.25) * (0.62 + 1.1 * run)) * w + b2 * 0.15 * free, (cos(ph + 0.35) * (0.95 + 1.6 * run)) * w + sin(t * 0.61) * 0.28 * free - this.tilt.x * 0.55 * free - s.lean * 4 * free]));
    p.x += this.yaw.x * 0.50 * free; p.y -= this.pitch.x * 0.48 * free;
    const swing = new THREE.Quaternion().setFromEuler(new THREE.Euler(-this.pitch.x * 1.05 * free, -this.yaw.x * 1.15 * free, this.roll.x * 1.05 * free, 'YXZ')), match = Math.tan((h.fov * DEG) / 2) / Math.tan((s.fov * DEG) / 2), off = a > 0 ? sightOffset(cam, s, match) : new THREE.Quaternion().setFromEuler(new THREE.Euler(s.off.pitch * match, s.off.yaw * match, 0, 'YXZ'));
    M.compose(p, q, new THREE.Vector3(1, 1, 1)).premultiply(new THREE.Matrix4().makeRotationFromQuaternion(swing.multiply(off)));
  }
}
