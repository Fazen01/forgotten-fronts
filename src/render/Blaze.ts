import { damp, dist, type V3 } from '../core/math';
/** The glow of a fire on its surroundings. Only the fire that matters most gets one. It lives gently and never blinks: it grows, moves a little and dies down, and goes out before it appears somewhere else. */
export class Blaze {
  readonly at: V3 = { x: 0, y: 0, z: 0 }; level = 0; private next: { at: V3; power: number } | null = null; private best = 0; private time = 0;
  /** Something burns here in this picture. far: metres from the eye. */
  add(at: V3, power: number, far: number) { const score = (power / (6 + far)) * (this.level > 0.4 && dist(at, this.at) < 2.5 ? 1.6 : 1); if (score > this.best) { this.best = score; this.next = { at: { ...at }, power }; } }
  /** Brightness of the light now. */
  step(dt: number) {
    const n = this.next, a = this.at; this.next = null; this.best = 0; this.time += dt; const same = !!n && dist(n.at, a) < 2.5; if (n && !same && this.level < 0.4) Object.assign(a, n.at); if (n && (same || this.level < 0.4)) { a.x = damp(a.x, n.at.x, 6, dt); a.y = damp(a.y, n.at.y, 6, dt); a.z = damp(a.z, n.at.z, 6, dt); this.level = damp(this.level, n.power, 3, dt); } else this.level = damp(this.level, 0, 5, dt);
    if (!n && this.level < 0.02) this.level = 0; const t = this.time; return this.level * (1 + 0.07 * Math.sin(t * 5.3) + 0.05 * Math.sin(t * 8.9 + 1) + 0.03 * Math.sin(t * 13.7 + 2));
  }
}
