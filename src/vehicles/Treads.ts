import { clamp, damp } from '../core/math';
import { Print, type Snow } from '../physics/Snow';
import type { Tank } from '../physics/Tank';
/** Front wheels turned: the back ones run in tracks of their own. */
const yawGap = (t: Tank) => (t as { lock?: number }).lock ?? 0;
const SIDE = 1.09, WIDE = 0.155, STEP = 0.3;
/** Tracks that tanks press into the snow, and how deep the tank itself sinks in. */
export class Treads {
  private last = new Map<Tank, ({ x: number; z: number; run: number } | null)[]>(); private low = new Map<Tank, number>();
  constructor(private snow: Snow) {}
  /** How deep tracks go where the snow is this deep. */
  static depth(sink: number) { return sink < 0.006 ? 0 : Math.min(0.115, sink * 0.6 + 0.012); }
  private deep(x: number, z: number) { const { snow } = this; return snow.hf.summer ? (snow.hf.depth(x, z) > 0.1 ? 0 : snow.heavy(x, z)) : Treads.depth(snow.sink(x, z)); }
  /** Follow a tank; call every frame. Returns how far it is sunk in. */
  follow(t: Tank, alive: boolean, dt: number) {
    const { snow } = this; let l = this.last.get(t), sum = 0; if (!l) this.last.set(t, (l = [null, null, null, null])); const going = alive && Math.abs(t.track.l) + Math.abs(t.track.r) > 0.05, turning = Math.abs(t.track.l - t.track.r) > 0.35, lead = t.speed >= 0 ? -1 : 1;
    const car = !!t.def.car, S = car ? 0.77 : t.def.shoe ? t.def.gauge : SIDE, B = car ? 1.9 : t.def.base * 0.434, W = car ? 0.1 : (t.def.shoe ?? 0.12) * 1.29, low = car ? 0.95 : t.def.shoe ? t.stand : 0.75; for (let i = 0; i < 4; i++) {
      const end = i > 1 ? -lead : lead, p = t.world({ x: i & 1 ? S : -S, y: -low, z: end * B }), on = p.y - snow.hf.height(p.x, p.z) < 0.22, d = on ? this.deep(p.x, p.z) * (car ? 0.6 : 1) : 0; if (i < 2) sum += d; const q = l[i]; if (!going || !d) { if (!d) l[i] = null; continue; }
      const m = q ? Math.hypot(p.x - q.x, p.z - q.z) : 9; if (m < STEP) continue; const run = (q?.run ?? 0) + Math.min(m, STEP * 2); l[i] = { x: p.x, z: p.z, run }; if (i < 2 || turning || (car && Math.abs(yawGap(t)) > 0.05)) this.stamp(p.x, p.z, t.yaw, d, run * -lead, W);
    }
    const v = damp(this.low.get(t) ?? sum * 0.4, sum * 0.4, 6, dt); this.low.set(t, v); return v;
  }
  private stamp(x: number, z: number, yaw: number, d: number, run: number, wide = WIDE) { this.snow.press(Print.Track, x, z, yaw, 0.24, wide, d, { rim: clamp(d * 0.28, 0.004, 0.03), pack: 1, dirt: this.snow.hf.summer ? 0.72 : 0, seed: run % 13 }); }
  /** Tracks behind a tank that drove up before the game began. */
  arrive(x: number, z: number, yaw: number, back = 16, side = SIDE, wide = WIDE) { for (let u = -back; u < 1.6; u += 0.4) { const a = yaw + Math.max(0, -u - 3) ** 1.5 * 0.006, cx = x + Math.sin(yaw) * -u + Math.cos(yaw) * Math.max(0, -u - 3) ** 2 * 0.012, cz = z + Math.cos(yaw) * -u - Math.sin(yaw) * Math.max(0, -u - 3) ** 2 * 0.012; for (const s of [-side, side]) { const px = cx + Math.cos(a) * s, pz = cz - Math.sin(a) * s, d = this.deep(px, pz); if (d) this.stamp(px, pz, a, d, u, wide); } } }
}
