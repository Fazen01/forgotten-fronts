import type { Heightfield } from './Heightfield';
import { clamp, clamp01, smoothstep } from '../core/math';
/** Shapes that press into the snow. */
export const Print = { Boot: 0, Blob: 1, Track: 2, Crater: 3, Drag: 4, Hole: 5 } as const;
export type PrintKind = (typeof Print)[keyof typeof Print];
/** Numbers per mark: x, z, turn, shape, half length, half width, depth, rim, how firmly packed, soil laid bare, variation, reach. */
export const STRIDE = 12;
export interface PrintOpts { rim?: number; pack?: number; dirt?: number; seed?: number }
const MAX = 60000, BIN = 4, FINE = 4, UNIT = 0.002, BINFULL = 420;
/** How far a boot sinks in per kind of ground: snow, road, ice, mud, rock … One number for every surface there is, otherwise men on the missing one lose their heads. */
export const SOFT = [0.17, 0.022, 0, 0.012, 0, 0.016, 0.004, 0.02, 0.03, 0.02, 0.014, 0, 0, 0, 0.022, 0, 0.055, 0.008, 0.005];
/** How far tracks and blasts dig in where there is no snow. */
export const SOIL = [0, 0, 0, 0.09, 0, 0.055, 0.028, 0.06, 0.09, 0.05, 0.05, 0, 0, 0, 0.055, 0, 0.09, 0.035, 0.03];
/** Snow you leave marks in. Holds how deep it is everywhere and every mark that was made, so a trail is still there when you come back to it. Pure numbers; SnowView draws them. */
export class Snow {
  readonly depth: Float32Array; /** How far the snow is pressed down, 4 samples per metre, 2 mm steps. */ private low: Uint8Array; private m: number;
  readonly marks = new Float32Array(MAX * STRIDE); total = 0; /** Marks made since the picture was last brought up to date. */ readonly fresh: number[] = []; private bins = new Map<number, number[]>(); private seen = new Uint32Array(MAX); private pass = 0;
  /** Ground squares with a mark in them. */ readonly cells: Uint8Array; readonly w: number; /** Goes up whenever another square gets its first mark. */ version = 0; /** Somebody trod here: lets path finding prefer beaten tracks. */ onTrod: ((x: number, z: number) => void) | null = null;
  constructor(readonly hf: Heightfield) {
    const { n, cell, size } = hf, d = (this.depth = new Float32Array(n * n)), t = new Float32Array(n * n), o = { x: 0, y: 0, z: 0 }; this.w = n - 1; this.cells = new Uint8Array(this.w * this.w); this.m = Math.round(size * FINE); this.low = new Uint8Array(this.m * this.m);
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = i * cell - size / 2, z = j * cell - size / 2, s = hf.surf[j * n + i], drift = 0.5 + 0.5 * Math.sin(x * 0.21 + Math.sin(z * 0.17) * 2) * Math.cos(z * 0.19 + 1.3 + Math.sin(x * 0.09)); d[j * n + i] = SOFT[s] * (s ? 1 : 0.74 + 0.46 * drift) * smoothstep(0.68, 0.88, hf.normal(x, z, o).y); }
    for (const [a, b, k] of [[d, t, 1], [t, d, n], [d, t, 1], [t, d, n]] as const) for (let i = 0; i < n * n; i++) b[i] = i < k || i >= n * n - k ? a[i] : a[i] * 0.5 + (a[i - k] + a[i + k]) * 0.25; for (let i = 0; i < n * n; i++) if (hf.surf[i] === 2) d[i] = 0; // no snow worth mentioning on the ice
  }
  /** How deep a boot goes in here, metres. The same for fresh and trodden snow: whoever walks in a trail walks on the bottom of it. */
  sink(x: number, z: number) { const { n, size, cell } = this.hf, m = n - 1, u = clamp((x + size / 2) / cell, 0, m - 1e-4), v = clamp((z + size / 2) / cell, 0, m - 1e-4), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * n + i, d = this.depth; return (d[k] * (1 - a) + d[k + 1] * a) * (1 - b) + (d[k + n] * (1 - a) + d[k + n + 1] * a) * b; }
  private at(x: number, z: number) { const o = this.hf.size / 2, i = clamp(Math.floor((x + o) * FINE), 0, this.m - 1), j = clamp(Math.floor((z + o) * FINE), 0, this.m - 1); return j * this.m + i; }
  /** How deep something heavy sinks in, metres. */
  heavy(x: number, z: number) { return this.hf.summer ? SOIL[this.hf.surface(x, z)] : this.sink(x, z); }
  /** How far it is already pressed down here, metres. */
  dent(x: number, z: number) { return this.low[this.at(x, z)] * UNIT; }
  /** Beaten track or fresh snow: 0 = untouched, 1 = trampled flat. */
  pack(x: number, z: number) { const s = this.sink(x, z); if (s < 0.03 || this.hf.summer) return 1; let sum = 0; const { m, low } = this, k = this.at(x, z), i = k % m, j = (k / m) | 0, full = (s * 0.8) / UNIT; for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const q = clamp(j + b, 0, m - 1) * m + clamp(i + a, 0, m - 1); sum += Math.min(1, low[q] / full); } return clamp01((sum / 9) * 1.35); }
  /** Share of your normal speed. */
  speed(x: number, z: number) { if (this.hf.summer) return 1; const s = clamp01(this.sink(x, z) / 0.15); return 1 - s * (0.23 - 0.18 * this.pack(x, z)); }
  /** What a step here costs in path finding, 1 = road. */
  cost(x: number, z: number) { const s = clamp01(this.sink(x, z) / 0.15); return 1 + s * (0.52 - 0.44 * this.pack(x, z)); }
  /** Press something into the snow. Returns how deep it went, 0 if there is nothing to press into. */
  press(kind: PrintKind, x: number, z: number, yaw: number, a: number, b: number, depth: number, o: PrintOpts = {}) {
    const { hf, w } = this; if (!hf.inside(x, z, 1) || depth < 0.004) return 0; const rim = o.rim ?? Math.min(0.035, depth * 0.22), reach = (kind === Print.Crater ? b * 2 : kind === Print.Boot || kind === Print.Hole ? Math.max(a, b) + 0.02 : Math.hypot(a, b)) + (rim > 0 && kind !== Print.Crater ? 0.13 : 0.02), i = this.total++ % MAX;
    this.marks.set([x, z, yaw, kind, a, b, depth, rim, o.pack ?? 0.8, o.dirt ?? 0, o.seed ?? 0, reach], i * STRIDE); if (this.fresh.length > 8000) this.fresh.splice(0, 4000); this.fresh.push(i);
    for (let q = Math.floor((z - reach) / BIN); q <= Math.floor((z + reach) / BIN); q++) for (let p = Math.floor((x - reach) / BIN); p <= Math.floor((x + reach) / BIN); p++) { const k = (q + 512) * 1024 + p + 512, l = this.bins.get(k); if (!l) this.bins.set(k, [i]); else { if (l.length >= BINFULL) l.splice(0, 80); l.push(i); } }
    const h = hf.size / 2, c = hf.cell, u0 = clamp(Math.floor((x - reach + h) / c), 0, w - 1), u1 = clamp(Math.floor((x + reach + h) / c), 0, w - 1), v0 = clamp(Math.floor((z - reach + h) / c), 0, w - 1), v1 = clamp(Math.floor((z + reach + h) / c), 0, w - 1); for (let v = v0; v <= v1; v++) for (let u = u0; u <= u1; u++) if (!this.cells[v * w + u]) { this.cells[v * w + u] = 1; this.version++; }
    if (kind !== Print.Hole) this.lower(kind, x, z, yaw, a, b, depth); return depth;
  }
  private lower(kind: PrintKind, x: number, z: number, yaw: number, a: number, b: number, depth: number) {
    const { m, low } = this, v = Math.min(255, Math.round(depth / UNIT)), s = Math.sin(yaw), c = Math.cos(yaw), R = Math.hypot(a, b) + 0.1, o = this.hf.size / 2, mid = this.at(x, z), was = low[mid], round = kind === Print.Crater || kind === Print.Blob; low[mid] = Math.max(was, v);
    for (let j = Math.max(0, Math.floor((z - R + o) * FINE)); j <= Math.min(m - 1, (z + R + o) * FINE); j++) for (let i = Math.max(0, Math.floor((x - R + o) * FINE)); i <= Math.min(m - 1, (x + R + o) * FINE); i++) { const dx = (i + 0.5) / FINE - o - x, dz = (j + 0.5) / FINE - o - z, across = Math.abs(dx * c - dz * s) / (b + 0.06), along = Math.abs(dx * s + dz * c) / (a + 0.06), k = j * m + i; if (round ? across * across + along * along > 0.8 : across > 1 || along > 1) continue; const d = kind === Print.Drag ? v * 0.8 : v; if (d > low[k]) low[k] = d; }
    if (v > was) this.onTrod?.(x, z);
  }
  /** One step of a soldier: heel at the ankle, toes forward, and in deep snow the groove his leg drags behind it. */
  boot(x: number, z: number, yaw: number, left: boolean, run: number, rnd: () => number, drag = true) {
    const s = this.sink(x, z); if (s < 0.008) return 0; if (this.hf.summer) { const g = this.hf.surface(x, z); return g === 3 || (g === 9 && !this.hf.depth(x, z)) ? this.press(Print.Boot, x, z, yaw, 0.155, 0.052, s, { seed: left ? 1 : 0, rim: 0.003, pack: 0.5, dirt: 0.3 }) : g === 6 ? 0 : this.press(Print.Blob, x, z, yaw, 0.2, 0.11, 0.005, { pack: 0.16 + run * 0.1, rim: 0 }); } const deep = clamp01(s / 0.16), fx = -Math.sin(yaw), fz = -Math.cos(yaw), k = 1 + deep * 0.12 + run * 0.05, d = s * (0.86 + rnd() * 0.2); x += fx * 0.055; z += fz * 0.055;
    if (drag && deep > 0.5) { const l = 0.09 + 0.1 * run + rnd() * 0.07; this.press(Print.Drag, x - fx * (0.13 + l), z - fz * (0.13 + l), yaw + (rnd() - 0.5) * 0.12, l, 0.034, d * (0.16 + rnd() * 0.16), { rim: 0.006, pack: 0.3 }); }
    return this.press(Print.Boot, x, z, yaw, 0.155 * k, 0.052 * k + deep * 0.012, d, { seed: left ? 1 : 0 });
  }
  /** Boot prints of several people along a line, for trails that were there before the battle. */
  trail(pts: readonly (readonly [number, number])[], people: number, rnd: () => number, free: (x: number, z: number) => boolean) {
    for (let p = 0; p < people; p++) { const back = p % 3 === 1, P = back ? [...pts].reverse() : pts, off = (rnd() - 0.5) * 0.7, ph = rnd() * 6; let left = false, u = rnd() * 0.5, run = 0; for (let i = 0; i + 1 < P.length; i++) { const [ax, az] = P[i], [bx, bz] = P[i + 1], l = Math.hypot(bx - ax, bz - az) || 1, dx = (bx - ax) / l, dz = (bz - az) / l; for (; u < l; u += 0.68 + rnd() * 0.08) { const s = run + u, side = off + 0.35 * Math.sin(s * 0.21 + ph) + (left ? -0.1 : 0.1) + (rnd() - 0.5) * 0.04, x = ax + dx * u - dz * side, z = az + dz * u + dx * side; if (free(x, z)) this.boot(x, z, Math.atan2(-dx, -dz) + (left ? 0.1 : -0.1) + (rnd() - 0.5) * 0.12, left, 0, rnd, rnd() < 0.6); left = !left; } run += l; u -= l; } }
  }
  /** Snow thrown out by an explosion, down to the soil if it is strong enough. */
  crater(x: number, z: number, r: number, rnd: () => number) { if (this.hf.summer) return this.hf.depth(x, z) > 0.25 || this.hf.surface(x, z) === 4 || (this.hf.surface(x, z) > 10 && this.hf.surface(x, z) !== 14) ? 0 : this.press(Print.Crater, x, z, rnd() * 6.28, r, r, Math.min(0.42, 0.12 + r * 0.13), { rim: 0.05 + Math.min(0.09, r * 0.04), pack: 0.9, dirt: 1, seed: rnd() * 50 }); const s = this.sink(x, z); if (s < 0.006) return 0; return this.press(Print.Crater, x, z, rnd() * 6.28, r, r, Math.min(0.32, s * 1.15 + 0.05 + r * 0.02), { rim: 0.03 + Math.min(0.07, s * 0.4), pack: 0.35, dirt: 1, seed: rnd() * 50 }); }
  /** Marks touching a rectangle; each is given once. */
  collect(x0: number, z0: number, x1: number, z1: number, out: number[]) { const g = ++this.pass, { marks: M, seen } = this; for (let q = Math.floor(z0 / BIN); q <= Math.floor(z1 / BIN); q++) for (let p = Math.floor(x0 / BIN); p <= Math.floor(x1 / BIN); p++) for (const i of this.bins.get((q + 512) * 1024 + p + 512) ?? []) { if (seen[i] === g) continue; seen[i] = g; const o = i * STRIDE, r = M[o + 11]; if (M[o] + r > x0 && M[o] - r < x1 && M[o + 1] + r > z0 && M[o + 1] - r < z1) out.push(i); } return out; }
}
