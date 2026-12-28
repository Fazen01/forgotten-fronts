import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { floors, type Clay } from './clay';
import { Y, acrossGorge, alongGorge, at, bare, cliff, eHigh, eLow, swell, type P3 } from './provenceplan';
/** The red rock and what is cut out of it or built of stone against it: both walls of the gorge with their stairs, the cliffs in the north and the south, the needles of ochre, the dwellings in the rock, the aqueduct. tests/provencebake.test.ts turns it into triangles. */
const { min, max, abs, hypot } = Math, FAR = 2;
export interface Way { p: P3[]; half: number; /** Built up from the ground instead of cut in. */ heap?: true; /** Rough rock instead of worn steps. */ rough?: number; /** Height where a vault begins; none = open to the sky. */ spring?: number }
const g = (q: number, y: number, p: number): P3 => { const [x, z] = at(q, p); return [x, y, z]; }, turn = (l: P3[]): P3[] => l.map(([x, y, z]) => [-x, y, -z]);
/** Stairs along the walls of the gorge, from its floor to the middle road. */
const LOWER: Way[] = [{ p: [g(29.5, 0, -10.6), g(27, 0, -11), g(13, 7, -13.2), g(10, 7, -15.4), g(9, 7, -18)], half: 1.35, heap: true }, { p: [g(-28, 0, -13.6), g(-25.5, 0, -13.8), g(-12, 7, -14.4), g(-9.6, 7, -16), g(-9, 7, -18.5)], half: 1.35, heap: true }];
/** Notches in the rim, from the middle road up to the table land. */
const UPPER: Way[] = [{ p: [g(8.5, 7, -18.6), g(9.4, 7, -21), g(24, 15, -26.5), g(28, 15, -28.5)], half: 1.4, rough: 0.5 }, { p: [g(-8.5, 7, -18.6), g(-9, 7, -20.6), g(-12, 15, -36.6), g(-13, 15, -39)], half: 1.4, rough: 0.5 }];
/** On the cliffs: a cleft from the table land to the ledge half way up, and a goat path from the ledge to the ground. */
const NORTH: Way[] = [{ p: [[-24, 15, -78], [-20, 15, -77.6], [-5, 7.3, -71], [0, 7, -69]], half: 1.5, rough: 1 }, { p: [[7, 7, -61], [12, 7, -59.6], [12.4, 0, -45], [12.6, 0, -41]], half: 1.4, heap: true, rough: 0.6 }, { p: [[8, 7, -74], [13.2, 7, -76.6], [9.6, 0, -91], [10, 0, -95]], half: 1.4, heap: true, rough: 0.6 }];
const SOUTHERN: Way[] = [{ p: [[24, 15, 78], [20, 15, 77.6], [5, 7.3, 71], [0, 7, 69]], half: 1.5, rough: 1 }, { p: [[-7, 7, 61], [-12, 7, 59.6], [-12.4, 0, 45], [-12.6, 0, 41]], half: 1.4, heap: true, rough: 0.6 }, { p: [[-8, 7, 76], [-13.2, 7, 78.6], [-9.4, 0, 93], [-10, 0, 97]], half: 1.4, heap: true, rough: 0.6 }];
/** The dry channel goes on behind the aqueduct as a ditch in the rock, deep enough to walk in unseen: to the castle, and to the mills. */
export const TROUGH: Way[] = [{ p: [g(-1.7, 15, -22.4), g(-1.9, 14.6, -25), g(-2.5, 14, -29), [-26, 14, -28], [-33, 14, -36], [-39, 14, -43], [-41, 14, -45]], half: 1.15, rough: 0.5 }, { p: [g(1.7, 15, 22.4), g(1.9, 14.6, 25), g(2.5, 14, 29), [26, 14, 27], [34, 14.4, 32], [43, 17, 40], [45, 17.4, 42]], half: 1.15, rough: 0.5 }];
export const WAYS_CUT: Way[] = [...UPPER, ...UPPER.map((w) => ({ ...w, p: turn(w.p) })), NORTH[0], SOUTHERN[0], ...TROUGH], HEAPS: Way[] = [...LOWER, ...LOWER.map((w) => ({ ...w, p: turn(w.p) })), NORTH[1], SOUTHERN[1], NORTH[2], SOUTHERN[2]];
const boxes = new Map<Way, readonly [number, number, number, number]>(), out: [number, number] = [0, 0];
/** Distance to a way in the plan and the height of its floor there. */
export const along = (w: Way, x: number, z: number, reach = 2.2): boolean => {
  let b = boxes.get(w); if (!b) { b = [min(...w.p.map((q) => q[0])) - w.half, min(...w.p.map((q) => q[2])) - w.half, max(...w.p.map((q) => q[0])) + w.half, max(...w.p.map((q) => q[2])) + w.half]; boxes.set(w, b); } if (x < b[0] - reach || z < b[1] - reach || x > b[2] + reach || z > b[3] + reach) return false;
  let best = 1e9, y = 0; for (let i = 0; i + 1 < w.p.length; i++) { const [ax, ay, az] = w.p[i], [bx, by, bz] = w.p[i + 1], dx = bx - ax, dz = bz - az, t = clamp01(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)), d = hypot(x - ax - dx * t, z - az - dz * t); if (d < best) { best = d; y = ay + (by - ay) * t; } } out[0] = best; out[1] = y; return true;
}; export const found = out;
/** Steps instead of a smooth ramp, thirty centimetres high. */
const open = (w: Way, x: number, y: number, z: number, rag: number) => (along(w, x, z) ? max(out[0] - w.half - rag * (w.rough ?? 0) - 0.08 * max(0, y - out[1]), (out[1] - y) * 0.85) : FAR);
const heap = (w: Way, x: number, y: number, z: number, rag: number) => (along(w, x, z) ? max(out[0] - w.half - 0.10 * max(0, out[1] - y) - rag * (w.rough ?? 0.3) * 0.4, (y - out[1]) * 0.85) : FAR);
/** Where a notch runs along the very edge, a rib of rock carries it. */ const foothold = (w: Way, x: number, y: number, z: number, rag: number) => (along(w, x, z, 3.2) ? max(out[0] - w.half - 0.7 - 0.22 * max(0, out[1] - y) - 0.35 * rag, (y - out[1] - 0.55) * 0.85) : FAR);
const box = (x: number, y: number, z: number, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) => max(x0 - x, x - x1, y0 - y, y - y1, z0 - z, z - z1);

