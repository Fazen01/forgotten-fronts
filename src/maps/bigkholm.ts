import { Rng } from '../core/Rng';
import { lerp, smoothstep } from '../core/math';
import type { Species, Tree } from '../render/Forest';
import { Land, Things, noise, type Mark, type Pt } from './Land';
import type { Post } from './honkajarvi';
import { BASES as CAMPS, BIG as BIG0, FLAGS as OLD, HOUSES as OLD_HOUSES, SIZE as SMALL, kholm } from './kholm';
import type { Bank } from './Trench';
/** Kholm, big: the town of maps/kholm.ts stays in the middle as it is, and more of it lies around. North-east the market with its trading rows and the tower of the fire brigade, south-west the flax mill with its long hall. In the other two corners a field where gliders came down (north-west) and a timber yard with a windmill (south-east). Turned half round, the ways are the same for both sides; only the houses differ. x = east, z = south. The plan is in plans/kholm/big.md. */
export const SIZE = 576, EDGE = [-196, -236, 196, 236] as const, BASES = CAMPS;
export const FLAGS: Post[] = [...OLD, { id: 'market', name: 'The Trading Rows', x: 50, z: -167, side: 'none', pull: 0.6 }, { id: 'mill', name: 'The Flax Mill', x: -49.5, z: 170.5, side: 'none', pull: 0.6 }];
type P2 = [number, number]; type P3 = [number, number, number]; const turned = <T extends readonly [number, number, ...unknown[]]>(l: readonly T[]) => l.map(([x, z, ...o]) => [-x, -z, ...o] as unknown as T), spun = (l: readonly P3[]): P3[] => l.map(([x, z, a]) => [-x, -z, a + Math.PI]), both = (l: readonly P3[]): P3[] => [...l, ...spun(l)];
/** Between these distances from the river the ground of the small map goes over into the new one. */ const SEAM = [112, 130] as const, ice = { y: 0.05 };
const HALF = {
  /** From the camp in the west round behind the town to the market. */ upper: [[-162, -7], [-165, -24], [-165, -44], [-157, -72], [-140, -101], [-112, -128], [-68, -145], [-24, -141], [8, -150], [27, -160]],
  /** From the old street up to the market. */ market: [[29, -89], [33, -110], [37, -132], [41, -152]],
  /** From the market round to the camp in the east, over the ice. */ east: [[74, -152], [90, -147], [106, -138], [130, -116], [145, -86], [148, -60], [147.5, -37, ice], [150, -15], [153, 5]],
} satisfies Record<string, Pt[]>;
export type RoadName = `${keyof typeof HALF}${'N' | 'S'}`;
export const ROADS = Object.fromEntries(Object.entries(HALF).flatMap(([k, p]) => [[k + 'N', p as Pt[]], [k + 'S', turned(p as Pt[])]])) as Record<RoadName, Pt[]>;
/** Lanes dug into the deep snow. */
const LANES_N: P2[][] = [
  [[6, -124], [3, -133], [0, -143]], // from the lane behind the old town up to the upper street
  [[-104, -161], [-86, -171], [-64, -173], [-42, -171], [-18, -170], [-2, -175], [8, -187], [24, -198], [50, -203], [74, -201], [86, -190]], // behind the houses, round the back of the trading rows
  [[56, -99], [60, -112], [62, -130]], // from the old town between the merchants' houses
  [[90, -168], [100, -164], [106, -154], [105, -143]], // out of the back of the short row
  [[-62, -146], [-66, -128], [-66, -112]], // across the street into the lane behind the old town
];
export const LANES: P2[][] = [...LANES_N, ...LANES_N.map((l) => turned(l))];
/** Houses: name, x, z, which way the front looks (x, z), radius of the level ground; then the yard behind: left, right, back, and where its fence is open. */
type House = [string, number, number, number, number, number, [number, number, number, number[]]?];
/** Round the market and the mill. */
const MARKET: House[] = [['ryady', 50, -192, 0, 1, 17], ['ryady_b', 81.5, -166, -1, 0, 12.5], ['kalancha', 20.5, -172, 1, 0, 10], ['dom_a', 54, -138.5, 0, -1, 8.5], ['dom_b', 70.5, -140, 0, -1, 8.5], ['dom_b', 16, -138.5, 0, -1, 8.5]];
const MILL: House[] = [['lnozavod', -50, 171, 0, -1, 23], ['kotelnaya', -15.5, 176, -1, 0, 8.5], ['truba', -21, 187, 0, 1, 2.6], ['sushilka', -48, 194.5, 0, -1, 9], ['barn', -86, 168, 1, 0, 8.5], ['talo', -54.5, 137.5, 0, 1, 9], ['makasiini', -73, 139.5, 0, 1, 9], ['pirtti', -16, 138.5, 0, 1, 7.5]];
/** The same places on both sides, other houses. */
const ROWS_N: House[] = [
  ['farmhouse', -133, -124, 0.7, 0.7, 8, [9, 9, 12, [5, 22, 34]]], ['pirtti', -92, -151, 0.35, 0.94, 7.5, [8, 9, 11, [14, 30]]], ['talo', -68, -160, 0, 1, 9, [10, 10, 12, [16, 36]]], ['cabin', -44, -157, -0.1, 1, 6], ['pirtti', -22, -154.5, 0.05, 1, 7.5, [8, 8, 11, [6, 22]]], ['torppa', -1, -163, 0.3, 0.95, 6.5],
  ['torppa', -118, -106, -0.7, -0.7, 6.5], ['farmhouse', -88, -121.5, -0.35, -0.94, 8, [9, 9, 9, [8, 24]]], ['sauna', -44, -131, 0, -1, 4.5],
  ['barn', -62, -189, 0.1, 1, 8.5], ['talo', -26, -191, 0, 1, 9, [10, 10, 12, [14, 34]]], ['lato', -3, -200, 1, 0.3, 4.6], ['torppa', 38, -215, 0, 1, 6.5], ['cabin', 64, -214, -0.1, 1, 6], ['makasiini', 95, -200, -0.7, 0.7, 9],
  ['pirtti', 106, -178, -1, 0.2, 7.5, [8, 8, 10, [6, 20]]], ['farmhouse', 126, -138, -0.65, 0.76, 8, [9, 9, 10, [8, 26]]], ['torppa', 108, -116, 0.65, -0.76, 6.5], ['cabin', 131, -90, 0.95, 0.4, 6], ['lato', 161, -92, -1, 0, 4.6], ['sauna', 163, -66, -1, 0, 4.5],
  ['cabin', -178, -60, 0.95, -0.3, 6], ['pirtti', -139, -74, -0.95, -0.3, 7.5, [8, 8, 10, [6, 20]]],
];
const TWIN: Record<string, string> = { farmhouse: 'pirtti', pirtti: 'farmhouse', talo: 'farmhouse', torppa: 'cabin', cabin: 'torppa', sauna: 'savusauna', barn: 'paja', lato: 'aitta', makasiini: 'talo' };
/** A few decimetres more, so that a doorway does not fall between two squares of the grid the bots find their way on. */ const NUDGE: Partial<Record<number, P2>> = {};
export const HOUSES: House[] = [...MARKET, ...MILL, ...ROWS_N, ...ROWS_N.map(([n, x, z, a, b, k, y]): House => [TWIN[n] ?? n, -x, -z, -a, -b, k, y]), ['vetryak', 136, 197, -0.8, -0.6, 4.6], ['sushilka', 154, 176, -1, 0.2, 9]].map(([n, x, z, ...o], i) => [n, (x as number) + (NUDGE[i]?.[0] ?? 0), (z as number) + (NUDGE[i]?.[1] ?? 0), ...o] as House);
/** Fences higher than a man, corner by corner. */
const PLANKS_N: P2[][] = [[[-104, -138], [-97, -142]], [[-52, -158], [-57, -160]], [[-34, -156], [-38, -158]], [[-12, -152], [-8, -156]], [[-28, -128], [-20, -132]], [[28, -138], [32, -138]], [[24, -126], [24, -118]], [[47, -128], [47, -118]], [[78, -138], [84, -142]], [[86, -130], [94, -128]], [[70, -198], [78, -197]], [[28, -190], [31, -194]], [[6, -196], [12, -202]], [[114, -168], [118, -160]], [[96, -122], [102, -126]], [[-126, -92], [-130, -86]], [[-148, -106], [-152, -98]], [[-78, -186], [-74, -180]], [[-46, -186], [-40, -182]]];
/** Walls of snow blocks, too high to look over: x, z, turn. */
const BLOCKS_N: P3[] = [
  // along the upper street and behind it
  [-156, -36, 1.4], [-171, -52, 0.9], [-150, -84, 0.9], [-162, -62, 0.4], [-128, -108, 0.8], [-104, -124, 0.5], [-108, -142, 0.7], [-80, -140, 0.2], [-54, -138, 1.2], [-54, -150, 0.4], [-32, -147, 1.5], [-12, -138, 0.5], [-8, -148, 1.3], [14, -147, 0.3], [-80, -164, 0.5], [-50, -178, 1.3], [-36, -165, 0.2], [-10, -178, 0.9], [-44, -200, 0.3], [-14, -204, 1.3], [14, -193, 0.6],
  // round the market
  [30, -186, 0.6], [32, -166, 1.5], [46, -148.5, 0.2], [64, -150, 0.1], [35, -124, 1.2], [44, -138, 1.5], [70, -124, 0.4], [92, -154, 0.9], [94, -178, 0.3], [84, -206, 0.4], [54, -207, 0.1],
  // the east street and the way to the camp
  [112, -128, 0.7], [118, -150, 1.2], [122, -118, 0.2], [138, -108, 0.7], [140, -78, 0.4], [153, -74, 1.4], [142, -58, 1.3], [138, -48, 0.5], [156, -54, 0.9], [118, -96, 0.4], [104, -104, 1.1],
  // the field of the gliders (and the timber yard)
  [-112, -172, 0.3], [-128, -164, 1.1], [-140, -180, 0.6], [-160, -186, 1.4], [-120, -200, 0.2], [-90, -196, 1.3], [-116, -212, 0.7], [-134, -214, 0.2], [-162, -210, 0.9], [-172, -168, 0.4], [-154, -152, 0.3], [-176, -140, 0.9], [-166, -118, 1.2], [-86, -214, 0.4],
];
/** Low walls to shoot over. */
const LOW_N: P3[] = [[-158, -50, 1.4], [-147, -92, 1.0], [-122, -124, 0.9], [-98, -136, 0.4], [-74, -148.5, 0.1], [-40, -146, -0.1], [2, -152.5, 0.3], [-70, -174.5, 0.1], [-30, -174, 0], [-6, -186, 1.2], [20, -192, 0.6], [58, -201, 0.1], [98, -158, 1.2], [110, -142, 0.6], [128, -124, 0.8], [139, -96, 1.1], [151, -50, 1.4], [142, -66, 1.5], [-116, -174, 0.4], [-142, -198, 1.2], [-106, -190, 1.4], [-146, -161, 0.2], [-168, -192, 0.7], [-96, -180, 0.3], [-160, -134, 0.9], [-118, -218, 0.1], [76, -118, 0.6], [88, -116, 1.2], [28, -114, 1.4]];
/** On the square between the stalls, and before the hall of the mill. */
const SQUARE: { high: P3[]; low: P3[] } = { high: [[42, -183, 0.1], [57.5, -166, 1.45], [72, -172, 1.2], [50, -157.5, 0.15]], low: [[45.5, -167, 1.5], [52, -171.2, 0.05], [32.5, -181.5, 0.9], [66, -160, 0.8], [55, -183, 0.2], [40, -160, 0.6]] }, YARD: { high: P3[]; low: P3[] } = { high: [[-62, 157, 0.1], [-36, 156.5, -0.1], [-76, 160, 1.3], [-24, 164, 1.5], [-32, 185, 0.8], [-68, 187, 0.4], [-80, 182, 1.2]], low: [[-50, 158, 0], [-44, 152, 0.4], [-70, 152, 0.2], [-26, 154, 0.9], [-60, 183.5, 0.1], [-36, 190, 1.4], [-78, 176, 1.5], [-8, 164, 0.4]] };
/** Machine gun nests: x, z, which way they look (x, z). */
const NESTS_N: [number, number, number, number][] = [[-152, -110, 0.8, -0.3], [-76, -136, 1, 0], [33, -148, 0.7, -0.9], [97, -145, -0.8, -0.6], [139, -122, -0.7, -0.7], [-112, -152, 0.9, 0.3]];
export const NESTS = [...NESTS_N, ...NESTS_N.map(([x, z, a, b]): [number, number, number, number] => [-x, -z, -a, -b])];
/** Drifts: x, z, half length, half width, height, turn. */
const DRIFTS_N: [number, number, number, number, number, number][] = [[-126, -210, 7, 3, 1.7, 0.4], [-146, -180, 7, 3, 1.8, -0.5], [-108, -182, 6, 2.8, 1.7, 0.9], [-170, -202, 6, 3, 1.7, 0.2], [-160, -164, 6, 2.8, 1.6, -0.8], [-134, -152, 6, 2.6, 1.6, 0.3], [-94, -204, 6, 2.8, 1.6, -0.3], [-174, -152, 6, 2.8, 1.7, 1.1], [-80, -204, 5, 2.4, 1.5, 0.6], [116, -188, 5, 2.4, 1.5, 0.4], [152, -106, 5, 2.4, 1.6, 1.2]];
export const DRIFTS = [...DRIFTS_N, ...DRIFTS_N.map(([x, z, l, w, h, a]): typeof DRIFTS_N[number] => [-x, -z, l, w, h, a])];
/** Shell holes: x, z, radius, depth. */
const HOLES_N: [number, number, number, number][] = [[-168, -34, 2.4, 0.9], [-150, -76, 2.6, 1], [-134, -106, 2.6, 1], [-102, -130, 2.4, 0.9], [-78, -154, 2.4, 0.9], [-54, -166, 2.4, 0.9], [-34, -138, 2.2, 0.8], [-10, -143, 2.4, 0.9], [36, -145, 2.4, 0.9], [66, -128, 2.4, 0.9], [84, -156, 2.4, 0.9], [114, -134, 2.6, 1], [122, -106, 2.6, 1], [146, -70, 2.4, 0.9], [-116, -192, 2.8, 1.1], [-140, -170, 2.8, 1], [-156, -196, 2.6, 1], [-98, -172, 2.4, 0.9], [-130, -222, 2.6, 1], [-150, -218, 2.4, 0.9], [-46, -210, 2.4, 0.9], [16, -210, 2.4, 0.9], [78, -210, 2.4, 0.9], [112, -164, 2.4, 0.9]];
export const HOLES = [...HOLES_N, ...HOLES_N.map(([x, z, r, d]): [number, number, number, number] => [-x, -z, r, d])];
const dist = (x: number, z: number, a: number, b: number, rx = 1, rz = rx) => Math.hypot((x - a) / rx, (z - b) / rz), bell = (x: number, z: number, a: number, b: number, rx: number, rz = rx) => Math.exp(-(dist(x, z, a, b, rx, rz) ** 2));
/** How far trees and rocks keep from the middle of a big thing. */
export const BIG: Record<string, number> = { ...BIG0, ryady: 18, ryady_b: 13, kalancha: 10, dom_a: 8.5, dom_b: 8.5, lnozavod: 23, kotelnaya: 8, truba: 3, sushilka: 9.5, vetryak: 6, laryok: 2.4, prilavok: 3.4, prilavok_b: 3.4, doski: 2.6, kipy: 2.6 };
/** Distance to a line of points. */ const toLine = (l: readonly (readonly [number, number, ...unknown[]])[], x: number, z: number) => { let d = 1e9; for (let q = 0; q + 1 < l.length; q++) { const [ax, az] = l[q], dx = l[q + 1][0] - ax, dz = l[q + 1][1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz))); d = Math.min(d, Math.hypot(x - ax - dx * t, z - az - dz * t)); } return d; };
export interface BigTown { land: Land; things: Things; roads: Record<string, Mark[]>; poles: P2[][]; trees: Tree[]; banks: Bank[] }
/** The ground before anything was built on it. */
const bare = (x: number, z: number) => {
  let y = 5.3 + 1.1 * noise(x / 62, z / 62, 1) + 0.6 * noise(x / 24, z / 24, 2); for (const q of [1, -1]) y += 1.8 * bell(x, z, -44 * q, -200 * q, 36, 20) + 2.4 * bell(x, z, -150 * q, -205 * q, 26, 18) + 2.4 * bell(x, z, 112 * q, -168 * q, 18, 24) + 1.8 * bell(x, z, -150 * q, -130 * q, 22, 18) - 0.9 * bell(x, z, -112 * q, -186 * q, 26, 20);
  const n = 5 * noise(x / 26, z / 26, 6), e = 1 - (1 - smoothstep(192, 246, Math.abs(x) + n)) * (1 - smoothstep(228, 272, Math.abs(z) + n)); return y + e * (12 + 5 * noise(x / 30, z / 30, 7)) + 0.24 * noise(x / 9, z / 9, 3) + 0.06 * noise(x / 2.7, z / 2.7, 5);
};
let made: BigTown | null = null;
export function bigkholm(): BigTown {
  if (made) return made; const small = kholm(), land = new Land(SIZE), r = new Rng(1943), things = new Things(land, r), T = things.add.bind(things), F = Things.face, put = things.put.bind(things), row = things.row.bind(things), S = SMALL / 2 - 1;
  // ---------------------------------------------------------------- land
  land.each((x, z, i) => { const k = smoothstep(SEAM[0], SEAM[1], Math.abs(z)), o = Math.abs(x) <= S && k < 1 ? small.land.index(x, z) : -1; if (o < 0) { land.h[i] = Math.abs(x) <= S ? bare(x, z) : k < 1 ? small.land.height(Math.sign(x) * S, z) : bare(x, z); return; } land.h[i] = lerp(small.land.h[o], bare(x, z), k); land.firm[i] = small.land.firm[o] * (1 - k); land.wet[i] = small.land.wet[o]; if (k < 0.5) { land.surf[i] = small.land.surf[o]; land.open[i] = small.land.open[o]; } });
  /* the square and the yard of the mill are level */ for (const q of [1, -1]) land.pad(50 * q, -167 * q, 30, 0, 0.5);
  for (const [, x, z, , , k] of OLD_HOUSES) if (Math.abs(z) + k > SEAM[0]) land.pad(x, z, k, 0, 0.6); for (const [, x, z, , , k] of HOUSES) land.pad(x, z, k, 0, k > 12 ? 0.4 : 0.7); for (const [x, z] of NESTS) land.pad(x, z, 2.4);
  const roads: Record<string, Mark[]> = { ...small.roads }; for (const n of Object.keys(ROADS) as RoadName[]) roads['street_' + n] = land.road(ROADS[n], { half: 2.6, banks: 0.45, grade: n.startsWith('east') ? 0.3 : 0.17, soft: 4.5, clear: 2, surface: 1 });
  for (const l of LANES) { land.each((x, z, i) => { if (land.paved(i) || land.wet[i]) return; const d = toLine(l, x, z); if (d < 5) land.h[i] += 0.55 * smoothstep(4.6, 3, d) * smoothstep(1.5, 2.5, d); }); land.gully(l, 1.2, 0.95, 1.6); }
  land.soften(); for (const [x, z] of NESTS) land.pad(x, z, 2.5, 0, 0.5);
  const high: P3[] = [...both(BLOCKS_N), ...SQUARE.high, ...YARD.high], low: P3[] = [...both(LOW_N), ...SQUARE.low, ...YARD.low]; for (const [a, b] of [...high, ...low]) { const d = 1.7, tilt = Math.hypot(land.height(a + d, b) - land.height(a - d, b), land.height(a, b + d) - land.height(a, b - d)) / (2 * d); if (tilt > 0.15) land.pad(a, b, 2.1, 0, 0.8); } for (const d of DRIFTS) land.bump(...d); for (const h of HOLES) land.crater(...h);
  /* trodden snow on the square and before the hall */ land.each((x, z, i) => { if (land.wet[i] || land.surf[i] === 3) return; for (const [a, b, rx, rz] of [[50, -166, 27, 20], [-50, 156, 30, 9]]) if (dist(x, z, a, b, rx, rz) + 0.22 * noise(x / 6, z / 6, 14) + 0.1 * noise(x / 2.4, z / 2.4, 15) < 1) { land.surf[i] = 1; land.open[i] = 1; } });
  // ---------------------------------------------------------------- what stays from the small map
  const NEW = Object.values(ROADS), onRoad = (x: number, z: number, pad: number) => NEW.some((l) => toLine(l, x, z) < 2.7 + pad), size = (n: string) => BIG[n] ?? 1.7;
  /** Three things that stand a little too close to their neighbours. */ const TIGHT = [[-87, -65], [122.5, -8.5], [-114.8, -3]];
  for (const t of small.things.items) { if (TIGHT.some(([x, z]) => Math.hypot(t.x - x, t.z - z) < 0.6) || Math.abs(t.z) > 132 || onRoad(t.x, t.z, Math.min(size(t.n), 2)) || (Math.abs(t.z) > 100 && HOUSES.some((h) => Math.hypot(h[1] - t.x, h[2] - t.z) < size(h[0]) + size(t.n) - 1.5))) continue; if (Math.abs(t.z) < SEAM[0] - 6) things.items.push({ ...t }); else T(t.n, t.x, t.z, t.yaw, { hurt: t.hurt }); } const old = things.items.length;
  for (const s of small.things.stones) if (Math.abs(s.z) < 100 && !onRoad(s.x, s.z, 1)) things.stones.push({ ...s, y: land.height(s.x, s.z) - (s.n.startsWith('rock') ? 0.14 * s.s : 0) });
  // ---------------------------------------------------------------- houses and yards
  const lane = (x: number, z: number) => LANES.some((l) => toLine(l, x, z) < 2.6), skip = (x: number, z: number) => lane(x, z) || onRoad(x, z, 0.6) || HOUSES.some((h) => Math.hypot(h[1] - x, h[2] - z) < size(h[0]) * 0.75) || things.items.some((t) => !t.n.startsWith('zabor') && Math.hypot(t.x - x, t.z - z) < Math.min(size(t.n), 4) + 0.6);
  for (const [n, x, z, a, b] of HOUSES) T(n, x, z, F(a, b));
  for (const [, x, z, a, b, , yard] of HOUSES) { if (!yard) continue; const [l, q, back, gaps] = yard, L = Math.hypot(a, b), f = [a / L, b / L], at = (u: number, v: number): P2 => [x + f[1] * u + f[0] * v, z - f[0] * u + f[1] * v], c = [at(-l, 1), at(-l, -back), at(q, -back), at(q, 1)]; let s0 = 0; for (let i = 0; i < 3; i++) { const [ax, az] = c[i], [bx, bz] = c[i + 1], d = Math.hypot(bx - ax, bz - az), k0 = s0; row('zabor', [c[i], c[i + 1]], 3, { skip: (px, pz) => skip(px, pz) || gaps.some((g) => Math.abs(g - k0 - Math.hypot(px - ax, pz - az)) < 1.6) }); s0 += d; } }
  for (const [x, z, a, b] of NESTS) T('nest', x, z, F(a, b)); for (const q of [1, -1]) for (const l of PLANKS_N) row('zabor', q > 0 ? l : turned(l), 3, { skip }); for (const [x, z, a] of high) T('lumimuuri', x, z, a); for (const [x, z, a] of low) T('lumimuuri_b', x, z, a);
  dress({ T, F, put, row, things });
  // ---------------------------------------------------------------- telegraph line along the new streets
  const line = (m: Mark[], off: number, from: number, to: number) => { const out: P2[] = []; for (let i = from; i <= Math.min(m.length - 4, to); i += 27) { const a = m[i], b = m[i + 3], l = Math.hypot(b.x - a.x, b.z - a.z); out.push([a.x - ((b.z - a.z) / l) * off, a.z + ((b.x - a.x) / l) * off]); } return out; }, fresh = (['upperN', 'upperS', 'eastN', 'eastS'] as const).map((n) => line(roads['street_' + n], 4.4, n.startsWith('upper') ? 40 : 8, 999).filter(([x, z]) => Math.abs(z) > 34 && !things.items.some((t) => Math.hypot(t.x - x, t.z - z) < Math.min(size(t.n), 7) + 0.3))), poles = [...small.poles, ...fresh];
  // ---------------------------------------------------------------- forest
  const onPole = (x: number, z: number) => poles.some((p) => p.some(([a, b]) => Math.hypot(a - x, b - z) < 2.2)), solid = (x: number, z: number, pad: number) => things.items.some((t) => { const k = BIG[t.n] ?? 2.2; return Math.abs(t.x - x) < k + pad && Math.abs(t.z - z) < k + pad; }), KEEP = 98;
  const trees: Tree[] = small.trees.filter((t) => Math.abs(t.z) < KEEP && Math.abs(t.x) < S - 3 && !onRoad(t.x, t.z, 1.4) && !onPole(t.x, t.z) && !things.items.slice(old).some((i) => { const k = BIG[i.n] ?? 2.2; return Math.abs(i.x - t.x) < k + 1.2 && Math.abs(i.z - t.z) < k + 1.2; })).map((t) => ({ ...t, y: land.height(t.x, t.z) - 0.08 })), C = 3.5, N = Math.floor(SIZE / C);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = (i + r.range(0.08, 0.92)) * C - SIZE / 2, z = (j + r.range(0.08, 0.92)) * C - SIZE / 2, a = r.next(), b = r.next(), u = r.next(), s = r.range(0.78, 1.2), t = r.range(0, 6.28); if ((Math.abs(z) < KEEP && Math.abs(x) < S - 3) || Math.max(Math.abs(x), Math.abs(z)) > SIZE / 2 - 4 || Math.abs(Math.abs(z) - EDGE[3]) < 1.2 || Math.abs(Math.abs(x) - EDGE[2]) < 1.2) continue; const w = wood(x, z, land); if (a > w * 0.62 || solid(x, z, 1.6) || onPole(x, z)) continue; const kind: Species = b < (w < 0.1 ? 0.85 : 0.07) ? 'birchA' : u < 0.36 ? 'spruceA' : u < 0.62 ? 'spruceB' : u < 0.76 ? 'pineA' : 'spruceC'; trees.push({ x, y: land.height(x, z) - 0.08, z, kind, scale: s, rot: t }); }
  // ---------------------------------------------------------------- rocks, stumps, bushes
  const byTree = (x: number, z: number, d: number) => trees.some((t) => Math.abs(t.x - x) < d && Math.abs(t.z - z) < d), paved = (x: number, z: number) => land.surf[land.index(x, z)] === 1, free = (x: number, z: number, d: number) => !solid(x, z, d) && !byTree(x, z, d * 0.7) && !onPole(x, z) && land.open[land.index(x, z)] < 0.5 && ![[0, 0], [2, 0], [-2, 0], [0, 2], [0, -2]].some(([a, b]) => paved(x + a, z + b)) && !land.wet[land.index(x, z)] && land.surf[land.index(x, z)] !== 3;
  const sow = (n: string[], count: number, d: number, size_: [number, number], where: (x: number, z: number) => number, gap = 0) => { let k = 0; for (let t = 0; t < count * 30 && k < count; t++) { const x = r.range(-200, 200), z = r.range(-244, 244); if (Math.abs(z) < 100 || r.next() > where(x, z) || !free(x, z, d) || (gap && things.stones.some((s) => Math.hypot(s.x - x, s.z - z) < gap))) continue; things.stone(r.pick(n), x, z, r.range(...size_)); k++; } };
  sow(['rockA', 'rockB', 'rockC'], 50, 1.4, [0.8, 1.6], () => 0.5, 9); sow(['stump'], 46, 0.8, [0.8, 1.2], (x, z) => 0.1 + 0.9 * Math.min(1, wood(x, z, land) * 2), 4); sow(['snagA', 'snagB', 'snagC'], 26, 1, [0.8, 1.1], (x, z) => (Math.abs(z) < 205 ? 0.6 : 0.1), 9); sow(['shrub'], 170, 0.8, [0.8, 1.4], () => 0.5, 3);
  // no two fences and snow walls in a row are quite the same
  const odd = (x: number, z: number) => { const v = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453; return v - Math.floor(v); }; for (const t of things.items.slice(old)) { const u = odd(t.x, t.z); if (t.n === 'zabor') t.n = u < 0.62 ? 'zabor' : u < 0.84 ? 'zabor_b' : 'zabor_c'; else if (t.n === 'lumimuuri' && u < 0.35) t.n = 'lumimuuri_c'; if ((t.n.startsWith('zabor') || t.n.startsWith('lumimuuri')) && odd(t.z, t.x) < 0.5) t.yaw += Math.PI; }
  return (made = { land, things, roads, poles, trees, banks: [...small.banks] });
}
/** How thick the forest stands in the new part, 0 to 1. */
const COPSES = [[-100, -112, 12, 7, 0.6], [80, -114, 14, 7, 0.7], [92, -132, 7, 6, 0.6], [150, -132, 24, 24, 0.85], [172, -104, 16, 34, 0.85], [134, -176, 22, 26, 0.85], [114, -208, 40, 16, 0.85], [30, -230, 60, 9, 0.8], [-20, -222, 40, 10, 0.8], [-78, -200, 9, 10, 0.6], [-116, -152, 7, 6, 0.5], [-178, -118, 16, 26, 0.8], [-182, -196, 10, 40, 0.8], [-64, -216, 24, 9, 0.75], [10, -172, 6, 6, 0.4], [-172, -80, 12, 14, 0.75], [-122, -78, 10, 8, 0.6], [-140, -232, 60, 8, 0.8]] as const;
function wood(x: number, z: number, land: Land) { const i = land.index(x, z), o = land.open[i]; if (o >= 1 || land.wet[i]) return 0; const n = noise(x / 17, z / 17, 8), rim = Math.max(smoothstep(218, 234, Math.abs(z) + 8 * n), smoothstep(172, 190, Math.abs(x) + 8 * n)); let d = 0.92 * rim * (0.75 + 0.5 * noise(x / 11, z / 11, 9)); for (const s of [1, -1]) for (const [a, b, rx, rz, v] of COPSES) d = Math.max(d, v * smoothstep(1.15, 0.72, dist(x, z, a * s, b * s, rx, rz) + 0.22 * n)); return Math.max(d, 0.05) * (1 - o); }
interface Hand { T: Things['add']; F: typeof Things.face; put: Things['put']; row: Things['row']; things: Things }
/** Everything that stands about between the houses. */
function dress({ F, put }: Hand) {
  const twice = (n: string, l: P3[]) => put(n, both(l));
  // the market: tables under narrow roofs, booths, what was left behind
  put('prilavok', [[38, -178.5, 0.05], [48, -178, 0], [66.5, -173, 1.5], [36, -168, 1.62], [58, -153.5, -0.06]]); put('prilavok_b', [[57, -175, 0.08], [62, -165.5, 1.5], [47, -152.5, 3.2]]); put('laryok', [[70, -181, -0.7], [29, -152.5, 0.9], [43.5, -172.5, 1.4], [71, -161, -1.4], [64, -157, -0.4]]); put('sleigh', [[54, -161.5, 0.5], [41, -164, 2.2]]); put('truck_snowed', [[62, -183, 1.5]]); put('crate_supply', [[53.5, -178, 0.4], [68, -167.5, 1], [32, -174.5, 0.6]]); put('fueldrum', [[29, -164], [29.8, -163.4]]); put('woodpile', [[30, -178.5, 0]]); put('well', [[39, -155.5, 0.4]]); put('sandbags', [[51.5, -162.6, 0.1], [46.5, -169.8, 1.5]]); put('kniferest', [[37, -149, 0.3], [30, -157, 1.2], [74.5, -148.5, 1.4]]); put('campfire', [[54.5, -168.8, 0]]);
  // the mill: bales, boards, sledges
  put('kipy', [[-58, 160.8, 0.05], [-40, 160.8, -0.04], [-73.5, 156, 1.5], [-26.5, 181, 1.2], [-34, 193, 0.1], [-60, 187.5, 0.05], [-30, 159, 1.5], [-68, 194, 0.6]]); put('sleigh', [[-54, 153, 1.4], [-24.5, 169, 0.2]]); put('truck_snowed', [[-46, 155, 1.7]]); put('crate_supply', [[-66, 159.5, 0.5], [-35.5, 183.5, 1]]); put('fueldrum', [[-23.5, 173.5], [-24.2, 174.3]]); put('woodpile', [[-27.5, 187, 0]]); put('well', [[-39, 151.5, 0.4]]); put('sandbags', [[-56, 156.5, 0.1], [-26.8, 160.5, 1.5]]); put('kniferest', [[-37, 149, 0.3], [-30, 153, 1.2], [-76, 154.5, 1.4]]);
  // along the streets
  twice('sandbags', [[-160, -56, 1.3], [-118, -119, 0.8], [-60, -141.5, 0.1], [-16, -146, 0.2], [32, -120, 1.5], [100, -136, 0.5], [136, -102, 0.9], [141, -72, 1.4]]); twice('woodpile', [[-126, -119, 0.8], [-83, -157, 1.2], [-56, -153, 0.4], [-11, -157.5, 0.6], [30, -126, 1.5], [116, -146, 0.8], [124, -88, 1.5], [-52, -192, 0.3]]); twice('sleigh', [[-100, -146, 0.4], [-36, -150, 1.7], [45, -131, 1.3], [120, -124, 0.9]]); twice('haystack', [[-92, -190, 0.4], [-40, -206, 1], [108, -194, 0.5], [-148, -124, 0.7], [16, -200, 0.2]]); twice('logpile', [[-126, -146, 0.8], [100, -112, 0.4], [74, -206, 0.2]]); twice('well', [[-78, -146.5, 0.4], [-34, -180, 0.2], [112, -124, 0.5]]); twice('kniferest', [[-141, -108, 0.7], [-90, -140.5, 1.4], [-4, -148, 1.2], [38, -118, 0.2], [94, -142, 1.1], [144, -92, 0.1]]);
  put('truck_burnt', [[-50, -145.5, F(1, 0.1)], [120, -128, F(0.7, 0.7)]]); put('truck_shot', [[-117, 131, F(-0.7, -0.7)], [70, 142.5, F(-1, 0.1)]]); put('crate_supply', [[-72, -152, 0.4], [70, 151, 1], [110, -132, 0.6], [-108, 131, 0.2]]);
  twice('pylvas', [[-148, -96, 0.8], [-101, -127.5, 0.5], [-46, -139.5, 0.2], [4, -145.5, 2.8], [37.5, -106, 1.6], [96, -140, 2.4], [135, -105, 2.2]]); twice('opaste_e', [[-104, -136.5, F(0.5, 0.9)]]); put('opaste_b', [[36.5, -98, F(0.2, 1)], [-36.5, 98, F(-0.2, -1)]]); put('opaste_d', [[24, -149, F(-0.6, 0.8)], [-24, 149, F(0.6, -0.8)]]);
  // the field of the gliders
  put('liitokone', [[-124, -187, 0.7], [-151, -206, 2.1], [-103, -203, -0.5], [-150, -174, 1.3]]); put('sailio', [[-116, -178, 0.7], [-134, -196, 2.2], [-142, -188, 1.1], [-96, -188, 2.6], [-164, -176, 0.4], [-128, -174, 0.2]]); put('sailio_b', [[-112, -196, 0.5], [-158, -192, 0.8], [-138, -206, 1.4]]); put('crate_supply', [[-120, -180, 0.4], [-147, -200, 0.9], [-108, -198, 0.2]]); put('campfire', [[-132, -180, 0]]); put('viitta', [[-108, -164, 0], [-120, -172, 1], [-134, -166, 2], [-146, -158, 0.4], [-156, -142, 3], [-160, -124, 1.4], [-92, -178, 0.6]]); put('kniferest', [[-114, -166, 0.6], [-140, -160, 0.2]]);
  // the timber yard with its windmill
  put('doski', [[112, 176, 0.05], [112, 181, 0], [118.5, 178.5, 1.57], [104, 186, 1.55], [111, 190, 1.6], [122, 188, 0.1], [128, 183, 0.05], [122, 197, 1.5], [146, 188, 0.6], [150, 196, 0.1], [142, 206, 0.2], [127, 203.5, 1.5], [116, 205, 0.1], [158, 186, 1.5], [104, 200, 0.2], [134, 176, 1.55], [141, 176, 0.1]]); put('logpile', [[126, 170, 0.1], [162, 198, 1.4], [108, 211, 0.3], [150, 210, 0.2], [96, 192, 1.2]]); put('sleigh', [[124, 179, 0.4], [140, 184, 2]]); put('woodpile', [[142, 178, 0.2]]); put('viitta', [[108, 164, 0], [122, 166, 1], [134, 161, 2], [146, 157, 0.4], [156, 142, 3], [160, 124, 1.4], [92, 178, 0.6]]); put('kniferest', [[114, 166, 0.6], [140, 160, 0.2]]); put('crate_supply', [[130, 192, 0.4], [118, 184.5, 1]]); put('campfire', [[132, 187, 0]]); put('rowboat', [[156, 206, 0.8]]);
}
