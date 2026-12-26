import type { Heightfield } from '../physics/Heightfield';
import { clamp, type V3 } from '../core/math';
import type { Jungle } from './Jungle';
interface Top { i: number; x: number; y: number; z: number; vx: number; vy: number; vz: number; yaw: number; dir: number; angle: number; spin: number; len: number; rest: number }
/** The crowns that shells break off: they come down beside the trunk, turn over and stay on the ground. There is a fixed number of them; the oldest is used again. */
export class Tops {
  private live: Top[] = [];
  constructor(private j: Jungle, private hf: Heightfield, private land: (at: V3, len: number) => void) {}
  drop(conifer: boolean, at: V3, away: number, size: number, r: number) { const i = this.j.spareTop(conifer); if (i < 0) return; this.live = this.live.filter((t) => t.i !== i); this.live.push({ i, x: at.x, y: at.y, z: at.z, vx: Math.cos(away) * (1.1 + r), vy: 1.6, vz: Math.sin(away) * (1.1 + r), yaw: r * 6.28, dir: away + (r - 0.5) * 1.2, angle: 0.05, spin: 0.35 + r * 0.5, len: this.j.moveTop(i, at, [0, 0, 0, 1], size), rest: -1 }); }
  frame(dt: number) {
    for (let k = this.live.length - 1; k >= 0; k--) {
      const t = this.live[k], c = Math.cos(t.dir), s = Math.sin(t.dir), hf = this.hf, foot = hf.height(t.x, t.z), tip = hf.height(t.x + c * t.len * 0.7, t.z + s * t.len * 0.7), flat = Math.PI / 2 - Math.atan2(tip - foot, t.len * 0.7), low = foot + 0.32;
      if (t.rest < 0) { t.vy = Math.max(-11, t.vy - 9 * dt); t.spin += 1.5 * dt; t.x += t.vx * dt; t.z += t.vz * dt; t.y += t.vy * dt; t.angle = Math.min(flat + 0.1, t.angle + t.spin * dt); if (t.y <= low) { t.y = low; t.rest = 0; this.land({ x: t.x + c * t.len * 0.4, y: low, z: t.z + s * t.len * 0.4 }, t.len); } } else { t.rest += dt; t.y += (low - t.y) * Math.min(1, dt * 8); t.angle += clamp(flat - t.angle, -2.6 * dt, 2.6 * dt); if (t.rest > 1.6) { t.angle = flat; this.live.splice(k, 1); } }
      const h = t.angle / 2, q = Math.sin(h), w = Math.cos(h), ax = s * q, az = -c * q, yh = t.yaw / 2, ys = Math.sin(yh), yc = Math.cos(yh); this.j.moveTop(t.i, t, [ax * yc - az * ys, w * ys, az * yc + ax * ys, w * yc]);
    }
  }
}