// ------------------------------------------------------------------ the natural rock
/** Top of the rock at the edge of the middle step and of the table land: a little higher than the ground at the rim, a little lower further in, so that grass and road lie on it. */
const lip = (e: number, x: number, z: number) => -0.30 + 0.62 * smoothstep(3.4, 0.8, e) + 0.16 * noise(x / 2.1, z / 2.1, 821) * smoothstep(3.8, 1, e);
const rock = (x: number, y: number, z: number, rag: number) => {
  const c = cliff(x, z), back = (1 - c) * 16, eh = eHigh(x, z) - back, em = -eLow(x, z) - back, b = swell(x, z);
  /* red beds of rock: some stand out, some have crumbled */ const bed = (0.34 * noise(y / 1.35 + 0.06 * x, (x + z) / 26, 822) + 0.20 * noise(y / 0.55, (x - z) / 15, 823) + 0.55 * noise((x + z) / 3.4 + 0.1 * y, (x - z) / 3.4, 824)) * smoothstep(0, 1, min(abs(eh), abs(em)) < 4 ? 1 : 0) + 0.4 * rag;
  const middle = max(y - (Y.mid + b + lip(em, x, z)), -(em + 0.9 - 0.10 * y) - bed * 0.62), table = max(y - (Y.top + b + lip(eh, x, z)), -(eh + 0.5 - 0.12 * (y - Y.mid)) - bed * 0.62); return eh > -4 ? min(middle, table) : middle;
};
// ------------------------------------------------------------------ the needles: towers of ochre in front of the northern cliff
export const NEEDLES: readonly [number, number, number, number][] = [[19.4, -61, 2.7, 12], [24.5, -70.5, 2.2, 8.5], [18.6, -78, 3.0, 13.5], [28, -57, 1.9, 6], [25.6, -84, 2.4, 9], [32, -76, 1.8, 5]];
const needles = (x: number, y: number, z: number, rag: number) => { let d = FAR; if (x < 11 || x > 35 || z > -54 || z < -88) return d; for (const [a, b, r, h] of NEEDLES) { const s = hypot(x - a, z - b); if (s > r + 4) continue; const k = clamp01(y / h), w = r * (1.12 - 0.72 * k * k + 0.13 * Math.sin(y * 1.9 + a) * (1 - k)) + 0.5 * noise(x / 2.2, z / 2.2 + y / 5, 831) + 0.3 * rag; d = min(d, max((s - w) * 0.8, y - h)); } return d; };

