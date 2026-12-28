import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { smax, smin, vault, type Clay } from './clay';
import { TEMPLES } from './burmaplan';
/** The brick temples north of the golden hill, as formulas: a great one with a vaulted walk inside, a hidden stair in its core and a tower on its roof, and small shrines and bells of brick in the forest. Weather, roots and shells have worked on all of them. All numbers in metres. */
const { hypot, abs, max, min, floor } = Math;
/** Height of the ground round the great temple. */ export const FOOT = 4.8;
/** Half sizes of the great temple: core, walk round it, outer face; heights over the ground of its floor, of the walk on the roof and of the block the tower stands on. */
export const T = { core: 4.6, mid: 6.0, face: 9.0, floor: 0.5, roof: 7.4, block: 10.4 } as const;
type P3 = readonly [number, number, number];
/** The stair inside the core: east, north, height. It turns once and comes out on the roof in the west. */
const STAIR: readonly P3[] = [[4.4, 0, 0.5], [2.6, 0, 0.5], [2.6, 0.5, 0.5], [2.6, 2.6, 2.0], [-2.6, 2.6, 5.7], [-2.6, 0.2, 7.4], [-2.6, 0, 7.4], [-6.2, 0, 7.4]];
/** Fallen brick in the north, over which one climbs from the forest to the roof. */
const SLIDE: readonly P3[] = [[-6.4, 23.5, -0.4], [-6.2, 21.5, 0.0], [-6.0, 9.6, 7.0], [-6.0, 7.4, 7.42]];
const near = (p: readonly P3[], u: number, v: number): [number, number, number, number] => { let best = 1e9, y = 0, s = 0, at = 0, over = 0; for (let i = 0; i + 1 < p.length; i++) { const [ax, az, ay] = p[i], [bx, bz, by] = p[i + 1], dx = bx - ax, dz = bz - az, L = hypot(dx, dz), q = ((u - ax) * dx + (v - az) * dz) / (L * L), t = clamp01(q), d = hypot(u - ax - dx * t, v - az - dz * t); if (d < best) { best = d; y = lerp(ay, by, t); at = s + t * L; over = i === 0 && q < 0 ? -q * L : i === p.length - 2 && q > 1 ? (q - 1) * L : 0; } s += L; } return [best, y, at, over]; };
const tread = (y: number) => { const q = (y - 0.5) / 0.265, k = floor(q); return 0.5 + (k + smoothstep(0.6, 1, q - k)) * 0.265; };
/** Pointed vault, a little higher than a round one. */
const arch = (s: number, y: number, half: number, spring: number) => (y < spring ? abs(s) - half : hypot(abs(s) + half * 0.28, (y - spring) * 0.92) - half * 1.28);
/** Rows of moulded brick: how far the wall stands out at this height. */
const bands = (h: number, foot: number, top: number) => 0.17 * smoothstep(foot + 0.85, foot + 0.65, h) + 0.13 * smoothstep(top - 1.7, top - 1.6, h) * smoothstep(top - 1.25, top - 1.35, h) + 0.16 * smoothstep(top - 0.95, top - 0.8, h) + 0.16 * smoothstep(top - 0.5, top - 0.38, h);
const worn = (x: number, y: number, z: number, s: number) => 0.10 * noise(x / 1.3 + y / 1.7, z / 1.3 - y / 1.4, 971 + s) + 0.30 * smoothstep(0.32, 0.78, noise(x / 2.7 + y / 3.1, z / 2.7 + y / 2.2, 972 + s)) + 0.10 * smoothstep(0.35, 0.6, noise(x / 0.75 + y / 0.6, z / 0.75 - y / 0.7, 973 + s));
/** Bell of brick with its rings, h over its foot, r its half width. */
const bell = (d: number, h: number, r: number, tall: number) => { const t = h / tall, q = t < 0 ? r * 1.08 : t < 0.08 ? r * 1.08 : t < 0.42 ? r * (0.98 - 0.26 * ((t - 0.08) / 0.34) ** 1.6) : t < 0.5 ? r * 0.60 : r * 0.50 * max(0, 1 - (t - 0.5) / 0.52) ** 0.9 + 0.06 * r * smoothstep(0.2, 0.8, abs(((t * 14) % 1) * 2 - 1)); return max((d - max(0.02, q)) * 0.82, h - tall); };
const great = (x: number, y: number, z: number) => {
  const u = x - TEMPLES.x, v = TEMPLES.z - z, h = y - FOOT, a = abs(u), b = abs(v), sq = max(a, b), far = max(sq - 13.6, h - 21); if (far > 1.6 && !(u < -2 && u > -11 && v > 9 && v < 26)) return min(far, 4);
  const w = worn(x, y, z, 0), side = min(a, b);
  /* the floor it stands on, two steps up */ let d = smax(sq - 10.6, h - 0.5, 0.05); d = min(d, smax(sq - 11.1, h - 0.25, 0.05)); d = min(d, max(smax(side - 3.0, sq - 14.0, 0.05), h - 0.5)); d = min(d, max(side - 3.3, sq - 14.5, h - 0.25));
  /* walls and roof of the block */ const out = bands(h, T.floor, T.roof) + 0.12 * smoothstep(8.0, 8.15, side) - 0.02, frame = side > 3.2 && side < 6.8 ? 0.13 * smoothstep(1.02, 0.9, abs(side - 5)) * smoothstep(3.75 - 1.1 * abs(side - 5), 3.6 - 1.1 * abs(side - 5), h - 0.5) : 0, body = smax((sq - T.face - out - frame) * 0.92, h - T.roof, 0.06); d = min(d, body);
  /* parapet with gaps like teeth */ { const t = ((side + 0.7) / 1.4) % 1, tooth = smoothstep(0.5, 0.44, abs(t - 0.5) * 1) > 0 && abs(t - 0.5) < 0.32 ? 1.08 : 0.46; d = min(d, max(abs(sq - 8.95) - 0.30, h - T.roof - tooth)); }
  /* the four porches */ d = min(d, max(side - 2.35 - 0.7 * bands(h, 0.5, 5.2), sq - 13.0, h - 5.2 + 0.55 * max(0, side - 0.6)), max(side - 1.95, sq - 13.0, h - 6.2 + 1.35 * side));
  /* block, steps and tower on the roof */ d = min(d, smax((sq - T.core - 0.8 * bands(h, T.roof, T.block)) * 0.92, h - T.block, 0.05), max(sq - 3.9, h - T.block - 0.55), max(sq - 3.45, h - T.block - 1.1));
  { const t = clamp01((h - 11.4) / 8.6), half = 3.05 * (1 - 0.70 * t ** 1.9), corner = (a ** 5 + b ** 5) ** 0.2, rib = 0.16 * smoothstep(0.62, 0.5, side / half) + 0.12 * smoothstep(0.28, 0.2, side / half), ring = 0.07 * smoothstep(0.3, 0.7, abs(((h * 1.05) % 1) * 2 - 1)); d = min(d, max((corner - half - rib - ring) * 0.86, h - 19.6 - 0.9 * noise(x / 1.1, z / 1.1, 975) - 0.5 * u)); }
  /* small bells on the corners of the roof; one has fallen */ if (h > 6.8 && sq > 6 && !(u < 0 && v > 0)) d = min(d, max(max(abs(a - 7.35), abs(b - 7.35)) - 0.85, h - T.roof - 0.45), bell(hypot(a - 7.35, b - 7.35), h - T.roof - 0.45, 0.78, 2.7));
  d += w * (h > 0.9 ? 1 : 0.25);
  /* hollows: the walk round the core, the four ways in, niches, windows, the stair */
  const f = T.floor - h; let c = max(arch(sq - T.mid, h - T.floor, 1.4, 2.1), f); c = min(c, max(arch(side, h - T.floor, 1.15, 2.05), f, 6.0 - sq, sq - 13.8)); c = min(c, max(arch(side, h - T.floor, 1.05, 1.7), f, 3.5 - sq, sq - 5)); c = min(c, max(arch(side - 5, h - 1.55, 0.44, 0.9), 1.55 - h, 7 - sq, sq - 9.9)); c = min(c, max(arch(side, h - T.roof - 0.02, 0.8, 1.35), T.roof + 0.02 - h, 3.9 - sq, sq - 5.6));
  { const [o, sy, , over] = near(STAIR, u, v), g = h > 0.2 ? tread(sy) : sy; c = min(c, max(arch(o, h - g, 0.82, 1.45), (g - h) * 0.9, over - 0.4)); }
  /* the vault has come down in two places */ c = min(c, max(hypot(u - 6.2, v + 5.9) - 1.75 - 0.7 * noise(x / 1.5, z / 1.5, 976), 3 - h, h - 9.4), max(hypot(u - 4.0, v - 6.2) - 1.1 - 0.5 * noise(x / 1.3, z / 1.3, 977), 3 - h, h - 9));
  d = max(d, -(c + 0.06 * noise(x / 0.9, z / 0.9 + y / 0.8, 978) * (h > 0.7 ? 1 : 0)));
  /* what came down lies below */ for (const [p, q, r, t] of [[6.3, -6.0, 1.5, 0.55], [4.0, 6.4, 1.1, 0.4]] as const) d = min(d, (h - T.floor - t * (1 - hypot(u - p, v - q) / r) - 0.16 * noise(x / 0.6, z / 0.6, 979)) * 0.7 + max(0, hypot(u - p, v - q) - r - 0.4));
  { const [o, sy, , over] = near(SLIDE, u, v); if (o < 7) { const lump = 0.34 * noise(x / 1.5, z / 1.5, 980) + 0.24 * noise(x / 0.62, z / 0.62 + y, 981), top = sy + lump * smoothstep(8.5, 10, v) - 0.085 * max(0, o - 0.8) ** 2; if (v < 9.4 && h > T.roof - 0.1) d = max(d, -max(o - 1.7, T.roof + 0.03 - h, 5.4 - v)); d = min(d, max((h - top) * 0.76, o - 5.2, over - 0.3, 6.2 - v)); } }
  return d;
};
const inside = (x: number, y: number, z: number) => { const u = abs(x - TEMPLES.x), v = abs(z - TEMPLES.z), h = y - FOOT, sq = max(u, v); return h < 6.6 ? sq < 8.6 : h < 9.6 && sq < 4.1; };
export const greatTemple: Clay = {
  key: 'temple', dark: [0.47, 0.34], lo: [TEMPLES.x - 15.2, 3.6, TEMPLES.z - 25], hi: [TEMPLES.x + 15.2, 26.4, TEMPLES.z + 15.2], step: 0.2, tris: 46000, f: great,
  /* white plaster is left where the rain does not reach */ paint: (x, y, z) => { const h = y - FOOT, n = noise(x / 2.3 + y / 3.3, z / 2.3 - y / 2.9, 983) + 0.5 * noise(x / 0.9, z / 0.9 + y / 0.8, 984); return inside(x, y, z) ? (n + 0.10 - 0.25 * smoothstep(0.5, 1.2, h)) * 0.9 : (n + 0.62 - 0.32 * smoothstep(3.5, 6, h) * smoothstep(7.4, 6.8, h) + 0.4 * smoothstep(9, 12, h)) * 0.9; },
  mat: (x, y, z, _nx, ny) => { const h = y - FOOT, u = x - TEMPLES.x, v = TEMPLES.z - z, [o] = near(SLIDE, u, v); if (o < 5 && v > 6.4 && ny > 0.3 && h < 7.7 && (v > 9.4 || o < 1.7)) return 'templerubble'; if (ny > 0.62) return inside(x, y, z) || h < 1 ? 'templefloor' : h > 7.2 && h < 7.7 && noise(x / 2.2, z / 2.2, 985) < 0.1 ? 'templefloor' : 'templemoss'; return 'templebrick'; },
};
// ------------------------------------------------------------------ the small ones
/** Small shrines and bells: middle, height of the ground, kind, turn of the door (0 = south, a quarter turn each), and a number for its weather. */
export interface Small { x: number; z: number; y: number; kind: 'cell' | 'bell'; turn: 0 | 1 | 2 | 3; seed: number; size: number }
export const SMALL: readonly Small[] = [
  { x: 9.5, z: -99.5, y: 4.8, kind: 'cell', turn: 1, seed: 3, size: 1 }, { x: 48.5, z: -100, y: 4.8, kind: 'bell', turn: 0, seed: 5, size: 1 }, { x: 48, z: -129, y: 4.8, kind: 'cell', turn: 3, seed: 8, size: 1.1 }, { x: 7, z: -131, y: 4.8, kind: 'bell', turn: 0, seed: 11, size: 0.8 },
  { x: -18, z: -103, y: 5.0, kind: 'bell', turn: 0, seed: 14, size: 1.15 }, { x: -48, z: -117, y: 5.6, kind: 'cell', turn: 0, seed: 17, size: 1 }, { x: 72, z: -101, y: 4.8, kind: 'cell', turn: 2, seed: 20, size: 1.05 }, { x: 84, z: -122, y: 5.2, kind: 'bell', turn: 0, seed: 23, size: 1 }, { x: -86, z: -90, y: 6.2, kind: 'bell', turn: 0, seed: 26, size: 0.9 },
];
const small = (s: Small) => (x: number, y: number, z: number) => {
  const k = s.size, X = (x - s.x) / k, Z = (z - s.z) / k, [u, v] = s.turn === 0 ? [X, Z] : s.turn === 1 ? [-Z, X] : s.turn === 2 ? [-X, -Z] : [Z, -X], h = (y - s.y) / k, a = abs(u), b = abs(v), sq = max(a, b), w = worn(x, y, z, s.seed * 7), n = noise(x / 1.4, z / 1.4, 986 + s.seed); let d: number;
  if (s.kind === 'cell') {
    d = min(smax(sq - 3.3, h - 0.3, 0.05), smax((sq - 2.75 - bands(h, 0.3, 3.9) * 0.85 - 0.10 * smoothstep(2.25, 2.35, min(a, b))) * 0.92, h - 3.9, 0.05), max(sq - 2.3, h - 4.45), max(sq - 1.95, h - 4.95), bell(hypot(u, v), h - 4.95, 1.62, 4.4)); d = min(d, max(a - 1.55 - 0.6 * bands(h, 0.3, 3.2), v - 3.7, -v, h - 3.2 + 0.5 * max(0, a - 0.4)), max(a - 1.25, v - 3.7, -v, h - 4.1 + 1.25 * a)); d += w * (h > 0.6 ? 0.9 : 0.2);
    /* the top is broken off slantwise */ d = smax(d, h - 7.6 - 0.8 * u * (s.seed % 2 ? 1 : -1) - 0.6 * n, 0.1); let c = max(max(sq - 1.6, h - 2.35 - 1.15 * (1 - (sq / 1.6) ** 2)), 0.3 - h); c = min(c, max(arch(a, h - 0.3, 0.72, 1.75), 0.3 - h, -v, v - 4.4), max(arch(b, h - 1.35, 0.34, 0.7), 1.35 - h, a - 3.6)); if (s.seed % 3 === 2) c = min(c, max(hypot(u + 1.6, v + 1.7) - 1.35 - 0.6 * n, 1.7 - h)); d = max(d, -(c + 0.05 * n));
  } else {
    d = min(max(sq - 3.1, h - 0.6), max(sq - 2.65, h - 1.2), max(sq - 2.2, h - 1.8), bell(hypot(u, v), h - 1.8, 1.95, 6.2)); d += w * 0.95; d = smax(d, h - 6.6 - 0.9 * v - 0.7 * n - (s.seed % 4), 0.1); if (s.seed % 3 === 2) d = smax(d, -(hypot(u - 2.2, v - 1.6, (h - 2.6) * 0.8) - 1.5 - 0.6 * n), 0.12);
  }
  return min(d * k, (y - s.y - 0.30 * max(0, 1 - (hypot(X, Z) - 2.6) / 2.2) * (0.6 + n)) * 0.6 + max(0, hypot(X, Z) - 4.6));
};
const smallClay = (s: Small, i: number): Clay => ({ key: 'shrine' + i, dark: [0.47, 0.34], lo: [s.x - 5 * s.size, s.y - 1.4, s.z - 5 * s.size], hi: [s.x + 5 * s.size, s.y + 9.6 * s.size, s.z + 5 * s.size], step: 0.2, tris: s.kind === 'cell' ? 5200 : 3400, f: small(s), paint: (x, y, z) => (noise(x / 2.1 + y / 3.3, z / 2.1 - y / 2.9, 987 + i) + 0.5 * noise(x / 0.9, z / 0.9 + y / 0.8, 988 + i) + 0.42) * 0.9, mat: (_x, y, _z, _nx, ny) => (ny > 0.66 ? (y < s.y + 0.75 ? 'templerubble' : 'templemoss') : 'templebrick') });
export const temples: readonly Clay[] = [greatTemple, ...SMALL.map(smallClay)];
void smin; void vault;
