import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { smax, smin, vault, type Clay } from './clay';
import { wild } from './lofotenland';
import { TUNNEL, TUNNEL_Y } from './lofotenplan';
/** The part of the spur the road goes through: gneiss, blasted by hand, with niches to step aside into and one chamber where the Germans keep their shells. All numbers in metres. */
const { hypot, abs, max, min, floor } = Math;
export const HALF = 2.15, NICHES = [[13.5, 1], [35, -1]] as const, STORE = { s: 24.6, side: -1, deep: 6.2, half: 2.5 } as const;
/** Nearest place on the road through the rock: [metres along it, to the side (north is less than 0), height of the road there, its length, metres beyond its ends]. */
export const along = (x: number, z: number): [number, number, number, number, number] => { let best = 1e9, at = 0, side = 0, s = 0, over = 0; const n = TUNNEL.length; let L_ = 0; for (let i = 0; i + 1 < n; i++) L_ += hypot(TUNNEL[i + 1][0] - TUNNEL[i][0], TUNNEL[i + 1][1] - TUNNEL[i][1]); for (let i = 0; i + 1 < n; i++) { const [ax, az] = TUNNEL[i], [bx, bz] = TUNNEL[i + 1], dx = bx - ax, dz = bz - az, L = hypot(dx, dz), q = ((x - ax) * dx + (z - az) * dz) / (L * L), t = clamp01(q), d = hypot(x - ax - dx * t, z - az - dz * t); if (d < best) { best = d; at = s + t * L; side = (dx * (z - az) - dz * (x - ax)) / L; over = i === 0 && q < 0 ? -q * L : i === n - 2 && q > 1 ? (q - 1) * L : 0; } s += L; } return [at, side < 0 ? -best : best, lerp(TUNNEL_Y[0], TUNNEL_Y[1], at / L_), L_, over]; };
/** The piece of the spur that is made of clay instead of ground, on the plan: less than 0 inside. */
const M = { x: 142.5, z: -6.5, hx: 20.5, hz: 15.5 } as const;
export const rim = (x: number, z: number) => { const a = max(abs(x - M.x) - M.hx + 6, 0), b = max(abs(z - M.z) - M.hz + 6, 0); return (a + b > 0 ? hypot(a, b) : max(abs(x - M.x) - M.hx, abs(z - M.z) - M.hz) + 6) - 6 + 1.3 * noise(x / 7, z / 7, 971) + 0.5 * noise(x / 2.6, z / 2.6, 972); };
export const covered = (x: number, z: number) => abs(x - M.x) < 26 && abs(z - M.z) < 20 && rim(x, z) < -0.9;
/** Layers that lean a little: some stand out, some are worn away. */
const ledges = (x: number, y: number, z: number) => { let o = 0; for (const [size, much, seed] of [[2.6, 0.95, 981], [0.9, 0.34, 982]] as const) { const q = (y + 0.34 * (z - M.z) + 1.4 * noise(x / 11, z / 11, seed + 3)) / size, k = floor(q), f = q - k, w = smoothstep(-0.3, 0.5, noise(x / 6 + k * 5.3, z / 6 - k * 3.1, seed)); o += much * w * (smoothstep(0, 0.15, f) - smoothstep(0.4, 1, f)); } return o; };
const cracks = (x: number, y: number, z: number) => 0.55 * smoothstep(0.11, 0, abs(noise(x / 5, (z + y * 0.25) / 5, 983))) + 0.2 * smoothstep(0.12, 0, abs(noise(x / 2.2, (z + y * 0.4) / 2.2, 984)));
/** Blasted, not hewn: flat broken faces with sharp edges. */
const blasted = (x: number, y: number, z: number) => 0.26 * noise(x / 1.5 + y / 2.3, z / 1.5 - y / 1.9, 985) + 0.13 * noise(x / 0.62, z / 0.62 + y / 0.7, 986);
const caves = (x: number, y: number, z: number) => {
  const [s, o, f, L, over] = along(x, z); if (abs(o) > 11 || over > 14) return 9; const r = blasted(x, y, z), wide = HALF + 0.35 * noise(s / 4.5, 1.7, 987) + 0.5 * smoothstep(5, 0, min(s, L - s)); let c = max(vault(o, y - f, wide, 1.75 + 0.25 * noise(s / 3.1, 4.4, 988)) + r, over - 12);
  for (const [at, sg] of NICHES) c = min(c, max(vault(s - at, y - f, 1.05, 1.35) + r * 0.6, -sg * o, sg * o - HALF - 1.7));
  { const { s: at, side: sg, deep, half } = STORE, u = s - at, v = sg * o; c = min(c, max(vault(u, y - f, 0.95, 1.25) + r * 0.4, -v, v - HALF - 2.2)); c = min(c, max(smax(max(abs(u) - half, HALF + 1.5 - v, v - HALF - 1.5 - deep + 0.0), y - f - 2.75 + 0.05 * u * u, 0.6) + r * 0.8)); }
  return max(c, (f - y) * 0.95);
};
const rock = (x: number, y: number, z: number) => {
  const e = rim(x, z); if (e > 2) return min(e, 4); const g = wild(x, z), n = 0.22 * noise(x / 1.4 + y / 1.7, z / 1.4 - y / 1.5, 989), deep = smoothstep(-0.5, -4, e), top = g + 0.16 + deep * (1.5 * max(0, noise(x / 5.2, z / 5.2, 990)) + 0.5 * noise(x / 1.9, z / 1.9, 991)) + n * 0.6;
  /* the ground is a height, so where it is steep the way to it is shorter than straight down */ const gx = (wild(x + 1, z) - wild(x - 1, z)) / 2, gz = (wild(x, z + 1) - wild(x, z - 1)) / 2, lean = 1 / Math.sqrt(1 + gx * gx + gz * gz), wall = smoothstep(0.85, 0.55, lean) * deep;
  const d = smax((y - top) * lean * 0.9 - wall * (ledges(x, y, z) - cracks(x, y, z)) * 0.9 - n * 0.5, e * 0.8, 0.4); return max(d, -caves(x, y, z));
};
export const tunnel: Clay = {
  key: 'tunnel', dark: [0.42, 0.5], lo: [M.x - 27, 3.2, M.z - 20.5], hi: [M.x + 27, 31.4, M.z + 20.5], step: 0.24, tris: 46000, f: rock, hollow: covered,
  mat: (x, y, z, _nx, ny) => { const [, o, f] = along(x, z); if (caves(x, y, z) < 0.35 && y < wild(x, z) - 1.2) return ny > 0.6 && y < f + 0.35 ? 'gneissfloor' : 'gneissin'; void o; return ny > 0.72 ? 'gneissmoss' : 'gneiss'; },
};
/** Is this spot of the ground dug down to the road at one of the mouths? Returns how high the ground may lie. */
export const mouth = (x: number, z: number) => { const [, o, f, , over] = along(x, z); return over <= 0 && !covered(x, z) || (over > 0 && over < 12) ? f - 0.1 + max(0, abs(o) - HALF - 0.7) * 1.25 + max(0, over - 8) * 0.4 : 99; };
void smin;