// ------------------------------------------------------------------ boulders: in the bed of the gorge, at its two mouths, on the terraces half way up the cliffs. x, z, radius, height, ground
const B = (q: number, p: number, r: number, h: number): readonly [number, number, number, number, number] => { const [x, z] = at(q, p); return [x, z, r, h, -0.2]; };
export const BOULDERS: readonly (readonly [number, number, number, number, number])[] = [B(-22, -5, 1.9, 1.7), B(-25, 7.5, 1.6, 1.4), B(-13, 9, 1.8, 2.1), B(-31, 1.5, 2.2, 1.9), B(-39, 11, 1.8, 1.6), B(-42, -3, 2.0, 1.5), B(-50, 6, 1.7, 1.5), B(-34, -10, 1.5, 1.5), B(13, -8.6, 1.8, 2.1), B(23, 5, 1.9, 1.7), B(27, -6.5, 1.6, 1.4), B(32, 2, 2.2, 1.9), B(40, -11, 1.8, 1.6), B(43, 4, 2.0, 1.5), B(51, -6, 1.7, 1.5), B(35, 10, 1.5, 1.5),
  [7.4, -69.6, 1.7, 1.5, 7], [1.6, -61, 1.6, 1.3, 7], [9.2, -64.6, 1.2, 1.1, 7], [3.4, -78, 1.7, 1.6, 7], [4.4, -52, 1.4, 1.3, 7], [-7, 69.4, 1.7, 1.5, 7], [-8.6, 65, 1.2, 1.1, 7], [-1.6, 78.4, 1.7, 1.6, 7], [-4.4, 52, 1.4, 1.3, 7], [-2.4, 66.8, 1.3, 1.2, 7], [14, -100, 1.7, 1.5, 1], [18, -47, 1.8, 1.6, 0], [22, -39, 1.6, 1.4, 0], [-18, 47, 1.8, 1.6, 0], [-22, 39, 1.6, 1.4, 0], [-17, 66, 1.9, 1.7, 0], [-20, 80, 1.7, 1.5, 0]];
