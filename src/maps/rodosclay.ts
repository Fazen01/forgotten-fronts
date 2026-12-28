import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { smax, vault, type Clay } from './clay';
/** The castle rock of Rhodes: a table of grey limestone with the great stairs in the west, a goat path in the north above the sea, fallen stone in the east, and inside it a cistern with vaults, a water tunnel and hidden stairs up into the yard. All numbers in metres. */
const { hypot, abs, max, min, floor, sqrt } = Math;
export const ROCK = { x: 87.4, z: -60, top: 28, hx: 38.5, hz: 27.5 } as const;
/** Distance to the edge of the table on the plan, negative inside. */
export const rim = (x: number, z: number) => { const u = abs(x - ROCK.x) / ROCK.hx, v = abs(z - ROCK.z) / ROCK.hz, r = (u ** 2.6 + v ** 2.6) ** (1 / 2.6); return (r - 1) * 31 - 5.2 * smoothstep(0.05, 0.9, noise(x / 13, z / 13, 861)) - 1.6 * smoothstep(-0.1, 0.8, noise(x / 5.5, z / 5.5, 872)) + 0.5 * noise(x / 3.5, z / 3.5, 862); };
type P3 = readonly [number, number, number];
/** Ways that lie on the outside of the rock: points (x, z, height), half width, steps? */
export interface Path { p: readonly P3[]; half: number; steps: boolean }
export const OUTER = { stairs: { p: [[29.5, -51.4, 13.1], [43.5, -55.4, 19.6], [46.6, -56.3, 19.7], [60.2, -60, 28.02]], half: 2.3, steps: true }, goat: { p: [[29.5, -61, 13.35], [36.5, -67.4, 13.85], [45, -72, 14.2], [54, -78, 16.3], [64, -83.4, 19.4], [77, -87.6, 23.0], [88, -87.6, 26.0], [95.6, -83.6, 28.02]], half: 1.25, steps: false }, scree: { p: [[112.5, -59.4, 28.05], [121, -56, 24.6], [128.4, -47, 19.2], [130.6, -35.4, 13.6], [133, -25.6, 9.2]], half: 3.0, steps: false } } as const satisfies Record<string, Path>;
/** The cistern: middle, half sizes, floor, water. */
export const CISTERN = { x: 80, z: -56, hx: 10, hz: 5.5, y: 16, water: 15.72, bed: 15.1 } as const;
/** The passages inside. */
export const INNER = { tunnel: { p: [[52.6, -28.6, 16.7], [58, -35.4, 16.5], [66, -45, 16.1], [71.5, -53, 16]], half: 1.15, steps: false }, hidden: { p: [[89, -56, 16], [102.8, -53.4, 22.3], [104.6, -49.6, 24.0], [96.6, -48.2, 28.0], [94, -47.9, 28.0]], half: 1.1, steps: true } } as const satisfies Record<string, Path>;
/** The two round shafts through which water was drawn: x, z, and half their width. */ export const SHAFTS = [[77.5, -53.2], [83, -59]] as const, SHAFT_R = 0.85;
/** Nearest place on a way: [how far along in metres, to the side, height there, length, distance beyond the ends]. */
export const along = (w: Path, x: number, z: number): [number, number, number, number, number] => {
  let best = 1e9, at = 0, y = 0, s = 0, over = 0; const n = w.p.length; for (let i = 0; i + 1 < n; i++) { const [ax, az, ay] = w.p[i], [bx, bz, by] = w.p[i + 1], dx = bx - ax, dz = bz - az, L = hypot(dx, dz), q = ((x - ax) * dx + (z - az) * dz) / (L * L), t = clamp01(q), d = hypot(x - ax - dx * t, z - az - dz * t); if (d < best) { best = d; at = s + t * L; y = lerp(ay, by, t); over = i === 0 && q < 0 ? -q * L : i === n - 2 && q > 1 ? (q - 1) * L : 0; } s += L; } return [at, best, y, s, over];
};
const tread = (y: number, s: number, up: boolean) => { if (!up) return y; const rise = 0.27, q = y / rise, k = floor(q), f = q - k; void s; return (k + smoothstep(0.62, 1, f)) * rise; };
/** Layers of the limestone: some stand out, some are worn away, and never the same all the way round. */
const ledges = (x: number, y: number, z: number) => { let o = 0; for (const [size, much, seed] of [[3.4, 1.25, 864], [1.3, 0.5, 874]] as const) { const q = (y + 1.6 * noise(x / 17, z / 17, 863 + seed)) / size, k = floor(q), f = q - k, w = smoothstep(-0.25, 0.5, noise(x / 9 + k * 5.3, z / 9 - k * 3.1, seed)); o += much * w * (smoothstep(0, 0.14, f) - smoothstep(0.35, 1, f)); } return o; };
/** Cracks that run down the face. */
const cracks = (x: number, z: number) => { const a = abs(noise(x / 6.5, z / 6.5, 875)), b = abs(noise(x / 2.9, z / 2.9, 876)); return 0.9 * smoothstep(0.10, 0, a) + 0.35 * smoothstep(0.10, 0, b); };
const flare = (h: number) => (h > 0 ? 0.13 * h + 0.032 * h * h : 0);
const groin = (u: number, v: number) => { const a = (u / 5 - floor(u / 5)) * 2 - 1, b = (v / 5.5 - floor(v / 5.5)) * 2 - 1; return max(sqrt(max(0, 1 - a * a)), sqrt(max(0, 1 - b * b))); };
const PILLARS = [-5, 0, 5] as const;
/** The hollows: cistern, tunnel, stairs, shaft. Negative inside. */
const caves = (x: number, y: number, z: number) => {
  const C = CISTERN, u = x - C.x, v = z - C.z; let c = 9;
  if (abs(u) < C.hx + 3 && abs(v) < C.hz + 3) { const wall = max(abs(u) - C.hx, abs(v) - C.hz), ceil = C.y + 3.3 + 2.3 * groin(u + 10, v + 5.5), px = max(abs(u + 1.4) - 6.6, 0), pz = max(abs(v) - 4.0, 0), pool = px + pz > 0 ? hypot(px, pz) : max(abs(u + 1.4) - 6.6, abs(v) - 4.0), low = lerp(C.bed, C.y, smoothstep(-2.1, 0.05, pool)); let h = max(wall, y - ceil, (low - y) * 0.8); for (const p of PILLARS) { const w = 0.42 + 0.5 * smoothstep(C.y + 2.5, C.y + 3.6, y) + 0.12 * smoothstep(C.y + 0.2, C.y - 0.1, y); h = max(h, w - max(abs(u - p), abs(v))); } c = h; }
  if (y > CISTERN.y + 3) for (const [a, b] of SHAFTS) c = min(c, max(hypot(x - a, z - b) - SHAFT_R, y - ROCK.top - 1));
  for (const w of [INNER.tunnel, INNER.hidden] as Path[]) { const [s, o, fy, L, over] = along(w, x, z); if (o > w.half + 2) continue; const f = tread(fy, s, w.steps), k = vault(o, y - f, w.half, w.p[0][2] > 16.2 ? 1.35 : 1.5); c = min(c, max(k, (f - y) * 0.9, over - 0.6 - (w.steps && s > L - 1 ? 1 : 0))); if (w.steps && s > L - 13) c = min(c, max(o - w.half - 0.05 * max(0, y - ROCK.top), (f - y) * 0.9, L - 9.2 - s)); /* the last steps lie under the open sky */ }
  return c;
};
export const topAt = (x: number, z: number) => ROCK.top + 0.10 * noise(x / 6, z / 6, 865) + 0.05 * noise(x / 1.7, z / 1.7, 866);
const rock_ = (x: number, y: number, z: number) => {
  const e = rim(x, z); let near = e - 9; const ways: [number, number, number, number, number, Path][] = []; for (const w of Object.values(OUTER) as Path[]) { const a = along(w, x, z); near = min(near, a[1] - w.half - 5); ways.push([...a, w]); } if (near > 1.5) return min(near, 4);
  const rough = 0.10 * noise(x / 1.1 + y / 1.6, z / 1.1 - y / 1.3, 867) + 0.22 * noise(x / 3.4, z / 3.4 + y / 2.6, 868);
  const top = topAt(x, z) - 0.7 * smoothstep(-1.8, 0.4, e); let d = smax((e - flare(ROCK.top - y) - ledges(x, y, z) + cracks(x, z) * smoothstep(0, 1.5, ROCK.top - y) + rough * 1.6) * 0.8, (y - top) * 0.95, 0.35);
  // the ways on the outside: stone below them, free air above them
  for (const [s, o, fy, , over, w] of ways) { if (o > w.half + 9) continue; const loose = w === OUTER.scree, f = tread(fy, s, w.steps) + (loose ? 0.35 * noise(x / 2.1, z / 2.1, 869) + 0.14 * noise(x / 0.7, z / 0.7, 870) - 0.1 * o * o * 0.12 : w.steps ? 0 : 0.10 * noise(x / 1.5, z / 1.5, 871)), side = o - w.half; if (over < 1.5) d = max(d, -max(side + 0.1, (f - y) * 0.9, over - 1)); d = min(d, max((side - max(0, f - y) * (loose ? 0.8 : 0.26) + (loose ? 0 : rough * 1.2)) * (loose ? 0.7 : 0.88), (y - f + (w.steps && o > w.half - 0.42 ? -0.24 : 0)) * 0.9, over - 0.4)); }
  return max(d, -caves(x, y, z) - rough * 0.25);
};
/** True where the rock covers the ground well, so that the ground gives way to it. */
export const covered = (x: number, z: number) => rim(x, z) < -0.6;
export const castleRock: Clay = {
  key: 'castle', dark: [0.52, 0.30], lo: [26, 8, -98], hi: [141, 29.4, -21], step: 0.25, tris: 44000, f: rock_, hollow: covered,
  mat: (x, y, z, _nx, ny) => { const C = CISTERN; if (abs(x - C.x) < C.hx + 0.6 && abs(z - C.z) < C.hz + 0.6 && y < C.y + 6.4) return ny > 0.6 && y > C.y - 0.3 ? 'islestep' : 'islecistern'; for (const w of [OUTER.stairs, INNER.hidden, INNER.tunnel] as Path[]) { const [, o, fy] = along(w, x, z); if (o < w.half + 0.5 && y < fy + 3.3 && y > fy - 0.6) return w === OUTER.stairs ? (ny > 0.35 || o < w.half + 0.05 ? 'islestep' : 'isleroc') : ny > 0.5 ? 'islestep' : 'islehewn'; } const [, o] = along(OUTER.scree, x, z); if (o < 4.5 && y < ROCK.top - 0.4 && ny > 0.3) return 'islescree'; return ny > 0.66 ? 'isleyard' : 'isleroc'; },
};
