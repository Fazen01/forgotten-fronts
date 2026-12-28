import { RUNS42 } from './desert';
/** The path of a tank track seen from the side: z back, y up, measured from the middle of the tank. */
export interface Circle { z: number; y: number; r: number }
/** Wheels and track of one kind of tank. z back, y up from the middle of the tank; the radii of the end wheels reach to the middle of the track. */
export interface Run { x: number; pitch: number; /** How thick the track is under the wheel. */ under: number; front: Circle; back: Circle; /** Which end drives. */ drive: 'front' | 'back'; wheel: { r: number; y: number; z: number[]; /** Each wheel's own radius, when they are not all alike; y is then that of a wheel with radius r. */ rs?: number[] }; /** Rollers that carry the track above; without them it lies on the wheels. */ roller?: { r: number; y: number; z: number[]; spin: number }; /** Wheels in pairs on sprung frames. */ bogie?: { z: number[]; y: number; /** Half the distance between the wheels it carries. */ arm?: number; /** The ones behind the middle are turned round. */ turn?: boolean }; /** Lowest point of the track. */ low: number }
const pairs = [-0.74, 0.74];
export const RUNS: Record<'t26' | 't34' | 'stug', Run> & Partial<Record<string, Run>> = {
  t26: { x: 1.09, pitch: 0.0985, under: 0.01, front: { z: -1.9, y: -0.15, r: 0.282 }, back: { z: 1.9, y: -0.24, r: 0.272 }, drive: 'front', roller: { r: 0.112, y: 0, z: [1.25, 0.42, -0.42, -1.25], spin: 0.1 }, wheel: { r: 0.15, y: -0.568, z: pairs.flatMap((b) => [-0.555, -0.185, 0.185, 0.555].map((o) => b + o)) }, bogie: { z: pairs, y: -0.36 }, low: -0.722 },
  t34: { x: 1.225, pitch: 0.172, under: 0.012, front: { z: -2.6, y: -0.225, r: 0.317 }, back: { z: 2.64, y: -0.225, r: 0.33 }, drive: 'back', wheel: { r: 0.415, y: -0.43, z: [-1.86, -0.98, 0.02, 0.94, 1.86] }, low: -0.852 },
  ...RUNS42,
  stug: { x: 1.205, pitch: 0.12, under: 0.012, front: { z: -2.34, y: -0.11, r: 0.366 }, back: { z: 2.34, y: -0.15, r: 0.362 }, drive: 'front', roller: { r: 0.167, y: 0.065, z: [1.02, 0, -1.02], spin: 0.155 }, wheel: { r: 0.26, y: -0.406, z: [-1.43, -0.858, -0.286, 0.286, 0.858, 1.43] }, low: -0.676 },
};
/** Track links wrapped tightly round a row of wheels, like a rubber band. */
export class Belt {
  private z: number[] = []; private y: number[] = []; private d: number[] = []; length = 0;
  /** Wheels in order: front sprocket, road wheels front to back, rear wheel, rollers back to front. */
  set(c: Circle[], sag = 0.02) {
    const n = c.length, { z, y, d } = this; z.length = y.length = d.length = 0; const N: [number, number][] = [];
    for (let i = 0; i < n; i++) { const a = c[i], b = c[(i + 1) % n], dz = b.z - a.z, dy = b.y - a.y, l = Math.hypot(dz, dy) || 1, k = Math.max(-1, Math.min(1, (a.r - b.r) / l)), s = Math.sqrt(1 - k * k); N.push([(k * dz + s * dy) / l, (k * dy - s * dz) / l]); }
    for (let i = 0; i < n; i++) {
      const a = c[i], p = N[(i + n - 1) % n], q = N[i]; let t0 = Math.atan2(p[1], p[0]), t = Math.atan2(q[1], q[0]) - t0; while (t < -Math.PI * 0.5) t += Math.PI * 2; while (t > Math.PI * 1.5) t -= Math.PI * 2; if (t < 0) { const h = t0 + t / 2, r = a.r / Math.cos(t / 2); z.push(a.z + Math.cos(h) * r); y.push(a.y + Math.sin(h) * r); } /* the track is pushed inwards here and only touches */ else for (let m = Math.max(1, Math.ceil(t / 0.22)), j = 0; j <= m; j++) { const h = t0 + (t * j) / m; z.push(a.z + Math.cos(h) * a.r); y.push(a.y + Math.sin(h) * a.r); }
      const b = c[(i + 1) % n], up = a.y > -0.4 && b.y > -0.4; if (up && sag) { const z0 = a.z + q[0] * a.r, y0 = a.y + q[1] * a.r, z1 = b.z + q[0] * b.r, y1 = b.y + q[1] * b.r, L = Math.abs(z1 - z0); for (let j = 1; j < 5; j++) { const f = j / 5; z.push(z0 + (z1 - z0) * f); y.push(y0 + (y1 - y0) * f - sag * L * 4 * f * (1 - f)); } }
    }
    z.push(z[0]); y.push(y[0]); let s = 0; d.push(0); for (let i = 1; i < z.length; i++) d.push((s += Math.hypot(z[i] - z[i - 1], y[i] - y[i - 1]))); this.length = s; return this;
  }
  /** Place n links evenly, moved on by shift metres. */
  each(n: number, shift: number, put: (i: number, z: number, y: number, dz: number, dy: number) => void) {
    const { z, y, d, length: L } = this, step = L / n; let s = ((shift % step) + step) % step, k = 1; for (let i = 0; i < n; i++, s += step) { while (k < d.length - 1 && d[k] < s) k++; const w = d[k] - d[k - 1] || 1, f = (s - d[k - 1]) / w; put(i, z[k - 1] + (z[k] - z[k - 1]) * f, y[k - 1] + (y[k] - y[k - 1]) * f, (z[k] - z[k - 1]) / w, (y[k] - y[k - 1]) / w); }
  }
}
/** All wheels the track runs over; lift = how much each road wheel is pushed up. */
export function rig(run: Run, lift: (z: number) => number): Circle[] {
  const { wheel: w, roller: o, under: u } = run, on = w.z.map((z, i) => { const r = w.rs?.[i] ?? w.r; return { z, y: w.y + r - w.r + lift(z), r: r + u }; }); return [run.front, ...on, run.back, ...(o ? o.z.map((z) => ({ z, y: o.y, r: o.r })) : [...on].reverse())];
}
