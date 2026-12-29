import type { Ground, View } from '../nav/Ground';
import type { Lay } from '../nav/NavGrid';
/** Seconds after which half the fear of a place where somebody fell is gone, and half the wish not to walk where the others just walked. */
const MOURN = 45; export const SPREAD = 22;
/** Waves of taste over the map, about 25 m long, so that two soldiers with the same goal do not take the same way. */
const WAVE = 64, WAVES = (() => { let s = 7; const r = () => (s = (s * 16807) % 2147483647) / 2147483647, a = Float32Array.from({ length: WAVE * WAVE }, r), b = new Float32Array(WAVE * WAVE); for (let z = 0; z < WAVE; z++) for (let x = 0; x < WAVE; x++) { const at = (i: number, j: number) => a[((z + j) & (WAVE - 1)) * WAVE + ((x + i) & (WAVE - 1))]; b[z * WAVE + x] = (at(0, 0) * 4 + (at(1, 0) + at(-1, 0) + at(0, 1) + at(0, -1)) * 2 + at(1, 1) + at(-1, 1) + at(1, -1) + at(-1, -1)) / 16; } return b; })();
/** What makes a way good or bad for one soldier. */
export interface Taste { /** How much he minds open ground, and places somebody looks at. */ shy: number; dread: number; /** How much he goes his own way. */ own: number }
/** All that has to be known about one soldier to say what the ground costs him. ox, oz: which part of the waves is his. */
export interface Plan { team: 0 | 1; ox: number; oz: number; taste: Taste; views: readonly View[] }
/** Somebody who keeps a copy of the same map, on another core, and has to hear of every change in the same order. */
export interface Echo { stamp(m: number, x: number, z: number, r: number, k: number, most: number): void; fade(dt: number): void; clear(): void }
/** Points along a way, every 4.5 m or so. */
export function along(way: readonly { x: number; z: number }[], fn: (p: { x: number; z: number }) => void) { for (let i = 1; i < way.length; i++) { const a = way[i - 1], b = way[i], l = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(1, Math.round(l / 4.5)); for (let k = 0; k < n; k++) fn({ x: a.x + ((b.x - a.x) * k) / n, z: a.z + ((b.z - a.z) * k) / n }); } }
/** What makes ground dear to the realistic soldiers of both sides besides the lie of the land: where people fell, which ways are in use already, where somebody got stuck. It stands by itself because the other core, which looks for the ways, does the same sums. */
export class Fears {
  readonly graves: [Float32Array, Float32Array]; readonly trod: [Float32Array, Float32Array]; readonly mire: Float32Array; /** All of them by number: graves 0 and 1, trod 2 and 3, mire 4. */ readonly maps: Float32Array[]; private val: Float32Array; private mark: Uint32Array; private run = 0; /** The row that fades next. */ wane = 0; echo: Echo | null = null;
  constructor(private g: Ground) { const c = g.n * g.n, m = (this.maps = Array.from({ length: 5 }, () => new Float32Array(c))); this.graves = [m[0], m[1]]; this.trod = [m[2], m[3]]; this.mire = m[4]; this.val = new Float32Array(c); this.mark = new Uint32Array(c); }
  clear() { this.echo?.clear(); for (const m of this.maps) m.fill(0); }
  /** Once per step: old fears fade, one row of the map after another. */
  fade(dt: number) {
    this.echo?.fade(dt); const n = this.g.n, rows = 2, every = (n / rows) * dt, a = Math.pow(0.5, every / MOURN), b = Math.pow(0.5, every / SPREAD), i0 = this.wane * n, i1 = Math.min(n, this.wane + rows) * n; for (const t of [0, 1]) { const u = this.graves[t], v = this.trod[t]; for (let i = i0; i < i1; i++) { if (u[i]) u[i] = u[i] < 0.03 ? 0 : u[i] * a; if (v[i]) v[i] = v[i] < 0.03 ? 0 : v[i] * b; } } const m = this.mire; for (let i = i0; i < i1; i++) if (m[i]) m[i] = m[i] < 0.05 ? 0 : m[i] * a; this.wane += rows; if (this.wane >= n) this.wane = 0;
  }
  stamp(w: number, p: { x: number; z: number }, r: number, k: number, most: number) { this.echo?.stamp(w, p.x, p.z, r, k, most); const g = this.g, m = this.maps[w], n = g.n, i = g.index(p.x, p.z), ci = i % n, cj = (i / n) | 0; for (let b = -r; b <= r; b++) for (let a = -r; a <= r; a++) { const x = ci + a, z = cj + b, d = Math.hypot(a, b) / (r + 0.5); if (d > 1 || x < 0 || z < 0 || x >= n || z >= n) continue; const q = z * n + x; m[q] = Math.max(0, Math.min(most, m[q] + k * (1 - d * d))); } }
  /** Somebody of this side has chosen this way: the others may look for another one. */
  walked(team: 0 | 1, way: readonly { x: number; z: number }[], k0 = 0.55) { along(way, (p) => this.stamp(2 + team, p, 2, k0, 2.5)); }
  /** What the ground costs this soldier, square by square, looked up only where the search comes by. */
  lay(plan: Plan): Lay {
    const { team, ox, oz, taste: t, views } = plan, { g, val, mark, mire } = this, gn = g.n, grave = this.graves[team], trod = this.trod[team], me = this; let run = 0;
    return { least: 0.5 * t.shy, plan, begin() { run = ++me.run; }, cost(x, z, y) {
      const c = (z >> 1) * gn + (x >> 1); if (mark[c] === run) return val[c]; mark[c] = run; let v: number; if (g.beyond[c]) return (val[c] = 30); if (g.roof[c] || y < g.floor[c] - 1.6) v = 0.12 * t.shy; else { const o = g.open[c] / 255; v = t.shy * o * (0.6 + 1.6 * o); for (const s of views) { const k = g.seen(s, c); if (k) v += t.dread * (k > 1 ? 1 : 0.7); } }
      return (val[c] = v + grave[c] + trod[c] + mire[c] + t.own * WAVES[(((z >> 5) + oz) & (WAVE - 1)) * WAVE + (((x >> 5) + ox) & (WAVE - 1))]);
    } };
  }
}
