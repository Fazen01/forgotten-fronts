import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { CHURCH, DECK, ISLET, SPUR } from './lofotenplan';
import { seg, type P2 } from './shapes';
/** The northern island as formulas: coast, meadows, the rock wall behind them, the spur that comes down to the sea, the bare headland. */
/** The coast of the main island, once round; the open sea lies in the south. */
const COAST: P2[] = [[-420, 84], [-300, 88], [-262, 88], [-238, 92], [-214, 90], [-192, 80], [-172, 73], [-152, 67], [-134, 54], [-122, 42], [-112, 26], [-104, 10], [-92, -4], [-74, -11], [-50, -11], [-30, -12], [-6, -10], [14, -9], [36, -6], [50, -5], [64, 0], [72, 10], [75, 24], [77, 29.6], [113, 29.6], [120, 36], [130, 50], [137, 66], [148, 75], [160, 72], [170, 65], [182, 68], [196, 77], [214, 81], [232, 79], [246, 69], [262, 63], [300, 58], [420, 50], [420, -420], [-420, -420]];
const smin = (a: number, b: number, k: number) => { const h = clamp01(0.5 + (0.5 * (b - a)) / k); return lerp(b, a, h) - k * h * (1 - h); };
/** Metres inland from the sea, less than 0 in the water. */
export const inside = (x: number, z: number) => { let inn = false; for (let a = 0, b = COAST.length - 1; a < COAST.length; b = a++) if (COAST[a][1] > z !== COAST[b][1] > z && x < ((COAST[b][0] - COAST[a][0]) * (z - COAST[a][1])) / (COAST[b][1] - COAST[a][1]) + COAST[a][0]) inn = !inn; const d = seg(x, z, [...COAST, COAST[0]])[0], town = x > 74 && x < 116 && z > 14 ? 0.15 : 1; return (inn ? d : -d) + town * (1.9 * noise(x / 15, z / 15, 911) + 0.8 * noise(x / 5, z / 5, 912)); };
/** The same for the islet with the big quay. */
export const islet = (x: number, z: number) => { const u = Math.abs(x - ISLET.x) / ISLET.rx, v = Math.abs(z - ISLET.z) / ISLET.rz; return (1 - (u ** 3 + v ** 3) ** (1 / 3)) * 24 + 0.9 * noise(x / 9, z / 9, 913); };
/** How steep the shore is: a flat beach in the west, a low shore in the village, cliffs round the headland. */
const steep = (x: number, z: number) => lerp(lerp(0.10, 0.42, smoothstep(-206, -176, x)), 1.35, smoothstep(136, 162, x) * smoothstep(-10, 10, z));
/** The wall of rock in the north. Nobody climbs it. */
export const foot = (x: number) => -119 - 5 * noise(x / 33, 3.1, 914) - 2 * noise(x / 9, 7.7, 915) - 7 * Math.exp(-(((x - CHURCH.x) / 34) ** 2));
/** Sharp ridges and gullies, 0 to 1. */
export const crest = (x: number, z: number, seed: number) => { let a = 1, s = 0, f = 1, w = 1, t = 0; for (let i = 0; i < 4; i++) { const n = 1 - Math.abs(noise((x / 118) * f, (z / 150) * f, seed + i) * 2.05), v = n * n * w; s += v * a; t += a; w = clamp01(v * 1.6); a *= 0.5; f *= 2.05; } return s / t; };
/** The spur: how high its ridge lies here, and how far away it is. */
const SPINE = SPUR.map(([x, z]) => [x, z] as P2), LONG = (() => { const o = [0]; for (let i = 1; i < SPUR.length; i++) o.push(o[i - 1] + Math.hypot(SPUR[i][0] - SPUR[i - 1][0], SPUR[i][1] - SPUR[i - 1][1])); return o; })();
export const spur = (x: number, z: number): [number, number] => { const [d, s] = seg(x, z, SPINE); let i = 1; while (i < LONG.length - 1 && LONG[i] < s) i++; return [d, lerp(SPUR[i - 1][2], SPUR[i][2], (s - LONG[i - 1]) / (LONG[i] - LONG[i - 1]))]; };
/** The land before people came. */
export const wild = (x: number, z: number) => {
  const d = inside(x, z), n = noise(x / 44, z / 44, 921) + 0.42 * noise(x / 15, z / 15, 922) + 0.13 * noise(x / 5, z / 5, 923); let h = 2.05 + 0.074 * Math.max(0, d - 8) + 0.75 * n * smoothstep(4, 26, d);
  /* knolls of bare rock that break the view on the shelf */ for (const [a, b, r, u] of [[-116, -52, 12, 3.2], [-34, -52, 13, 3.4], [-6, -92, 14, 3.4], [52, -72, 14, 4.0], [70, -34, 11, 2.6], [96, -84, 13, 3.4], [-212, -76, 16, 3.6], [-206, 20, 14, 2.8], [-128, -4, 11, 2.6], [30, -36, 9, 1.8], [104, -22, 10, 2.4], [-190, 40, 11, 1.8], [186, -76, 14, 3.4], [214, -18, 14, 3.0], [178, 8, 10, 2.2], [232, 24, 11, 2.2]] as const) h += u * Math.exp(-(((x - a) ** 2 + (z - b) ** 2) / (r * r))) * (1 + 0.35 * noise(x / 4, z / 4, 924));
  { const c = Math.hypot(x - CHURCH.x, (z - CHURCH.z + 2) * 0.92); h = lerp(h, CHURCH.y + 0.3 * n, smoothstep(44, 19, c)); }
  /* the headland: a bare plateau over the sea */ h += 6.9 * smoothstep(150, 168, x) * smoothstep(1, 12, d) * lerp(0.55, 1, smoothstep(-50, 6, z));
  const wall = foot(x), up = wall - z; if (up > 0) { const hi = smoothstep(8, 60, up), c = crest(x + 34 * hi * noise(x / 66, z / 50, 937), z + 20 * hi * noise(x / 47, z / 47, 938), 931); let r = up * (0.78 + 0.85 * c) + 5 * smoothstep(0, 5, up) * (0.4 + c) + 3 * noise(x / 7, z / 7, 932) * smoothstep(2, 14, up); /* ledges: the wall is built of beds of rock, and snow lies on them */ r += hi * (1.5 + 3.4 * clamp01(0.5 + 1.3 * noise(x / 58, r / 34, 940))) * Math.sin(r / 4.3 + 0.55 * Math.sin(r / 11) * 2 + 4.4 * noise(x / 74, z / 74, 939)); h += r; }
  { const [r, y] = spur(x, z), side = 13 + 0.32 * Math.max(0, y - 8), rough = 2.4 * noise(x / 10, z / 10, 933) + 1.1 * noise(x / 3.6, z / 3.6, 934), k = smoothstep(side + 6, side * 0.34, r + rough * 0.9); if (k > 0) h = Math.max(h, lerp(h, y + rough * 0.55, k)); }
  const g = steep(x, z); h = smin(h, 0.32 + Math.max(d, -1) * g + 1.1 * Math.max(0, d - 48) + (g > 0.8 ? 1.6 * smoothstep(0, 3, d) : 0), 1.1);
  if (d < 1) { const w = 13 * noise(x / 31, z / 31, 936), bay = smoothstep(-152, -92, x + w) * smoothstep(138, 100, x + w) * smoothstep(112, 60, z + w), bed = -0.30 - 0.92 * smoothstep(0, -9, d) - lerp(1, 0, bay) * (0.035 * Math.max(0, -d - 6) + 3.2 * smoothstep(-14, -60, d)) + 0.16 * noise(x / 6, z / 6, 935); h = lerp(bed, h, smoothstep(-1, 1, d)); }
  const q = islet(x, z); if (q > -9) { const top = DECK - 0.07 + 2.9 * Math.exp(-(((x + 17) / 7) ** 2 + ((z - 57) / 7) ** 2)) + 2.0 * Math.exp(-(((x - 33) / 6) ** 2 + ((z - 60) / 6) ** 2)) + 0.05 * n; h = Math.max(h, q > 0 ? Math.min(top, 0.25 + q * 0.62) : -0.3 + 0.16 * q); }
  return h;
};
/** Height of the land beyond the edge of the map: the wall of peaks in the north, the island's own hills beside it, open sea in the south with a few far islands. */
export const peaks = (x: number, z: number, e: number, out: number) => {
  const r = Math.hypot(x, z), a = Math.atan2(x, -z), big = crest(x * 0.30, z * 0.30, 941), small = crest(x * 0.9, z * 0.9, 951), land = smoothstep(120, -160, z + 0.10 * Math.abs(x) + 34 * noise(x / 160, 1.3, 961)), high = (150 + 560 * big + 120 * small) * smoothstep(0, 420, out) * lerp(0.42, 1, smoothstep(0, -500, z)) * (0.74 + 0.26 * Math.cos(a * 2)), near = lerp(e, -9, smoothstep(0, 46, out) * (1 - land));
  const far = smoothstep(1500, 2000, r) * smoothstep(0.35, 0.75, noise(a * 3.1, 5.2, 962) + 0.42) * (120 + 330 * crest(x * 0.42, z * 0.42, 963)); return Math.max(lerp(near, Math.max(near, high), land * smoothstep(0, 90, out)), z > 0 ? -9 + far : -9);
};
