import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { block, smax, vault, type Clay } from './clay';
/** The white quarry at El Alamein: limestone cut in steps, with a ramp from the west, a hall with pillars under the southern rim and a gallery that comes out behind the hill. All numbers in metres. u and v run along and across the quarry, turned a little from east and south. */
const { hypot, abs, max, min, sin, cos, floor } = Math;
const TURN = 0.16, C = cos(TURN), S = sin(TURN);
export const QUARRY = { x: 85, z: 155, floor: 11.0, step: 3.0 } as const;
const Q = QUARRY, F0 = Q.floor, F1 = Q.floor + Q.step, F2 = Q.floor + 2 * Q.step;
export const toQuarry = (x: number, z: number): [number, number] => { const a = x - Q.x, b = z - Q.z; return [a * C + b * S, -a * S + b * C]; };
export const fromQuarry = (u: number, v: number): [number, number] => [Q.x + u * C - v * S, Q.z + u * S + v * C];
/** The hill, as it was before anybody cut into it. -99 = outside. */
export const quarryTop = (x: number, z: number) => { const d = hypot((x - Q.x) / 1.08, z - Q.z) / 62 + 0.05 * noise(x / 17, z / 17, 471); return d >= 1 ? -99 : 15.0 + 0.017 * (z - Q.z) + 5.0 * (1 - smoothstep(0.52, 1, d)) - 0.35 + 0.22 * noise(x / 9, z / 9, 472) + 0.1 * noise(x / 3, z / 3, 473); };
/** Where stone was taken out: u0, v0, u1, v1, height of its floor. */
const CUTS: readonly (readonly [number, number, number, number, number])[] = [
  [-24, -13, 19, 15.5, F0], [2, -19, 26, 5, F0], [-28, -19, 5, -12, F1], [-29, -19, -23, 8, F1], [18, -24, 31, 9, F1], [18, 4, 27, 15.5, F1], [-33, -26, 9, -18, F2], [-33, -26, -28, 12, F2], [6, -30, 37, -23, F2], [30, -30, 37, 14, F2], [-22, 15, 27, 23, F2], [24, 8, 37, 23, F2],
];
/** Stone that was left standing: middle, half sizes, top. */
const LEFT: readonly (readonly [number, number, number, number, number])[] = [[-9, -4.5, 2.6, 2.2, F2 - 0.4], [13.5, -13.5, 2.0, 3.0, F1 + 0.9], [-19.5, 10, 2.4, 1.5, F0 + 1.15], [1, 9.5, 1.6, 2.6, F0 + 1.1], [23.4, -2.5, 1.5, 2.2, F0 + 1.5], [-14.5, -10.9, 2.8, 1.1, F0 + 1.05], [10.2, -23.6, 1.8, 1.2, F2 + 1.0], [28.2, 4, 1.6, 1.8, F1 + 1.1], [-26, -1, 1.2, 2.0, F1 + 1.0]];
/** Flights of steps: from (u, v) at the bottom, direction, how wide, from height to height. */
export const FLIGHTS: readonly (readonly [number, number, number, number, number, number, number])[] = [[-20.5, -7.6, 0, -1, 1.5, F0, F1], [20.4, -9.4, 0, -1, 1.3, F0, F1], [13.6, 12.6, 1, 0, 1.5, F0, F1], [-24.5, -21.4, -1, 0, 1.1, F1, F2], [24.6, -20.4, 1, 0, 1.2, F1, F2], [22.6, 9.6, 0, 1, 1.4, F1, F2], [-31.2, -12, 0, -1, 0, F2, F2]];
const RUN = 5.4;
/** The hall under the southern rim: outline, floor, height of the ceiling, pillars. */
export const HALL = { u0: -17, u1: 19, v0: 18.2, v1: 33, y: F0 + 0.1, high: 3.25 } as const;
const PILLARS: readonly (readonly [number, number, number])[] = [[-10.5, 23.0, 1.35], [-3.4, 23.4, 1.2], [3.8, 22.9, 1.3], [11.4, 23.3, 1.35], [-10.2, 28.4, 1.25], [-3.0, 28.7, 1.35], [4.2, 28.3, 1.2], [11.8, 28.6, 1.3]];
/** Openings of the hall towards the pit: middle and half width. */ const MOUTHS = [[-13.8, 1.7], [-6.8, 1.25], [7.6, 1.9], [14.6, 1.3]] as const;
/** Passages: from a to b (u, v, height of the floor), half width, height where the vault begins; the last number says how far beyond b the air goes on. */
interface Way { a: readonly [number, number, number]; b: readonly [number, number, number]; half: number; spring: number; out: number }
export const WAYS: readonly Way[] = [{ a: [-21, -12, F0], b: [-29, -20.5, F0 + 1.1], half: 1.15, spring: 1.5, out: 0 }, { a: [-29, -20.5, F0 + 1.1], b: [-47.5, -13.2, 14.05], half: 1.15, spring: 1.5, out: 7 }, /* up out of the hall to the south */ { a: [15.6, 31, F0 + 0.1], b: [21, 47.5, 16.3], half: 1.2, spring: 1.6, out: 6 }, /* from the hall up to the middle step in the east */ { a: [17, 21.5, F0 + 0.1], b: [23.6, 14.2, F1], half: 1.05, spring: 1.5, out: 1.2 }];
/** The ramp: its floor along u. West of RAMP.clay it is ordinary ground. */
export const RAMP = { v: 1.2, half: 3.9, from: -57, to: -23.5, clay: -39 } as const;
export const rampY = (u: number) => lerp(15.0, F0, smoothstep(0, 1, clamp01((u - RAMP.from) / (RAMP.to - RAMP.from)) * 0.9 + 0.05));
/** The pool at the bottom, where the ground water came in. */
export const POOL = (() => { const [x, z] = fromQuarry(8.5, -6.5); return { x, z, u: 8.5, v: -6.5, r: 5.4, y: F0 - 0.16, bed: F0 - 1.15 }; })();
const rect = (u: number, v: number, u0: number, v0: number, u1: number, v1: number) => { const a = max(u0 - u, u - u1), b = max(v0 - v, v - v1); return max(a, b) > 0 ? hypot(max(a, 0), max(b, 0)) : max(a, b); };
const pass = (w: Way, u: number, v: number): [number, number, number] => { const dx = w.b[0] - w.a[0], dz = w.b[1] - w.a[1], L = hypot(dx, dz), s = ((u - w.a[0]) * dx + (v - w.a[1]) * dz) / L, o = ((u - w.a[0]) * dz - (v - w.a[1]) * dx) / L; return [s, o, L]; };
const steps = (t: number, up: number) => { const rise = 0.27, y = t * up, k = floor(y / rise), q = y / rise - k; return lerp(y, (k + smoothstep(0.3, 1, q)) * rise, 0.62); };
const wayY = (w: Way, s: number, L: number) => { const t = clamp01(s / L), up = w.b[2] - w.a[2]; return w.a[2] + (up / L > 0.25 ? steps(t, up) : t * up); };
/** Distance on the plan to the nearest place where something is hollow, 0 at its edge. */
export const foot = (x: number, z: number) => {
  const [u, v] = toQuarry(x, z); let d = 1e9; for (const [a, b, c, e] of CUTS) d = min(d, rect(u, v, a, b, c, e)); d = min(d, rect(u, v, HALL.u0, HALL.v0 - 3, HALL.u1, HALL.v1), rect(u, v, RAMP.clay, RAMP.v - RAMP.half, RAMP.to, RAMP.v + RAMP.half));
  for (const w of WAYS) { const [s, o, L] = pass(w, u, v); d = min(d, hypot(max(0, -s, s - L), max(0, abs(o) - w.half)) || max(abs(o) - w.half, -s, s - L)); } return d;
};
/** Height of the ground outside the mouths of the passages and on the ramp: the land is dug down to this. */
export const mouthY = (x: number, z: number) => {
  const [u, v] = toQuarry(x, z); let y = 99; if (u > RAMP.from - 12 && u < RAMP.clay + 3) y = rampY(u) + max(0, RAMP.from - u) * 0.12 - 0.12 * smoothstep(RAMP.clay - 4.6, RAMP.clay - 2.6, u) + max(0, abs(v - RAMP.v) - RAMP.half + 0.3) * 1.25; for (const w of WAYS) if (w.out > 2) { const [s, o, L] = pass(w, u, v); if (s > L - 5 && s < L + w.out) y = min(y, w.b[2] + max(0, abs(o) - w.half) * 1.1 + max(0, s - L - 1) * 0.16); } return y;
};
const quarry_ = (x: number, y: number, z: number) => {
  const e = foot(x, z); if (e > 4.6) return min(e - 4.4, 1.5); const [u, v] = toQuarry(x, z), top = quarryTop(x, z) + 0.07 * (1 - smoothstep(1.7, 2.7, e)) - 0.6 * smoothstep(2.5, 4.0, e), rough = 0.05 * noise(x / 0.9 + y / 1.3, z / 0.9 - y / 1.1, 481) + 0.10 * noise(x / 3.2, z / 3.2 + y / 2.4, 482);
  if (y > top + 1.2) return 1;
  // ---- taken out in blocks: every cut a little out of line with the next one
  let c = 9; const line = (s: number, k: number) => 0.10 * noise(floor(s / 2.6 + k * 0.37), floor((y - F0) / 1.0 + 0.02) + k * 7, 483);
  for (let i = 0; i < CUTS.length; i++) { const [a, b, p, q, f] = CUTS[i]; c = min(c, max(rect(u, v, a, b, p, q) + line(abs(u - a) < 0.6 || abs(u - p) < 0.6 ? v : u, i), f - y)); }
  { const s = rampY(u) - (u < RAMP.clay - 2.2 ? 0.35 * smoothstep(RAMP.clay - 2.2, RAMP.clay - 4.2, u) : 0); c = min(c, max(abs(v - RAMP.v) - RAMP.half, u - RAMP.to - 1, RAMP.from - u, (s - y) * 0.98)); }
  // the pool
  { const r = hypot(u - POOL.u, v - POOL.v) / POOL.r + 0.10 * noise(u / 2.3, v / 2.3, 484); if (r < 1.25) c = min(c, max((r - 1.0) * 3, F0 - 1.1 * (1 - smoothstep(0.35, 1.0, r)) - y)); }
  // ---- what was left standing, and the steps
  let left = 9; for (let i = 0; i < LEFT.length; i++) { const [a, b, p, q, f] = LEFT[i]; left = min(left, block(u - a, y - (f + F0 - 1) / 2, v - b, p, (f - F0 + 1) / 2, q, 0.05) + line(u + v, i + 20) * 0.6); }
  for (const [a, b, du, dv, half, y0, y1] of FLIGHTS) { if (half <= 0) continue; const s = (u - a) * du + (v - b) * dv, o = abs((u - a) * dv - (v - b) * du); if (s < -0.4 || s > RUN + 1.2 || o > half + 0.6) continue; left = min(left, max(o - half, -s, s - RUN - 0.6, (y - y0 - steps(clamp01(s / RUN), y1 - y0)) * 0.88)); }
  // ---- the hall and the passages
  let h = max(rect(u, v, HALL.u0, HALL.v0, HALL.u1, HALL.v1) + 0.8 * rough, HALL.y - y, y - HALL.y - HALL.high - 0.25 * noise(x / 4, z / 4, 485)); for (const [a, b, p] of PILLARS) h = max(h, -block(u - a, 0, v - b, p + 0.35 * smoothstep(HALL.high - 1.1, HALL.high, y - HALL.y), 1, p + 0.35 * smoothstep(HALL.high - 1.1, HALL.high, y - HALL.y), 0.12)); for (const [a, p] of MOUTHS) h = min(h, max(abs(u - a) - p, abs(v - 17) - 1.9, HALL.y - 0.05 - y, y - HALL.y - 2.55)); c = min(c, h);
  for (const w of WAYS) { const [s, o, L] = pass(w, u, v); if (s < -1.2 || s > L + w.out || abs(o) > w.half + 1.2) continue; const f = wayY(w, s, L) - (s > L ? (s - L) * 0.02 : 0); c = min(c, max(vault(o, y - f, w.half, w.spring) + 0.7 * rough, -s - 0.4, s - L - w.out, (f - y) * 0.92)); }
  const d = smax((y - top) * 0.85, -(c + rough * 0.7), 0.07); return max(min(d, max(left + rough * 0.4, y - top - 0.4)), e - 4.4);
};
/** Its stone: sawn faces, raw rock where nobody cut, white chips on the floors. */
export const quarry: Clay = {
  key: 'quarry', dark: [0.50, 0.34], lo: [Q.x - 54, F0 - 1.7, Q.z - 40], hi: [Q.x + 44, 22.2, Q.z + 54], step: 0.19, tris: 30000, f: quarry_, hollow: (x, z) => foot(x, z) < 1.35,
  mat: (x, y, z, _nx, ny) => { const [u, v] = toQuarry(x, z), deep_ = y < quarryTop(x, z) - 1.1; return ny > 0.62 ? (hypot(u - POOL.u, v - POOL.v) < POOL.r * 1.25 && y < F0 - 0.05 ? 'limemud' : y > quarryTop(x, z) - 0.6 || y < F0 + 1.2 || u < RAMP.to ? 'limechips' : 'limegravel') : deep_ ? 'limecut' : 'limerock'; },
};