const boulders = (x: number, y: number, z: number, rag: number) => { let d = FAR; for (const [a, c, r, h, b] of BOULDERS) { const u = abs(x - a), v = abs(z - c); if (u > r + 2 || v > r + 2 || y > b + h + 2 || y < b - 3) continue; const s = 1 + 0.16 * noise(x / 1.1 + a, z / 1.1 + y, 832) + 0.12 * rag; d = min(d, (hypot(u / r, (y - b) / h, v / r) - s) * 0.75 * r, ); } return d; };
// ------------------------------------------------------------------ the dwellings in the southern cliff: three rooms on the ground, three on the ledge, stairs between them
/** x0, x1, z0, z1, floor, height. */
export const ROOMS: readonly [number, number, number, number, number, number][] = [[-5.6, 2.4, 50, 57, 0.1, 2.9], [-7.6, 1, 60, 68, 0.1, 2.9], [-7.6, 1, 71, 79, 0.1, 2.9], [4.4, 11.6, 50.5, 57, 7, 2.8], [6.4, 13, 60, 68, 7, 2.8]];
const rooms = (x: number, y: number, z: number, rag: number) => { let d = FAR; if (x < -14 || x > 20 || z < 44 || z > 92) return d; for (const [a, b, c, e, f, h] of ROOMS) d = min(d, box(x, y, z, a, b, f, f + h - 0.10 * abs(z - (c + e) / 2) ** 1.5 * 0.4, c, e));
  /* doors and windows to the west, doors from room to room */ d = min(d, box(x, y, z, -16, -5, 0.1, 2.3, 50.6, 52.2), box(x, y, z, -16, -7, 0.1, 2.3, 64, 65.8), box(x, y, z, -16, -7, 1.0, 2.1, 61.6, 62.7), box(x, y, z, -16, -7, 0.1, 2.3, 72.6, 74.4), box(x, y, z, -16, -7, 1.0, 2.1, 69.6, 70.4), box(x, y, z, -2, -0.3, 0.1, 2.3, 56, 61), box(x, y, z, -2, -0.3, 0.1, 2.3, 67, 72));
  d = min(d, box(x, y, z, -3, 5, 7, 9.2, 53, 54.8), box(x, y, z, -3, 5, 7.9, 9, 51, 52), box(x, y, z, 0, 7, 7, 9.2, 62.2, 64), box(x, y, z, 0, 7, 7.9, 9, 65.6, 66.8), box(x, y, z, 8.5, 10.3, 7, 9.2, 56, 61)); return d - 0.12 * rag; };
/** Stairs inside the rock: from the lower rooms to the upper ones, and out on the table land. */
export const INNER: Way[] = [{ p: [[-1, 0.1, 76.4], [15.4, 0.1, 76.4], [15.6, 0.1, 75.4], [15.6, 7, 60.6], [15.2, 7, 58.4], [10.4, 7, 55.4]], half: 1.0, spring: 1.6 }, { p: [[10, 7, 52], [12.8, 7, 52], [28.4, 14.3, 52], [32, 15, 52]], half: 1.05, spring: 1.6 }];
const bore = (w: Way, x: number, y: number, z: number, rag: number) => { if (!along(w, x, z)) return FAR; const s = out[0], v = y - out[1]; return max((v < w.spring! ? s : hypot(s, v - w.spring!)) - w.half - 0.12 * rag, -v * 0.88); };

