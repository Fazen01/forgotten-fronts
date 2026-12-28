import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type Heightfield, type SurfaceId } from '../physics/Heightfield';
import type { Plant } from '../render/Jungle';
import type { Post } from './honkajarvi';
import { Land, Things, noise } from './Land';
import { grow } from './Thicket';
import { deep, openEnds, snowBanks, trenchParts, type Bank } from './Trench';
import { wreck } from './Wreck';
/** Guadalcanal, August 1942, early morning. A river mouth on the north coast: a broken ship on the sandbar, a village on an island in the river, a hill of golden grass above it all, Japan's camp in the jungle in the west and the airfield in the east. x = east, z = south, the sea lies to the north. The plan behind it, with what was tried and why, is in plans/guadalcanal. */
export const SIZE = 512, EDGE = [-190, -124, 190, 124] as const;
export type P2 = [number, number];
export const FLAGS: Post[] = [{ id: 'camp', name: 'The Jungle Camp', x: -112, z: -20, side: 'jp' }, { id: 'ship', name: 'The Broken Ship', x: 5, z: -76, side: 'none' }, { id: 'village', name: 'The River Village', x: 1, z: 8, side: 'none' }, { id: 'ridge', name: 'The Grass Ridge', x: 0, z: 92, side: 'none' }, { id: 'field', name: 'The Airfield', x: 112, z: -14, side: 'us' }];
export const BASES = { jp: { x: -172, z: 26, yaw: -Math.PI / 2 }, us: { x: 172, z: 26, yaw: Math.PI / 2 } } as const;
/** She lies across the sandbar, broken in two: one runs through the gap between the halves, or through the hold. */
export const SHIP = wreck(6, -78, 0.16);
/** Distance to a line, and how far along it. */
export const seg = (x: number, z: number, l: readonly P2[]) => { let b = 1e9, at = 0, s = 0; for (let i = 0; i + 1 < l.length; i++) { const [ax, az] = l[i], [bx, bz] = l[i + 1], dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz), t = clamp01(((x - ax) * dx + (z - az) * dz) / (L * L)), d = Math.hypot(x - ax - dx * t, z - az - dz * t); if (d < b) { b = d; at = s + t * L; } s += L; } return [b, at] as const; };
/** Works a shape out once per metre and then only looks it up. */
const grid = (f: (x: number, z: number) => number) => { const R = 262, n = 2 * R + 1; let g: Float32Array | null = null; return (x: number, z: number) => { if (!g) { g = new Float32Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) g[j * n + i] = f(i - R, j - R); } const a = Math.min(n - 1.001, Math.max(0, x + R)), b = Math.min(n - 1.001, Math.max(0, z + R)), i = a | 0, j = b | 0, u = a - i, v = b - j, k = j * n + i; return (g[k] * (1 - u) + g[k + 1] * u) * (1 - v) + (g[k + n] * (1 - u) + g[k + n + 1] * u) * v; }; };
/** Distance to a line once per metre, up to reach metres: only the ground beside the line is looked at. */
const beside = (lines: readonly P2[][], reach: number) => { const R = 262, n = 2 * R + 1; let q: ((x: number, z: number) => number) | null = null; return (x: number, z: number) => { if (!q) { const g = new Float32Array(n * n).fill(reach * reach); for (const l of lines) for (let k = 0; k + 1 < l.length; k++) { const [ax, az] = l[k], [bx, bz] = l[k + 1], dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz || 1e-9, x0 = Math.max(-R, Math.floor(Math.min(ax, bx) - reach)), x1 = Math.min(R, Math.ceil(Math.max(ax, bx) + reach)), z0 = Math.max(-R, Math.floor(Math.min(az, bz) - reach)), z1 = Math.min(R, Math.ceil(Math.max(az, bz) + reach)); for (let j = z0; j <= z1; j++) for (let i = x0, o = (j + R) * n + x0 + R; i <= x1; i++, o++) { let t = ((i - ax) * dx + (j - az) * dz) / L; t = t < 0 ? 0 : t > 1 ? 1 : t; const u = i - ax - dx * t, v = j - az - dz * t, d = u * u + v * v; if (d < g[o]) g[o] = d; } } q = grid((a, b) => Math.sqrt(g[(b + R) * n + a + R])); } return q(x, z); }; };
const curve = (p: P2[], k = 6): P2[] => { const o: P2[] = []; for (let i = 0; i + 1 < p.length; i++) { const a = p[Math.max(0, i - 1)], b = p[i], c = p[i + 1], d = p[Math.min(p.length - 1, i + 2)]; for (let j = 0; j < k; j++) { const t = j / k, f = (q: 0 | 1) => 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t * t * t); o.push([f(0), f(1)]); } } o.push(p[p.length - 1]); return o; };
const bell = (x: number, z: number, cx: number, cz: number, rx: number, rz: number) => Math.exp(-(((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2));

// ------------------------------------------------------------------ coast, river, island, ridge
const COAST: P2[] = [[-260, 6], [-200, -20], [-160, -46], [-118, -58], [-84, -60], [-48, -72], [-10, -86], [26, -84], [58, -72], [96, -66], [124, -72], [150, -83], [200, -92], [260, -102]];
export const shore = (x: number) => { for (let i = 0; i + 1 < COAST.length; i++) if (x <= COAST[i + 1][0]) { const [a, y] = COAST[i], [b, w] = COAST[i + 1], t = smoothstep(0, 1, (x - a) / (b - a)); return y + (w - y) * t + 1.6 * Math.sin(x * 0.11); } return -90; };
/** Metres inland from the waterline. */ export const inland = (x: number, z: number) => z - shore(x);
export const RIVER = curve([[-104, 156], [-88, 126], [-64, 108], [-48, 88], [-46, 68], [-34, 52], [-18, 42], [-10, 32]]), LOWER = curve([[17, -12], [27, -26], [26, -36], [14, -43.5], [-3, -46.5], [-19, -54], [-30, -67], [-36, -80], [-39, -94]]), GULLY = curve([[92, 156], [78, 126], [62, 106], [51, 88], [54, 68], [42, 50], [26, 38], [14, 30]]);
const dRiver = beside([RIVER], 60), dLower = beside([LOWER], 60), dGully = beside([GULLY], 60);
/** The grass ridge between the river and the gully: a bent back with two knolls and a saddle. */
const SPINE = curve([[-9, 64], [2, 82], [-1, 100], [10, 122], [14, 140]]), bare = beside([SPINE], 34), dSpine = grid((x, z) => { const d = bare(x, z); return d > 33 ? d : d + noise(x / 11, z / 11, 31) * 2.2; });
export const ridge = (x: number, z: number) => 12.5 * smoothstep(29, 5, dSpine(x, z)) * smoothstep(54, 74, z + noise(x / 9, z / 9, 32) * 3) + 3.4 * bell(x, z, 2, 80, 11, 10) + 4.6 * bell(x, z, 8, 118, 13, 13);
/** The village island: long and pointed at both ends, lying aslant in the river. 1 = its shore. */
const ISLAND = { x: 1, z: 9, rx: 31, rz: 16, a: 0.62 };
export const isle = (x: number, z: number) => { const c = Math.cos(ISLAND.a), s = Math.sin(ISLAND.a), u = (x - ISLAND.x) * c - (z - ISLAND.z) * s, v = (x - ISLAND.x) * s + (z - ISLAND.z) * c; return Math.hypot(u / ISLAND.rx, v / ISLAND.rz) + noise(x / 12, z / 12, 41) * 0.09; };
/** Ways over the water: model, middle, turn, half its length, height of what one walks on, and where the land comes out to meet it on the far side. */
export const BRIDGES = [{ n: 'silta_a', x: -26.4, z: 14.2, yaw: 0.5, half: 9.6, y: 1.42, bank: [-43, 23.4] as P2, side: -1 }, { n: 'silta_b', x: 28.6, z: 4.6, yaw: 0.35, half: 8.4, y: 1.42, bank: [47, -1.2] as P2, side: 1 }];
const headOf = (b: (typeof BRIDGES)[number], k: number): P2 => [b.x + Math.cos(b.yaw) * b.half * k, b.z - Math.sin(b.yaw) * b.half * k];
export const TRENCHES: P2[][] = [[[-13, 75], [-7, 69], [0, 67.4], [7, 69], [13, 75]], [[-15, 107], [-13, 97], [-14, 88]], [[17, 107], [14, 97], [14, 88]], [[-50, -42], [-47, -52], [-50, -61]], [[46, -41], [43, -51], [45, -60]]];
/** Shell holes: x, z, radius, depth. */
export const HOLES: [number, number, number, number][] = [[-11.6, -68, 2.2, 0.8], [24, -67, 2.3, 0.9], [-32, -4, 2.2, 0.9], [51, -4, 2.4, 1], [35, 15, 2.2, 0.9], [-94, -36, 2.4, 1], [-80, -44, 2.6, 1], [92, -27, 2.6, 1], [88, 9, 2.4, 1], [66, 44, 2.6, 1], [73, 33, 2.2, 0.9], [-63, 60, 2.6, 1], [-57, 12, 2.4, 1], [61, 3, 2.4, 1], [-4, 59, 2.2, 0.9], [9, 59, 2.2, 0.9], [-23, 112, 2.2, 0.9], [29, 110, 2.2, 0.9], [71, 19, 2.4, 1], [-71.4, 15.6, 2.2, 0.9], [151, -36, 3.4, 1.3], [138, -31, 2.6, 1], [166, -44, 2.8, 1.1], [-98, 50, 2.4, 1], [104, 51, 2.6, 1], [-68, -52, 2.4, 0.9], [72, -58, 2.4, 0.9]];
/** The runway. */ const strip = (x: number, z: number) => Math.abs(z + 36 + (x - 128) * 0.14) - 12.5, onStrip = (x: number, z: number) => x > 126 && strip(x, z) < 0.6 * noise(x / 4, z / 4, 61);
const flatten = (x: number, z: number, y: number, cx: number, cz: number, r: number, to: number) => y + (to - y) * smoothstep(r, r * 0.55, Math.hypot(x - cx, z - cz));
/** The land before anything is dug or built. */
export const height = (x: number, z: number) => {
  const d = inland(x, z), n = noise(x / 17, z / 17, 1) * 0.6 + noise(x / 5.5, z / 5.5, 2) * 0.1; let y = d < 0 ? Math.max(-6, d * 0.085) : d * 0.1 * smoothstep(24, 4, d) + 1.9 * smoothstep(6, 26, d) + n * smoothstep(8, 30, d);
  y += smoothstep(40, 150, d) * 2.4 + smoothstep(108, 172, z) * 15 * (0.7 + 0.5 * noise(x / 40, z / 40, 7)) * smoothstep(24, 70, Math.abs(x - 10)) + smoothstep(196, 246, Math.abs(x)) * 7 * smoothstep(10, 40, d) * (0.8 + 0.4 * noise(x / 26, z / 26, 6));
  y += 3.4 * bell(x, z, -76, 12, 24, 17) + 2.8 * bell(x, z, 66, 8, 20, 19) + 2.6 * bell(x, z, -100, 62, 28, 20) + 2.8 * bell(x, z, 96, 58, 26, 18) + 2.5 * bell(x, z, 108, -15, 17, 13) + 1.6 * bell(x, z, -114, -16, 18, 14) + 2.2 * bell(x, z, -44, -34, 14, 13) + 2 * bell(x, z, 46, -20, 12, 14); // low rises that break long views
  y += 6 * bell(x, z, -142, 41, 15, 10) + 6 * bell(x, z, 142, 41, 15, 10) + ridge(x, z); // a small hill hides each start from the ridge
  if (x > 118) y += (lerp(3.1, 2.3, smoothstep(128, 190, x)) - y) * smoothstep(9, 0, Math.max(strip(x, z), 126 - x)); // the runway is level
  { const k = smoothstep(1.12, 0.72, Math.hypot((x - 5) / 36, (z + 74) / 13)); y += (Math.max(y, 0.55 + 0.8 * bell(x, z, 5, -75, 20, 5) + n * 0.15) - y) * k; y = SHIP.ground(x, z, y); } // the sandbar between the sea and the river, and the sand in the hull
  const cut = (q: number, wide: number, bank: number, bed: number) => { const k = smoothstep(wide + bank, wide * 0.7, q); y += (Math.min(y, bed) - y) * k; }, ripple = 0.10 * noise(x / 3.2, z / 3.2, 14), wander = 1.4 * noise(x / 8, z / 8, 15) + 0.5 * noise(x / 3.4, z / 3.4, 16), dr = dRiver(x, z) + wander, dl = dLower(x, z) + wander;
  cut(dr, 5.2, 7.5, Math.max(-0.72, -0.72 + Math.max(0, z - 44) * 0.02) + ripple);  cut(dGully(x, z), 2.3, 6.2, Math.max(-0.35, -0.35 + Math.max(0, z - 36) * 0.02) + ripple * 0.6); if (d > -14) cut(dl, 6.2, 6, lerp(-0.8, -0.42, smoothstep(-56, -70, z)) + ripple);
  const i = isle(x, z); { const ring = smoothstep(1.78, 1.32, i) * smoothstep(0.88, 1.04, i); if (ring > 0) y += (Math.min(y, (x < z * 0.4 ? -0.85 : -0.55) + ripple) - y) * ring; if (i < 1.06) y += (1.3 + n * 0.25 - y) * smoothstep(1.06, 0.78, i); }
  for (const b of BRIDGES) { const h = headOf(b, b.side), o = headOf(b, -b.side), q = seg(x, z, [h, b.bank])[0], land = Math.max(b.y - 0.02, y); if (q < 7.5) y += (lerp(b.y - 0.02, land, clamp01(Math.hypot(x - h[0], z - h[1]) / 14)) - y) * smoothstep(6.2, 2.2, q); const e = Math.hypot(x - o[0], z - o[1]); if (e < 6) y += (b.y - 0.02 - y) * smoothstep(5.4, 1.6, e); const c = Math.cos(b.yaw), w = Math.sin(b.yaw), u = (x - b.x) * c - (z - b.z) * w, v = (x - b.x) * w + (z - b.z) * c; if (Math.abs(u) < b.half - 0.4 && Math.abs(v) < 4) y = Math.min(y, b.y - 0.12 + smoothstep(1.7, 4, Math.abs(v)) * 3); } // both banks come out to the ends of the bridges
  if (x > 100) y = flatten(x, z, y, 172, 26, 23, 3.2); if (x < -140) y = flatten(x, z, y, -172, 26, 23, 3.4); return y;
};
/** Height of the water surface, or DRY. */
export const level = (x: number, z: number) => { if (inland(x, z) < 6 || dLower(x, z) < 12 || isle(x, z) < 1.85) return 0; if (dRiver(x, z) < 11) return Math.max(0, z - 44) * 0.02; if (dGully(x, z) < 6) return Math.max(0, z - 36) * 0.02; return DRY; };
const along = (l: readonly P2[], x: number, z: number): P2 => { let b = 1e9, o: P2 = [0, 0]; for (let i = 0; i + 1 < l.length; i++) { const dx = l[i + 1][0] - l[i][0], dz = l[i + 1][1] - l[i][1], L = Math.hypot(dx, dz), t = clamp01(((x - l[i][0]) * dx + (z - l[i][1]) * dz) / (L * L)), d = Math.hypot(x - l[i][0] - dx * t, z - l[i][1] - dz * t); if (d < b) { b = d; o = [dx / L, dz / L]; } } return o; };
/** Where the water drifts, metres a second. In the open sea hardly at all: there the waves do the moving. */
export const flow = (x: number, z: number): P2 => { if (inland(x, z) < -4) return [0.04, 0.08]; const a = dRiver(x, z), b = dLower(x, z), c = dGully(x, z), i = isle(x, z); if (i < 1.85 && a > 6 && b > 6 && c > 4) { const dx = x - ISLAND.x, dz = z - ISLAND.z, l = Math.hypot(dx, dz) || 1, s = (-dz / l) * 0.53 - (dx / l) * 0.85 > 0 ? 1 : -1; return [(-dz / l) * s * 0.42, (dx / l) * s * 0.42]; } const [l, v] = a < b && a < c ? [RIVER, 0.5] : c < b ? [GULLY, 0.42] : [LOWER, z < -60 ? 0.3 : 0.45], q = along(l, x, z); return [q[0] * v, q[1] * v]; };

// ------------------------------------------------------------------ jungle, grass, paths
const ragged = grid((x, z) => noise(x / 15, z / 15, 77) * 0.42 + noise(x / 6.5, z / 6.5, 78) * 0.2), blob = (x: number, z: number, cx: number, cz: number, rx: number, rz: number, s: number) => 1 - Math.hypot((x - cx) / rx, (z - cz) / rz) + ragged(x, z) + noise(x / 12, z / 12, s) * 0.1;
/** Where the jungle stands: patches 20 to 40 m wide with open ground between them: middle and half sizes. */
const PATCHES: [number, number, number, number][] = [[-142, 4, 12, 11], [-141, 41, 14, 10], [141, 41, 14, 10], [-116, -46, 15, 7], [-84, -20, 15, 11], [-50, -38, 17, 14], [-36, -24, 10, 9], [-122, 18, 17, 10], [-104, 26, 12, 8], [-74, 36, 18, 11], [-58, 44, 10, 10], [-45, 9, 6, 9], [-124, 78, 24, 13], [-84, 82, 16, 13], [-64, 84, 7, 16], [-74, 62, 8, 6], [46, -20, 11, 15], [40, -40, 6, 10], [39, 26, 8, 11], [86, 26, 16, 10], [100, 22, 9, 7], [78, 84, 15, 13], [64, 76, 6, 16], [120, 76, 24, 13], [143, 6, 12, 7], [-26, 60, 9, 8], [36, 72, 8, 13], [58, 52, 7, 7], [-24, 92, 6, 14], [-94, -2, 9, 5], [72, -8, 7, 5], [153, 18, 7, 8], [-153, 20, 6, 8]];
export const PATHS: P2[][] = [curve([[-172, 26], [-162, 4], [-148, -14], [-128, -18.4], [-112, -20], [-92, -34], [-66, -50], [-44, -60], [-22, -72], [2, -74]]), curve([[-112, -20], [-98, -4], [-78, 6], [-56, 6], [-46, 21], [-35, 18.8]]), curve([[-172, 26], [-150, 32], [-128, 36], [-112, 46], [-92, 58], [-64, 62], [-44, 74], [-26, 84], [-8, 90]]), curve([[172, 26], [161, 6], [154, -12], [138, -17.4], [122, -15.6], [114, -12], [94, -30], [70, -44], [46, -56], [26, -68], [6, -74]]), curve([[114, -12], [94, 0], [66, 4], [48, 2], [37, 1.6]]), curve([[172, 26], [150, 30], [128, 36], [112, 48], [88, 52], [64, 58], [46, 72], [28, 84], [10, 92]]), curve([[-44, -60], [-32, -40], [-28, -20], [-31, 0], [-36, 20], [-26, 44], [-12, 58], [-4, 65]]), curve([[34, -62], [38, -40], [34, -16], [37, 6], [30, 34], [18, 48], [8, 60], [4, 65]])];
export const dPath = beside(PATHS, 9);
export const onPath = (x: number, z: number, wide = 1.25) => dPath(x, z) < wide + 0.35 * noise(x / 3, z / 3, 71);
const wood_ = (x: number, z: number) => {
  const d = inland(x, z); if (d < 14) return 0; let a = -1; PATCHES.forEach(([cx, cz, rx, rz], i) => { if (Math.abs(x - cx) < rx * 2 && Math.abs(z - cz) < rz * 2) a = Math.max(a, blob(x, z, cx, cz, rx * 1.2, rz * 1.2, i + 3)); });
  const back = Math.max(smoothstep(98, 114, z + noise(x / 20, 3, 8) * 12) * smoothstep(25, 43, Math.abs(x - 8) + noise(x / 9, z / 9, 91) * 9), smoothstep(136, 148, z), smoothstep(184, 198, Math.abs(x) + noise(2, z / 20, 9) * 10) * (x > 0 && z < 0 ? smoothstep(208, 222, x) : 1)); return Math.min(1, Math.max(smoothstep(0, 0.42, a), back) * smoothstep(14, 24, d) * smoothstep(0.35, 0.16, ridge(x, z) / 13));
};
export const wood = grid(wood_);
/** Rows of coconut palms. */ const palms = (x: number, z: number) => x > 52 && x < 106 && z > shore(x) + 22 && z < -12 && wood(x, z) < 0.05;
const MEADOW: [number, number, number, number, number][] = [[66, 10, 20, 15, 1], [100, 50, 22, 10, 0.9], [-58, 14, 11, 14, 0.7], [-104, 48, 24, 10, 0.9], [-28, 84, 10, 12, 0.9], [-150, 44, 18, 12, 0.7], [62, 46, 12, 10, 0.9], [30, 92, 8, 16, 0.9], [-14, 54, 9, 5, 0.6], [16, 54, 8, 5, 0.6], [-14, -33, 9, 6, 0.6], [12, -30, 7, 5, 0.5], [-96, 74, 9, 7, 0.7], [104, 72, 8, 6, 0.6], [-60, -10, 7, 6, 0.6], [22, -52, 6, 4, 0.5]];
/** Tall yellow grass: how thick it stands. */
export const kunai = (x: number, z: number) => { if (wood(x, z) > 0.1 || level(x, z) > height0(x, z) || inland(x, z) < 18) return 0; let a = smoothstep(0.1, 0.34, ridge(x, z) / 13); for (const [cx, cz, rx, rz, w] of MEADOW) a = Math.max(a, w * smoothstep(-0.05, 0.25, blob(x, z, cx, cz, rx, rz, 55))); return a * (noise(x / 8, z / 8, 21) > -0.3 ? 1 : 0.12); };
const height0 = grid(height);

// ------------------------------------------------------------------ what stands on it
/** Huts and big things: name, x, z, where the front looks (x, z), radius of the level ground, room kept free of plants. */
export const HOUSES: [string, number, number, number, number, number, number][] = [
  // the village on the island, round a square, and on both banks
  ['maja_b', -7.6, 3.4, 0.85, 0.55, 5.4, 5], ['maja_c', -10.6, 20.8, 0.75, -0.65, 7, 7], ['maja_a', 4.6, -2.4, -0.35, 0.93, 5.6, 5.4], ['maja_b', 17.6, -1.6, -0.75, 0.65, 5.4, 5], ['maja_a', 8.2, 17.8, -0.5, -0.86, 5.6, 5.4],
  ['maja_a', -40.6, -11, 0.98, 0.2, 6, 6], ['maja_a', -52, 26.6, 0.6, -0.8, 6, 6], ['maja_b', 52.4, 9.6, -0.95, -0.3, 6, 5.6], ['maja_b', -72, 0.4, 0.3, 0.95, 6, 5.6], ['maja_c', -84, 16.4, 0.95, -0.3, 7.6, 7.4], ['maja_a', -66, 21.6, -0.6, -0.8, 6, 6],
  // Japan's camp under the trees
  ['maja_c', -121.7, -27.6, 0.72, 0.69, 7.6, 7.4], ['maja_b', -109.9, -5.4, -0.35, -0.93, 6, 5.6], ['teltta_jp', -97.2, -13.6, -0.95, 0.3, 4.2, 4], ['teltta_jp', -123.6, -12.6, 0.9, -0.42, 4.2, 4],
  // the airfield
  ['pagoda', 97.6, -13, 0.97, 0.24, 7.6, 7.4], ['hangaari', 142, -3.6, 0, -1, 10.5, 12.4], ['teltta_us', 119.4, 4.6, -0.5, -0.86, 5, 5], ['teltta_us', 107.4, 3.8, 0.2, -0.98, 5, 5.6],
  // log bunker on the ridge
  ['bunkkeri', 0.6, 79.8, 0, -1, 6.6, 7],
  // the starts
  ['teltta_jp', -180, 15, 0.5, 0.86, 4.2, 4], ['teltta_jp', -183, 24, 1, 0, 4.2, 4], ['teltta_jp', -181, 35, 0.6, -0.8, 4.2, 4], ['teltta_us', 180.6, 14.6, -0.6, 0.8, 5, 5], ['teltta_us', 184.4, 25.6, -1, 0, 5, 5], ['teltta_us', 180.6, 37, -0.6, -0.8, 5, 6],
];
/** Pens of earth for the aeroplanes: middle, open toward (x, z). */ const PENS: [number, number, number][] = [[147, -58, 1], [170, -10, -1]];
/** The tower to look out from, at the foot of a giant tree. */ export const LOOKOUT = { x: -47.4, z: -34.6, yaw: 0.6 };
export interface Island { land: Land; things: Things; banks: Bank[] }
let made: Island | null = null;
export function guadalcanal(): Island {
  if (made) return made; const land = new Land(SIZE, true), r = new Rng(1942), things = new Things(land, r), F = Things.face, T = things.add.bind(things), put = things.put.bind(things);
  land.each((x, z, i) => { land.h[i] = height0(x, z); });
  for (const [, x, z, , , rad] of HOUSES) land.pad(x, z, rad, 0, 0.55); land.pad(LOOKOUT.x, LOOKOUT.z, 3); for (const [x, z] of PENS) land.pad(x, z, 11, 0, 0.4); land.pad(100, -40, 6);
  for (const h of HOLES) land.crater(...h);
  const ends = openEnds(TRENCHES), top = land.trenches(TRENCHES, 1.5, (x, z) => deep(ends, x, z)), over = (x: number, z: number) => land.height(x, z, top);
  // what the ground is made of
  land.each((x, z, i) => {
    if (land.surf[i] === 3) return; const d = inland(x, z), l = level(x, z), y = land.h[i], k = isle(x, z), n = noise(x / 6, z / 6, 11), m = noise(x / 3.1, z / 3.1, 12); let s: SurfaceId = 5; const w = wood(x, z);
    if (d < 15 + 3 * n || Math.hypot((x - 5) / 1.5, z + 72) < 22 || (l > DRY && y < l + (z < -42 + 5 * n ? 0.5 + 0.22 * n + 0.1 * m : -0.05 + 0.12 * n + 0.08 * m))) s = 9; else if (l > DRY && z > -46 && y < l + 0.26 + 0.2 * n + 0.1 * m) s = 3; else if (onPath(x, z) || onStrip(x, z)) s = 6;
    else if (k < 1) s = k < 0.80 + 0.07 * n && m > -0.55 ? 6 : 5; else if (Math.hypot(x + 112, (z + 19) * 1.1) < 15 + 3 * n || Math.hypot(x - 110, (z + 11) * 1.2) < 17 + 3 * n || Math.hypot(Math.abs(x) - 174, z - 26) < 15 + 3 * n || Math.hypot(x - 142, z + 4) < 11 + 2 * n || HOUSES.some((h) => Math.hypot(h[1] - x, h[2] - z) < h[5] * 0.86 + 0.9 * m)) s = 6; else if (w > 0.22) s = 7; land.surf[i] = s;
  });
  // ---------------------------------------------------------------- houses, ship, bridges
  for (const p of SHIP.parts) T(p.name, p.x, p.z, p.yaw, { y: 0 }); for (const [n, x, z, a, b] of HOUSES) T(n, x, z, F(a, b)); T('lava', LOOKOUT.x, LOOKOUT.z, LOOKOUT.yaw);
  T('silta_a', BRIDGES[0].x, BRIDGES[0].z, BRIDGES[0].yaw, { y: BRIDGES[0].y - 0.12 }); T('silta_b', BRIDGES[1].x, BRIDGES[1].z, BRIDGES[1].yaw, { y: BRIDGES[1].y - 0.12 });
  for (const [x, z, k] of PENS) { T('valli', x, z - 6.6 * k, k > 0 ? 0 : Math.PI); T('valli', x - 8.4, z + 1.4 * k, Math.PI / 2); T('valli', x + 8.4, z + 1.4 * k, -Math.PI / 2); }
  put('wildcat', [[147, -56.4, Math.PI + 0.06]]); put('wildcat_b', [[170, -11.4, 0.1]]); put('zero_b', [[100, -40, 0.9]]); put('jyra', [[128.6, -28.4, 0.5]]); put('jeep', [[121.6, -9.4, 0.7]]); put('kuorma_us', [[94, 9.4, 1.1], [160.6, 17.4, -0.4]]); put('kuorma_jp', [[-129, -3.4, -0.7], [-161.6, 16.6, 0.5]]);
  T('lcvp', 42, -79.6, 0.25, { y: -0.42 }); T('lcvp', 80, -69.6, 0.1, { y: -0.40 }); T('daihatsu', -46.6, -76.6, -0.5, { y: -0.42 });
  // ---------------------------------------------------------------- trenches and firing positions
  for (const p of trenchParts(TRENCHES)) { T(p.n, p.x, p.z, p.yaw, p.n === 'duckboard' ? {} : { h: top }); if (p.n === 'duckboard') things.items[things.items.length - 1].y += 0.04; }
  const bags = (list: [number, number, number, number][]) => { for (const [x, z, a, b] of list) T('sandbags', x, z, F(a, b)); }, nest = (list: [number, number, number, number][]) => { for (const [x, z, a, b] of list) T('nest', x, z, F(a, b)); };
  nest([[-92.6, -17.4, 1, 0.1], [-103.4, -34.8, 0.6, -0.8], [-19.8, -75.6, -0.6, -0.8], [27.4, -70.6, 0.4, -1], [88.6, -17.4, -1, -0.15], [101, 10, -0.8, 0.6], [-5, 96.4, -1, 0.3], [8.4, 117.4, 1, -0.4], [-56, 16.6, 1, 0.2], [62.4, 14.4, -1, 0.1]]);
  bags([[-7.8, -78, -1, 0], [17.6, -80.4, 1, 0.1], [102.6, -26.4, -0.4, -1], [120, -20.6, 0.4, -1], [118.4, -1.4, 0, 1], [-104, -29.2, 1, 0], [-101.4, -11.4, 1, 0.3], [-121.6, -4.6, 0, 1], [90.4, 13.6, -1, 0.3], [76, -1.6, -1, 0], [-78, -5.4, 1, 0], [-88, -46.6, 0.8, -0.6], [-46.2, 11.6, 1, 0], [46.6, 21.6, -1, 0], [49, -36, -1, 0], [-57, -31.6, 1, 0], [-21.6, 26.4, -0.7, 0.7], [24.4, -10.2, 0.6, -0.8], [4.6, 109, 0.3, 1], [-9.4, 86.8, -1, -0.2], [10.8, 87.4, 1, -0.2], [-1.4, 25.4, 0.1, 1], [-18.8, -3.4, -0.6, -0.8], [130.6, -13.4, 0, -1], [134, 8.4, -0.2, 1]]);
  // ---------------------------------------------------------------- the small things that tell what happened here
  put('jp_laatikot', [[-108.4, -24.6, 0.3], [-116.4, -13.4, 1.2], [-76.6, 10.4, 0.4], [-12.6, -76.4, 0.5], [-176.4, 20.4, 0.2], [-6.6, 82.8, 1.4], [12.2, 4.2, 0.5]]); put('jp_laatikot_b', [[-116.8, -22.8, 0.8], [-87.6, 8.2, 0.2], [17.8, -75.6, 1.4], [-177.4, 31.4, 1.1], [-60, -40.6, 0.7], [3.2, 95.2, 0.6]]); put('us_laatikot', [[106.4, -9.4, 0.3], [116.4, -17.4, 1], [84.4, -30.4, 0.6], [176.4, 20.4, 0.5], [136.6, 4.6, 0.2], [60.4, 24.4, 0.9]]); put('us_laatikot_b', [[122.6, -4.6, 0.9], [72.4, -28.6, 0.2], [63, -39, 1.3], [177, 31, 0.8], [40, -66.4, 0.4], [151.6, 1.4, 0.1]]);
  put('polttoaine', [[133.4, -8.8, 1.2], [160.4, -20.6, 0.7], [-131.6, -9.8, 0.4], [-20.6, -80.6, 0.2]]); put('kenttakeittio', [[-117.6, -10, 0.3], [-184.6, 8.4, 0.5]]); put('pyykki', [[-132.6, -23.6, 1.8], [14.6, 8.8, 0.95], [-90.4, 24.6, 0.4], [187.6, 32, 1.5]]); put('vesisakki', [[112.4, 2.4, 0.4], [174.2, 40.4, 0.2]]); put('kopra', [[3.6, 23.6, 0.3], [59.4, -33.4, 0.1], [-61.6, 27.4, 0.9]]); put('kookokset', [[-3.6, 12.6, 0.4], [13.4, 13.4, 1], [64.6, -30.4, 0.2], [-68.4, 10, 0.5], [82.4, -52.4, 0.9]]);
  put('kanootti', [[21.6, 9.4, 1.2], [-19.6, 27.8, 0.4], [-43.4, -4.4, 1.9]]); put('ajopuu_a', [[-60.4, -56.4, 0.3], [30.4, -76.8, 0.6], [88.4, -55.4, 0.2], [-24.4, -73.6, 0.4], [118, -62.6, 0.1]]); put('ajopuu_b', [[-84.4, -51.4, -0.2], [52, -65, -0.3], [-41, -70.6, 1.9], [160, -72, 0.4], [45, -29.4, 1.3]]); put('ajopuu_c', [[70.4, -61.4, 0.1], [-104, -50.8, 0.5], [23.6, -77, 2.2], [-138, -47, 0.3]]);
  put('henderson', [[112.8, -23.4, F(0.2, 1)]]); put('tienviitta', [[126.4, -12.4, 0.6]]); put('kyltti_vesi', [[112.6, 6.4, F(-0.4, -1)]]); put('kyltti_ruoka', [[174.8, 12.2, F(-1, 0.4)]]); put('kyltti_cp', [[106.4, -21.6, F(1, 0.2)]]); put('kyltti_ranta', [[92.6, -33.4, F(0.7, 0.7)]]); put('kyltti_pois', [[158.4, -47, F(0, 1)]]); put('kyltti_tuli', [[156.6, -10.4, F(0, -1)]]); put('jkyltti0', [[-105.4, -17.4, F(1, 0.2)]]); put('jkyltti1', [[-118.4, -33.8, F(0.4, 1)]]); put('jkyltti2', [[-147.6, 30, F(-1, 0.2)]]); put('jkyltti3', [[-94.4, -27.4, F(-0.7, 0.7)]]); put('torii', [[-91.6, 1.4, F(-0.7, -0.7)]]);
  put('bambuaita', [[-111.4, -32.4, F(0.1, -1)], [-114.8, -32.2, F(-0.1, -1)], [-131, -28.4, F(-1, 0.1)], [-20.4, 15.2, F(-0.8, 0.5)], [-177.6, 42.4, F(0.2, 1)]]); put('haupitsi', [[88.4, -5.6, F(-1, 0.1)], [163.6, 34.4, F(-1, 0.2)]]); put('jtykki', [[-95.4, -39.6, F(0.75, -0.66)], [-163.4, 35.4, F(1, 0.1)]]); put('kyparat', [[-109.6, -14.2, 0.4], [2.6, 98.4, 1]]); put('hylsyja', [[-91.4, -17.6, 0.2], [90, -16, 0.5], [0.4, 82.4, 0.9], [90, -4.4, 0.4], [-94.2, -38.6, 0.1]]);
  const banks = snowBanks(TRENCHES, over, (x, z) => land.height(x, z), (x, z, s) => noise(x, z, s)); return (made = { land, things, banks });
}
// ------------------------------------------------------------------ plants
/** Nothing grows through these. */
const taken = () => { const l: [number, number, number][] = [...HOUSES.map((h): [number, number, number] => [h[1], h[2], h[6]]), [LOOKOUT.x, LOOKOUT.z, 3.4], ...PENS.map(([x, z]): [number, number, number] => [x, z, 12]), [100, -40, 8], ...BRIDGES.flatMap((b) => [-1, -0.5, 0, 0.5, 1].map((k): [number, number, number] => [...headOf(b, k * 1.15), 2.6]))]; for (const t of guadalcanal().things.items) if (!/^(trench|duckboard|laiva|silta|lava|valli)/.test(t.n) && !HOUSES.some((h) => h[0] === t.n)) l.push([t.x, t.z, /kuorma|jeep|jyra|lcvp|daihatsu|wildcat|zero/.test(t.n) ? 4 : /nest|haupitsi|jtykki|kopra|pyykki|ajopuu|kanootti|torii/.test(t.n) ? 3.4 : 1.7]); return l; };
export function plants(hf: Heightfield): Plant[] {
  const r = new Rng(12), out: Plant[] = [], shut = taken(), cell = new Map<number, [number, number, number][]>(), key = (x: number, z: number) => Math.floor(x / 12) * 1000 + Math.floor(z / 12); for (const t of shut) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const k = key(t[0] + a * 12, t[1] + b * 12), l = cell.get(k); if (l) l.push(t); else cell.set(k, [t]); }
  const open = (x: number, z: number, room = 0) => { for (const [a, b, q] of cell.get(key(x, z)) ?? []) if (Math.hypot(a - x, b - z) < q + room) return false; return true; }, dug = (x: number, z: number) => TRENCHES.some((t) => Math.abs(x - t[0][0]) < 34 && Math.abs(z - t[0][1]) < 28 && seg(x, z, t)[0] < 2.9);
  /* round a flag and at the starts people can stand */ const clear = (x: number, z: number) => FLAGS.every((f) => Math.hypot(f.x - x, f.z - z) > 7) && Object.values(BASES).every((f) => Math.hypot(f.x - x, f.z - z) > 15), hull = (x: number, z: number) => { const [u, v] = SHIP.local(x, z); return Math.abs(u) < 10.5 && v > -52 && v < 27; };
  const free = (x: number, z: number) => clear(x, z) && open(x, z) && !dug(x, z) && !hull(x, z), put = (kind: string, x: number, z: number, scale = 1, rot = r.range(0, 6.283), sink = 0.08) => { if (free(x, z) && !onPath(x, z, 1.35)) out.push({ kind, x, y: hf.height(x, z) - sink, z, scale, rot }); }, dry = (x: number, z: number) => hf.depth(x, z) <= 0;
  // the forest; far outside the battlefield only what one can see from inside
  out.push(...grow(hf, { seed: 5, box: [-236, -70, 236, 176], wood, free: (x, z) => (onPath(x, z, 1.5) || !free(x, z) || (Math.max(Math.abs(x) - 206, z - 142) > 0 && noise(x / 3, z / 3, 5) > 0.1) ? 0 : 1), fine: (x, z) => Math.abs(x) < 188 && z < 124 }));
  // palms leaning out over the beach
  for (let x = -214; x < 226; x += 5.6) for (const [a, b, p] of [[9, 14, 0.42], [15, 22, 0.5]]) { const q = x + r.range(-2.4, 2.4), z = shore(q) + r.range(a, b); if (Math.abs(q - 2) < 29 || !dry(q, z)) continue; if (r.next() < p && wood(q, z) < 0.3) put(r.pick(['cocoA', 'cocoD', 'cocoA', 'cocoB']), q, z, r.range(0.82, 1.12), Math.PI / 2 + r.gauss(0.55)); else if (r.chance(0.3)) put(r.pick(['cocoC', 'pandanus', 'bushC']), q, z, r.range(0.7, 1.1)); }
  // here and there on the open ground: a palm with a few plants round its foot, so that nobody has to cross without anything to run to
  for (let x = -186; x < 186; x += 11) for (let z = -40; z < 112; z += 11) { const a = x + r.range(0, 11), b = z + r.range(0, 11); if (r.next() > 0.36 || wood(a, b) > 0.05 || onPath(a, b, 1.6) || !free(a, b) || (a > 118 && strip(a, b) < 3) || !dry(a, b) || ridge(a, b) > 6 || isle(a, b) < 1.2) continue; put(r.pick(['cocoA', 'cocoC', 'cocoD', 'pandanus', 'cocoA', 'bushC', 'areca']), a, b, r.range(0.75, 1.1)); for (let k = 0; k < 3; k++) { const u = a + r.gauss(1.4), v = b + r.gauss(1.4); if (dry(u, v) && !onPath(u, v)) put(r.pick(['bushA', 'fernB', 'fern', 'ginger', 'taroS']), u, v, r.range(0.7, 1.1)); } }
  // the plantation: palms in straight rows, light and open
  for (let x = 48; x < 104; x += 8.2) for (let z = -66; z < -14; z += 8.2) if (palms(x, z) && !onPath(x, z, 1.8) && dry(x, z)) { put(r.chance(0.72) ? 'cocoB' : 'cocoA', x + r.gauss(0.35), z + r.gauss(0.35), r.range(0.86, 1.08)); if (r.chance(0.25)) put(r.pick(['bushA', 'bushC', 'fernB']), x + r.range(-3, 3), z + r.range(-3, 3), r.range(0.8, 1.1)); if (r.chance(0.12)) put('kunaiS', x + r.range(-3, 3), z + r.range(-3, 3), 1); }
  // tall grass on the ridge and in the meadows
  for (let x = -176; x < 130; x += 1.25) for (let z = -56; z < 136; z += 1.25) { const a = x + r.range(0, 1.25), b = z + r.range(0, 1.25), k = kunai(a, b); if (!k || r.next() > k * 0.62 || onPath(a, b, 1.4)) continue; put(r.chance(0.6) ? 'kunai' : 'kunaiS', a, b, r.range(0.75, 1.15)); }
  // a thicket in front of each start
  for (const k of [-1, 1]) for (let i = 0; i < 44; i++) { const x = k * (149 - 3 * smoothstep(14, 28, 8 + i) + r.range(-3, 3)), z = 8 + i; if (!onPath(x, z, 1.6)) put(r.pick(['bushC', 'areca', 'ginger', 'banana', 'bushA', 'bamboo']), x, z, r.range(0.95, 1.25)); }
  // and a second row behind it, in its gaps; with its own dice, so that everything else stays where it is
  { const r2 = new Rng(977); for (const k of [-1, 1]) for (let i = 0; i < 26; i++) { const x = k * (154.5 + r2.range(-1.2, 1.2)), z = 5 + i * 1.5 + r2.range(-0.5, 0.5); if (!onPath(x, z, 1.6) && free(x, z)) put(r2.pick(['bushC', 'areca', 'banana', 'ginger']), x, z, r2.range(1, 1.25)); } }
  // gardens between the huts
  for (const [x, z] of [[-15, 9.6], [-1.6, -6.6], [11.4, -7], [23.4, -4.6], [15.4, 12.4], [-2, 21], [-19.6, 19.6], [0.8, 16.4], [-46.6, -14.4], [-57.6, 31], [57, 14.6], [-78, 4], [-90.4, 12], [-60.4, 24], [-128, -31], [-101.6, -4], [-104.6, -20.4]]) for (let k = 0; k < 6; k++) { const a = x + r.gauss(1.5), b = z + r.gauss(1.5); if (dry(a, b) && !onPath(a, b)) put(r.pick(['banana', 'ginger', 'bushA', 'taro', 'taroS', 'fernB', 'areca']), a, b, r.range(0.8, 1.1)); }
  // coconut palms over the village, one giant tree by the lookout and two that one finds one's way by
  for (const [n, x, z, s] of [['cocoB', -14.6, 11.6, 1], ['cocoA', 11.4, 5.2, 1.05], ['cocoD', -2.4, 14.6, 0.95], ['cocoA', 23.4, -8.6, 0.95], ['cocoB', 14, 10.6, 1.05], ['cocoD', -20.4, 24, 1], ['cocoA', -3.4, -3.6, 0.95], ['cocoB', 27.6, -8.4, 0.9], ['giant', LOOKOUT.x - 3.2, LOOKOUT.z - 3.4, 1.12], ['fig', 52.6, -22, 1.1], ['fig', -118, 17, 1.12], ['giant', 85.6, 27, 1.1], ['cocoA', -27.4, -77.4, 0.95], ['cocoC', -23.6, -70.6, 0.9], ['cocoD', 33.4, -72.4, 0.95], ['pandanus', 36, -75.4, 0.8]] as const) { if (n === 'giant' && Math.hypot(x - LOOKOUT.x, z - LOOKOUT.z) < 6) { for (let i = out.length - 1; i >= 0; i--) if (Math.hypot(out[i].x - x, out[i].z - z) < 2.6) out.splice(i, 1); out.push({ kind: n, x, y: hf.height(x, z) - 0.15, z, scale: s, rot: 1.1 }); } else put(n, x, z, s); }
  return out;
}
/** Ground that so many boots and wheels have gone over that nothing grows there: 0 to 1, half a metre apart. Drawn by the ground itself. */
export function trodden() {
  const k = 2, n = SIZE * k, data = new Uint8Array(n * n), { land } = guadalcanal(), S = SIZE / 2; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const x = (i + 0.5) / k - S, z = (j + 0.5) / k - S; if (land.surf[land.index(x, z)] !== 6) continue; const a = noise(x / 5.2, z / 5.2, 81), b = noise(x / 1.7, z / 1.7, 82); let v = (0.95 - 0.6 * wood(x, z)) * smoothstep(1.15, 0.45, dPath(x, z) + 0.25 * b);
    if (x > 124 && strip(x, z) < 1) { const e = -strip(x, z), t = z + 36 + (x - 128) * 0.14; v = Math.max(v, smoothstep(-0.5, 3, e) * (0.86 + 0.22 * a) + 0.35 * Math.exp(-(((Math.abs(t) - 2.3) / 0.5) ** 2))); } else { let q = 0; for (const f of FLAGS) if (f.id !== 'ship' && f.id !== 'ridge') q = Math.max(q, smoothstep(17, 6, Math.hypot(f.x - x, f.z - z))); for (const f of Object.values(BASES)) q = Math.max(q, 0.9 * smoothstep(15, 5, Math.hypot(f.x - x, f.z - z))); for (const h of HOUSES) q = Math.max(q, 0.9 * smoothstep(h[5] + 1.5, h[5] - 1.5, Math.hypot(h[1] - x, h[2] - z))); v = Math.max(v, q * (0.68 + 0.5 * a + 0.16 * b)); } data[j * n + i] = Math.round(255 * clamp01(v));
  } return { n, data };
}
/** For the test and the plans: bare height of the finished ground. */
export const flats = (x: number, z: number) => guadalcanal().land.height(x, z);