// ------------------------------------------------------------------ the castle on the northern table land: broken walls round a yard, a keep with one floor left, a cistern under the yard
export const CASTLE = { x: -54, z: -60, yard: 19, cellar: 14 } as const, KEEP = { x: -63, z: -69.5, half: 4.9, wall: 1.25, floor: 23.6 } as const, TANK = [-61, -50, -61, -52.6] as const;
/** The way of the water: out of the channel, through the hill, into the cistern; and the stair up to the yard. */
export const DEEP: Way[] = [{ p: [[-36.5, 14, -40.5], [-42, 14, -46], [-47, 14, -52], [-49, 14, -55]], half: 1.05, spring: 1.5 }, { p: [[-59.6, 14, -54.4], [-64, 14, -54.4], [-64.8, 14, -55.4], [-64.8, 14, -61.6], [-63.4, 14, -62.8], [-52.4, 19, -62.8], [-50.6, 19, -62.8]], half: 1.0, spring: 1.6 }];
const RING: readonly (readonly [number, number, number, number, number])[] = [[-70, -60, -68.5, -51.5, 4.2], [-68.5, -51.5, -63, -46.6, 2.6], [-58.4, -45, -50.5, -44.6, 3.4], [-46.6, -46, -41.6, -51.4, 2.2], [-39.4, -55, -38.6, -61.5, 3.8], [-38.8, -66, -42.4, -72.4, 1.4], [-42.4, -72.4, -50, -75.4, 3.2], [-54, -76, -58, -75.6, 4.4], [-68.6, -73, -70.6, -66, 2.4]];
const masonry = (x: number, y: number, z: number) => {
  let d = FAR; const n = noise((x - z) / 1.7, (x + z) / 1.7, 851) * 0.8 + noise((x - z) / 0.6, (x + z) / 0.6, 852) * 0.25; for (const [ax, az, bx, bz, h] of RING) { const dx = bx - ax, dz = bz - az, t = clamp01(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)), s = hypot(x - ax - dx * t, z - az - dz * t); if (s < 3) d = min(d, max(s - 0.62 - 0.02 * max(0, CASTLE.yard + 2 - y), (y - CASTLE.yard - h - n * 0.9) * 0.7, 17 - y)); }
  const K = KEEP, u = x - K.x, v = z - K.z, m = max(abs(u), abs(v)), i = K.half - K.wall; if (m > K.half + 2) return d; const top = K.floor + 3.4 + 1.6 * noise((u - v) / 2.6, 0.5, 853) + 0.5 * n - (u > 0 && v > 0 ? 1.7 : 0);
  let k = max(m - K.half, y - top, 15 - y, -max(m - i, CASTLE.yard - y)); /* doors in the south and the east, windows upstairs on every side */ k = max(k, -box(u, y, v, -0.4, 1.4, CASTLE.yard, CASTLE.yard + 2.4, 0, 9), -box(u, y, v, 0, 9, CASTLE.yard, CASTLE.yard + 2.3, -2.9, -1.2)); for (const [a, b] of [[u, v], [v, u]]) k = max(k, -max(abs(a) - 0.62, abs(y - K.floor - 1.55) - 0.65, abs(b) - 9)); k = max(k, -max(abs(u + 1.6) - 0.2, abs(y - CASTLE.yard - 1.5) - 0.5, v - 0, -9 - v));
  /* floor upstairs, with a hole for the stair along the western and northern walls */ const hole = max(-(max(u - (-i + 1.45), v - 2.2, -(v + 9))), 0) ; const slab = max(m - i - 0.2, abs(y - K.floor + 0.18) - 0.18, -max(u - (-i + 1.5), -9 - u, v - 1.9, -9 - v)); void hole; k = min(k, slab);
  k = min(k, max(u - (-i + 1.4), -i - 0.1 - u, abs(v) - i - 0.1, CASTLE.yard - 1 - y, (y - lerp(CASTLE.yard, K.floor, clamp01((i - 0.9 - v) / 5.6 - 0) )) * 0.78, v - (i - 0.7))); return min(d, k);
};
const hill = (x: number, y: number, z: number, rag: number) => { const r = hypot(x - CASTLE.x, z - CASTLE.z); if (r > 30) return FAR; const b = bare(x, z), K = KEEP; let d = max((y - b + 0.32) * 0.9, r - 27); d = max(d, -box(x, y, z, TANK[0], TANK[1], CASTLE.cellar, CASTLE.cellar + 3.3, TANK[2], TANK[3])); for (const w of DEEP) d = max(d, -bore(w, x, y, z, 0.3 * rag)); d = max(d, -open(TROUGH[0], x, y, z, rag)); /* four pillars in the cistern */ if (y > CASTLE.cellar - 1 && y < CASTLE.cellar + 3.6) for (const [a, c] of [[-57.3, -58.2], [-53.7, -58.2]]) d = min(d, max(abs(x - a) - 0.4, abs(z - c) - 0.4, CASTLE.cellar - 1 - y, y - CASTLE.cellar - 3.5)); /* the ground inside the keep is paved */ d = min(d, max(abs(x - K.x) - K.half + 0.3, abs(z - K.z) - K.half + 0.3, y - CASTLE.yard - 0.02, 16 - y)); return min(d, masonry(x, y, z)); };
const castle = (x: number, y: number, z: number) => hill(x, y, z, noise(x / 1.6, z / 1.6 + y, 854));
// ------------------------------------------------------------------ the aqueduct
/** Half widths: the lower storey carries the middle road on both sides of the arcade; on top the covered channel runs beside an open walk. */
export const AQ = { low: 5.2, arcade: 2.4, top: 3.1, lowLen: 18.5, len: 27 } as const;
const arch = (u: number, v: number, half: number, spring: number) => (v < spring ? abs(u) - half : hypot(u, v - spring) - half);
/** The same number runs down on both ends: 0 is the middle arch. */ const PIERS = [-20.4, -15.3, -10.2, -5.1, 0, 5.1, 10.2, 15.3, 20.4] as const;
const roofed = (p: number) => (p > -21 && p < -12.6) || (p > -9.6 && p < -3.4) || (p > 3.2 && p < 9.8) || (p > 12.4 && p < 21);
export const aqueduct = (x: number, y: number, z: number) => {
  const q = alongGorge(x, z), p = acrossGorge(x, z), A = AQ; if (abs(p) > A.len + 2 || abs(q) > 8 || y > 20) return FAR; const a = abs(q); let d = FAR;
  /* lower storey: three arches over the floor of the gorge */ { let s = max(a - A.low, abs(p) - A.lowLen, y - Y.mid); s = max(s, -arch(p, y + 0.6, 4.2, 2.3), -arch(abs(p) - 9.7, y + 0.6, 3.3, 2.9)); /* cornice */ s = min(s, max(a - A.low - 0.22, abs(p) - A.lowLen, y - Y.mid + 0.02, Y.mid - 0.45 - y)); d = min(d, s);
    /* parapets of the middle road, broken in places */ const gap = min(abs(abs(p) - 6.4) - 1.5, abs(p * Math.sign(q) - 1.5) - 0.9); d = min(d, max(abs(a - A.low + 0.18) - 0.20, abs(p) - 14.4, y - Y.mid - 0.92 - 0.12 * noise(p / 0.9, q > 0 ? 3 : 7, 841), Y.mid - 0.3 - y, -gap)); }
  /* the arcade between the two halves of the middle road */ { let s = max(a - A.arcade, abs(p) - A.len, y - Y.top); let o = FAR; for (const c of PIERS) o = min(o, arch(p - c, y - Y.mid, 1.75, 3.7)); s = max(s, -o, Y.mid - 1 - y); d = min(d, s); /* imposts and cornice */ d = min(d, max(a - A.arcade - 0.18, abs(p) - A.len, abs(y - Y.mid - 3.7) - 0.16, -o - 0.18), max(a - lerp(A.arcade, A.top, clamp01((y - 13.9) / 0.6)), abs(p) - A.len, y - Y.top, 13.8 - y)); }
  /* the channel: two walls and flat stones over it; in the middle and at both ends the stones have fallen, and one can step out to the open walk */ { const inner = -0.55, outer = -A.top + 0.22, n = noise(p / 1.1, 0.5, 842), rf = roofed(p), high = rf ? 1.95 : 0.75 + 0.35 * n; d = min(d, max(abs(q - outer) - 0.22, abs(p) - 21.6, y - Y.top - (rf ? 1.95 : 1.15 + 0.3 * n), Y.top - 0.1 - y, /* look-outs */ rf ? -max(abs(abs(p) - 6.4) - 0.42, abs(y - Y.top - 1.35) - 0.36) : -FAR)); if (rf || abs(p) > 10) d = min(d, max(abs(q - inner) - 0.22, abs(p) - 21.6, y - Y.top - high, Y.top - 0.1 - y, rf ? -max(abs(abs(p) - 6.4) - 0.7, y - Y.top - 1.75) : -FAR)); if (rf) d = min(d, max(q - inner - 0.36, outer - 0.32 - q, abs(y - Y.top - 2.08) - 0.14));
    /* low broken wall along the open walk */ d = min(d, max(abs(q - A.top + 0.2) - 0.2, abs(p) - 21.6, y - Y.top - 0.62 - 0.42 * n, Y.top - 0.1 - y, -(abs(abs(p - 1) - 7) - 1.1))); }
  return d;
};
/** Everything of rock. */
const stone = (x: number, y: number, z: number) => {
  const rag = noise(x / 1.6 + y * 0.35, z / 1.6 - y * 0.3, 825) * 0.5 + noise(x / 0.7, z / 0.7 + y / 0.9, 826) * 0.2; let d = min(rock(x, y, z, rag), needles(x, y, z, rag), boulders(x, y, z, rag)); for (const w of WAYS_CUT) d = min(d, foothold(w, x, y, z, rag)); for (const w of WAYS_CUT) d = max(d, -open(w, x, y, z, rag)); if (z > 44) { d = max(d, -rooms(x, y, z, rag)); for (const w of INNER) d = max(d, -bore(w, x, y, z, rag)); }
  for (const w of HEAPS) d = min(d, heap(w, x, y, z, rag)); return d;
};
const red = (x: number, y: number, z: number, _a: number, ny: number, _c: number) => { if (z > 48 && z < 90) { let r = abs(rooms(x, y, z, 0)); for (const w of INNER) r = min(r, abs(bore(w, x, y, z, 0))); if (r < 0.35) return ny > 0.6 ? 'ochrefloor' : 'ochreroom'; } for (const w of [...HEAPS, ...WAYS_CUT]) if (along(w, x, z, 0.1) && out[0] < w.half + 0.1 && abs(y - out[1]) < 0.5 && ny > 0.6) return 'ochrefloor'; return ny > 0.72 ? 'ochretop' : 'ochrerock'; };
const roman = (_x: number, y: number, _z: number, _a: number, ny: number, _c: number) => (ny > 0.7 ? 'romantop' : y > 13.7 || (y > 6.5 && y < 7.1) ? 'romancut' : 'romanwall');
export const CLAYS: Clay[] = [
  { key: 'pr_gorge', lo: [-54, -2.2, -48], hi: [54, 21, 48], step: 0.25, tris: 52000, lazy: true, f: stone, mat: red }, { key: 'pr_north', lo: [-30, -2.2, -106], hi: [37, 21, -44], step: 0.25, tris: 26000, lazy: true, f: stone, mat: red },
  { key: 'pr_south', lo: [-30, -2.2, 44], hi: [38, 21, 106], step: 0.25, tris: 30000, dark: [0.55, 0.4], lazy: true, f: stone, mat: red }, { key: 'pr_aquaduct', lo: [-23, -2.2, -23], hi: [23, 18, 23], step: 0.2, tris: 26000, f: aqueduct, mat: roman },
  { key: 'pr_castle', lo: [-82, 12, -88], hi: [-27, 30, -32], step: 0.25, tris: 26000, dark: [0.5, 0.4], lazy: true, f: castle, mat: (x, y, z, _a, ny) => (y < 17.6 && min(abs(box(x, y, z, TANK[0], TANK[1], 14, 17.3, TANK[2], TANK[3])), ...DEEP.map((w) => abs(bore(w, x, y, z, 0)))) < 0.4 ? (ny > 0.6 ? 'castlefloor' : 'castlewall') : masonry(x, y, z) < 0.15 ? (ny > 0.7 ? 'castlefloor' : 'castlewall') : 'ochretop') },
];
const kept = new Map<string, number[]>();
export const provenceFloors = (x: number, z: number): readonly number[] => { const k = `${x},${z}`; let l = kept.get(k); if (!l) kept.set(k, (l = CLAYS.flatMap((c) => floors(c, x, z)).sort((a, b) => b - a))); return l; };
/** The ground gives way under everything that is cut into the rock. */
export const under = (x: number, z: number, h: number) => { let y = h; for (const w of [...WAYS_CUT, ...INNER, ...DEEP]) if (along(w, x, z, 3) && out[0] < w.half + 2.6) y = min(y, lerp(out[1] - 1, h, smoothstep(w.half + 1.2, w.half + 2.6, out[0]))); for (const [a, b, c, e, f] of ROOMS) { const d = hypot(max(a - x, 0, x - b), max(c - z, 0, z - e)); if (d < 2.6) y = min(y, lerp(f - 1, h, smoothstep(1.2, 2.6, d))); } { const T = TANK, d = hypot(max(T[0] - x, 0, x - T[1]), max(T[2] - z, 0, z - T[3])); if (d < 2.6) y = min(y, lerp(13, h, smoothstep(1.2, 2.6, d))); const k = max(abs(x - KEEP.x), abs(z - KEEP.z)); if (k < KEEP.half) y = min(y, lerp(h - 0.6, h, smoothstep(KEEP.half - 1.2, KEEP.half - 0.1, k))); } return y; };
void smoothstep;
