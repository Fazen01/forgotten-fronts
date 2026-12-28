import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import type { SurfaceId } from '../physics/Heightfield';
import type { Post } from './honkajarvi';
import { Land, Things, noise, type Mark } from './Land';
import { BASES as CAMPS, FLAGS as OLD, HOUSES, PATHS, RAILS, ROADS, beyond, crest, dWall, dry, greatwall, grove as groveOld, lift, way } from './greatwall';
import { LANE } from './greatwallfields';
import { curve, seg, turned, type P2 } from './shapes';
import { dressBig } from './bigwalldress';
import { CLAYS, MINE, mineRoof } from './bigwallclay';
import { PIT, WILD } from './bigwallplan';
export { PIT, WILD };
/** The Great Wall, the big map: everything of the smaller one stands where it stood, and behind it two more valleys open. In the north-east the Japanese dig coal out of an open pit, in the south-west a monastery climbs a hill in terraces. Between them the Wall runs on over the mountains, wild and broken, and one can climb through it. The plan behind it is in plans/greatwall/big.md. */
export const SIZE = 640, EDGE = [-176, -226, 176, 226] as const, BASES = CAMPS;
/** Up to here the old map is taken as it is, and from there on the new land begins. */ const SEAM = [105, 127] as const;

// ------------------------------------------------------------------ the open pit
/** How far out of the middle of the pit, measured across. */ export const inPit = (x: number, z: number) => Math.hypot((x - PIT.x) / PIT.wide, z - PIT.z) + 1.1 * noise(x / 9, z / 9, 611) + 0.5 * noise(x / 3.5, z / 3.5, 612);
/** Steps of the pit: out from the middle, height. */
const BENCH: P2[] = [[0, -8], [11.5, -8], [13.6, -3.7], [18.8, -3.5], [20.8, 0.8], [26.2, 1], [28.4, PIT.rim], [60, PIT.rim]];
const along = (t: P2[], s: number) => { for (let i = 0; i + 1 < t.length; i++) if (s <= t[i + 1][0]) return lerp(t[i][1], t[i + 1][1], clamp01((s - t[i][0]) / (t[i + 1][0] - t[i][0]))); return t[t.length - 1][1]; };
/** The cart road winds down into it: once and a quarter round. */
const SPIRAL: [number, number, { y?: number }][] = Array.from({ length: 21 }, (_, i) => { const t = i / 20, a = -0.35 - t * 7.4, e = lerp(31.5, 9.2, t); return [PIT.x + PIT.wide * e * Math.cos(a), PIT.z + e * Math.sin(a), i % 4 ? {} : { y: lerp(PIT.rim, PIT.floor, clamp01(t * 1.06)) }]; });
/** Straight up from the floor to the loading stage: the waggons were pulled up here on a rope. */
export const INCLINE: P2[] = [[62, -168.5], [62, -164], [62, -142], [62, -137]];
/** The narrow railway from the loading stage to the station. */ export const TRAM: P2[] = [[62, -136], [64, -124], [72, -108], [80, -88], [84, -62], [86, -42], [84, -30]];

// ------------------------------------------------------------------ the monastery
export interface Terrace { x0: number; z0: number; x1: number; z1: number; y: number }
/** Forecourt, court of the great hall, court of the pagoda, court under the summit. */
export const TERRACES: readonly Terrace[] = [{ x0: -80, z0: 121, x1: -44, z1: 135, y: 4 }, { x0: -88, z0: 145, x1: -36, z1: 169, y: 8.4 }, { x0: -86, z0: 178, x1: -38, z1: 203, y: 13.2 }, { x0: -78, z0: 211, x1: -46, z1: 222, y: 17.4 }];
/** Flights of stairs: middle at the foot, middle at the head, half width. */
export interface Flight { ax: number; az: number; bx: number; bz: number; half: number; y0: number; y1: number }
const [T0, T1, T2, T3] = TERRACES;
export const FLIGHTS: readonly Flight[] = [
  { ax: -62, az: 135.4, bx: -62, bz: 145.4, half: 3.4, y0: T0.y, y1: T1.y }, { ax: -79, az: 168.6, bx: -79, bz: 178.4, half: 1.9, y0: T1.y, y1: T2.y }, { ax: -45, az: 168.6, bx: -45, bz: 178.4, half: 1.9, y0: T1.y, y1: T2.y }, { ax: -62, az: 202.6, bx: -62, bz: 211.4, half: 2.6, y0: T2.y, y1: T3.y },
];
/** The wood of little pagodas, where the abbots of six hundred years are buried. */ export const STUPAS = { x0: -122, z0: 152, x1: -93, z1: 200 } as const;
export const FLAGS: Post[] = [OLD[0], { id: 'temple', name: 'The Cloud Temple', x: -62, z: 184.5, side: 'cn', r: 14, pull: 0.4 }, ...OLD.slice(1, 4), { id: 'mine', name: 'The Coal Pit', x: PIT.x, z: PIT.z, side: 'jp', r: 14, pull: 0.4 }, OLD[4]];

// ------------------------------------------------------------------ the Wall beyond the towers

// ------------------------------------------------------------------ ways
/** From the station past the miners' houses to the pit; from the farm of Willow Village past the inn to the monastery. */
const ROAD_N: P2[] = [[107, -27], [113, -46], [116, -66], [115, -76], [114, -92], [112, -110], [106, -128], [99, -146], [97, -160], [100, -168]], ROAD_S: P2[] = [[-107, 28], [-113, 46], [-116, 66], [-115, 76], [-113, 92], [-108, 108], [-96, 120], [-80, 127], [-66, 128]];
export const BIG_ROADS: P2[][] = [curve(ROAD_N), curve(ROAD_S)];
export const BIG_PATHS: P2[][] = [
  /* north: from the Beacon Tower down into the valley, to the gallery, over the hill to the rim of the pit, and round behind it */
  [[-20, -87], [-10, -104], [-7, -124], [-12, -148], [-13, -170]], [[-10, -104], [8, -118], [22, -130]], [[-13, -170], [-10, -190], [6, -204], [26, -211], [52, -214], [84, -212], [104, -200], [104, -184]], [[22, -130], [40, -134], [58, -134]], [[58, -134], [80, -140], [97, -148]], [[106, -128], [128, -146], [134, -168], [124, -188], [104, -196]],
  /* through the broken Wall in the north, up from the Chinese camp and down to the pit */
  [[-146, -20], [-151, -48], [-146, -74], [-140, -96], [-150, -112], [-140, -122], [-128, -118], [-126, -132], [-112, -130], [-104, -136.5], [-94, -143], [-86, -156], [-70, -158], [-60, -148], [-46, -158], [-30, -166], [-13, -170]],
  /* south: the same way through the Wall from the Japanese camp to the monastery */
  [[146, 20], [151, 48], [146, 74], [140, 96], [150, 112], [140, 122], [128, 118], [126, 132], [112, 130], [104, 136.5], [94, 143], [86, 156], [70, 158], [60, 148], [46, 158], [28, 164], [8, 166]],
  /* from the Dragon Tower down the valley to the eastern gate of the monastery, to its forecourt, and round to the summit */
  [[20, 87], [10, 104], [4, 124], [6, 146], [8, 166], [-4, 178], [-14, 186], [-26, 190], [-38, 192]], [[10, 104], [-10, 116], [-30, 126], [-46, 129]], [[4, 134], [-10, 144], [-24, 152], [-36, 156]], [[8, 166], [8, 188], [-4, 204], [-22, 212], [-36, 217], [-46, 217]],
  /* west of it: past the wood of little pagodas */
  [[-108, 108], [-122, 126], [-127, 146], [-118, 158], [-104, 166], [-96, 184], [-86, 190]], [[-104, 166], [-96, 158], [-88, 156]], [[-127, 146], [-134, 170], [-126, 196], [-108, 210], [-92, 218], [-78, 217]],
];
/** Houses of the miners and the inn of the pilgrims: name, x, z, turn, radius of the level spot. */
const U = Math.PI / 2, H = Math.PI;
export const BIG_HOUSES: readonly (readonly [string, number, number, number, number])[] = [
  ['xiang', 122, -104, -U, 6], ['xiang', 123, -116, -U, 6], ['xiang', 100, -112, U, 6], ['tang', 120, -132, -U, 8], ['konehuone', 84, -136.2, H, 8],
  ['dian', -101, 101, U, 7], ['xiang', -122, 104, U, 6], ['tang', -99, 131, H, 8],
  ['paahalli', -62, 160, H, 0], ['xiang', -82.5, 151, U, 0], ['xiang', -41.5, 151, -U, 0], ['pagodi', -62, 195.5, 0, 0], ['xiang', -80.5, 196, U, 0], ['dian', -62, 217, H, 0],
];
/** Fields of sorghum in the new valleys: middle, half length and width, turn. */
export const BIG_FIELDS: readonly (readonly [number, number, number, number, number])[] = [[34, -116, 9, 5.5, 0.35], [140, -108, 9, 6, -0.2], [84, -118, 7, 5, 0.1], [-134, 108, 9, 6, -0.2], [-30, 108, 8, 5, 0.3], [-24, 134, 7, 5, -0.4]];
export const inBigField = (x: number, z: number, more = 0): P2 | null => { for (const [a, b, l, w, t] of BIG_FIELDS) { const X = x - a, Z = z - b, u = X * Math.cos(t) - Z * Math.sin(t), v = X * Math.sin(t) + Z * Math.cos(t); if (Math.abs(u) < l + more && Math.abs(v) < w + more) return [u, v]; } return null; };

// ------------------------------------------------------------------ the land
/** Hills of the new valleys, before anybody has built there. */
const bare = (x: number, z: number) => {
  const ax = Math.abs(x), az = Math.abs(z), up = lift(x, z), d = dWall(x, z), far = smoothstep(5, 24, d); let y = 0.5 * noise(x / 27, z / 27, 621) + 0.35 * noise(x / 11, z / 11, 622);
  /* mountains all round */ const out = Math.max(smoothstep(156, 226, ax), smoothstep(212, 276, az)); y += out * (32 + 13 * noise(x / 50, z / 50, 623));
  if (z < 0) { /* the valley of the pit lies higher towards the east */ y += 3.2 * smoothstep(60, 130, x) * smoothstep(108, 150, az) + 2.4 * noise(x / 34, z / 34, 624) * smoothstep(118, 150, az) * smoothstep(-20, 20, x); }
  else { /* the hill of the monastery: a long slope up to the south */ const e = Math.max(Math.abs(x + 64) - 34, 0), k = smoothstep(46, 4, e + 5 * noise(x / 15, z / 15, 625)); y += k * lerp(3.4, 19.5, clamp01((z - 124) / 98)) + 1.3 * noise(x / 21, z / 21, 626) * smoothstep(118, 140, z); }
  y = Math.max(y, 0) * (0.25 + 0.75 * far) + up + Math.min(y, 0) * far * 0.6; return y + (0.8 * noise(x / 13, z / 13, 627) + 0.3 * noise(x / 5, z / 5, 628)) * far * smoothstep(0, 6, up);
};
/** Where pines and oaks stand, 0 to 1. In the old part as before. */
export const grove = (x: number, z: number) => { const k = smoothstep(SEAM[0], SEAM[1], Math.abs(z)), a = k < 1 ? groveOld(x, z) : 0; if (!k) return a; const d = dWall(x, z), hill = smoothstep(1.5, 5, bare(x, z)), t = 0.5 + 0.9 * noise(x / 24, z / 24, 631) + 0.4 * noise(x / 10, z / 10, 632); const coal = z < 0 ? smoothstep(34, 48, inPit(x, z)) : 1; return lerp(a, clamp01(t) * smoothstep(11, 19, d) * hill * coal, k); };
export interface Pass { land: Land; things: Things; tracks: { marks: Mark[]; half: number }[]; /** The ground as it was before the galleries were dug. */ roof: Float32Array }
let made: Pass | null = null;
export function bigwall(): Pass {
  if (made) return made; const old = greatwall(), land = new Land(SIZE, true), r = new Rng(1938), things = new Things(land, r), tracks: Pass['tracks'] = [...old.tracks];
  land.each((x, z, i) => {
    const k = smoothstep(SEAM[0], SEAM[1], Math.abs(z)), X = Math.max(-255, Math.min(255, x)), Z = Math.max(-255, Math.min(255, z)), j = old.land.index(X, Z), a = k < 1 ? old.land.h[j] : 0, b = k > 0 ? bare(x, z) : 0; land.h[i] = lerp(a, b, k);
    if (k < 1) { if (k < 0.3) land.surf[i] = old.land.surf[j]; land.open[i] = old.land.open[j] * (k < 0.5 ? 1 : 0); land.firm[i] = old.land.firm[j] * (1 - k); }
  });
  // ---- the pit, and the level ground round it
  land.each((x, z, i) => { if (z > -120 || x < -30) return; const e = inPit(x, z); if (e > 58) return; const y = land.h[i], near = smoothstep(56, 33, e); if (e < 29) { land.h[i] = along(BENCH, e) + 0.12 * noise(x / 2.2, z / 2.2, 641); land.open[i] = 1; land.surf[i] = 9; } else { land.h[i] = lerp(y, PIT.rim + 0.25 * noise(x / 6, z / 6, 642), near); if (e < 34) land.open[i] = 1; } });
  /* the yard of the pit: level ground under the headframe, the engine house and the loading stage */ land.each((x, z, i) => { const o = Math.max(52 - x, x - 97, -160 - z, z + 131, 0); if (o > 9 || inPit(x, z) < 29) return; land.h[i] = lerp(PIT.rim + 0.12 * noise(x / 5, z / 5, 646), land.h[i], smoothstep(0, 9, o)); if (o < 2) land.open[i] = 1; });
  /* the hill with the galleries in it: spoil on rock */ land.each((x, z, i) => { const [d] = seg(x, z, MINE.spine), w = 1.5 * noise(x / 7, z / 7, 643); if (d > 24) return; const e = inPit(x, z), y = MINE.top + 0.9 * noise(x / 8, z / 8, 644), k = smoothstep(20 + w, 6.5 + w, d) * smoothstep(26, 33, e); land.h[i] = Math.max(land.h[i], lerp(land.h[i], y, k)); if (k > 0.2) land.open[i] = Math.max(land.open[i], 0.8); });
  /* spoil heaps, as high as houses */ for (const [x, z, h, a, b] of HEAPS) land.around(x, z, Math.max(a, b) + 2, (i, _d, dx, dz) => { const e = Math.hypot(dx / a, dz / b) + 0.06 * noise((x + dx) / 4, (z + dz) / 4, 645); if (e > 1.05) return; land.h[i] += h * clamp01((1 - e) * 1.32) * (1 - 0.18 * smoothstep(0.8, 1, 1 - e)); land.surf[i] = 9; land.open[i] = 1; });
  // ---- the terraces of the monastery
  for (const t of TERRACES) land.each((x, z, i) => { const e = Math.max(t.x0 - x, x - t.x1, t.z0 - z, z - t.z1); if (e > 11) return; if (e <= 0) { land.h[i] = t.y; land.firm[i] = 1; land.open[i] = 1; land.surf[i] = 6; return; } const below = land.h[i] < t.y, soft = below ? 1.2 : 5.5; land.h[i] = lerp(t.y, land.h[i], smoothstep(0, below && t === T0 ? 6 : soft, e)); if (e < 3) land.open[i] = 1; });
  // ---- houses, roads and paths
  for (const [, x, z, , q] of BIG_HOUSES) if (q) land.pad(x, z, q, 0, 0.55);
  for (const [l, y0] of [[ROAD_N, undefined], [ROAD_S, undefined]] as const) tracks.push({ marks: land.road(l.map(([x, z], k) => [x, z, l === ROAD_S && k >= l.length - 2 ? { y: T0.y } : l === ROAD_N && k === l.length - 1 ? { y: PIT.rim } : y0 === undefined ? {} : { y: y0 }]), { half: 2, grade: 0.2, soft: 3.2, clear: 1.8, surface: 6 }), half: 2.3 });
  tracks.push({ marks: land.road(SPIRAL, { half: 2.1, grade: 0.16, soft: 0.7, steep: 0.5, clear: 1, surface: 6 }), half: 2.3 }); land.road(INCLINE.map(([x, z], i) => [x, z, i < 1 ? { y: PIT.floor } : i > 2 ? { y: PIT.rim } : {}]), { half: 1.5, grade: 0.56, soft: 0.6, steep: 0.5, clear: 1, surface: 6 });
  for (const l of BIG_PATHS) land.road(l.map(([x, z]) => [x, z]), { half: 0.95, grade: 0.46, soft: 2.4, clear: 1.4, surface: 6 }); land.road(TRAM.map(([x, z], i) => [x, z, i ? {} : { y: PIT.rim }]), { half: 0.8, grade: 0.12, soft: 3, clear: 1.2, surface: 6 });
  for (const f of FLIGHTS) { const dx = f.bx - f.ax, dz = f.bz - f.az, L = Math.hypot(dx, dz); land.around((f.ax + f.bx) / 2, (f.az + f.bz) / 2, L / 2 + f.half + 3, (i, _d, ox, oz) => { const X = (f.ax + f.bx) / 2 + ox - f.ax, Z = (f.az + f.bz) / 2 + oz - f.az, u = (X * dx + Z * dz) / L, v = Math.abs(X * dz - Z * dx) / L; if (u < -0.6 || u > L + 0.6 || v > f.half + 1.2) return; const y = lerp(f.y0, f.y1, clamp01(u / L)); if (v <= f.half + 0.2) { land.h[i] = y - 0.02; land.surf[i] = 6; land.open[i] = 1; land.firm[i] = 1; } }); }
  // ---- the broken places of the Wall: the core has slid down on both sides
  for (const q of [1, -1]) { const m = beyond(WILD.gap, 0); land.around(m.x * q, m.z * q, 24, (i, _d, ox, oz) => { const X = m.x + ox * q, Z = m.z + oz * q, u = (X - m.x) * m.dx + (Z - m.z) * m.dz, v = (X - m.x) * m.dz - (Z - m.z) * m.dx, n = noise(X / 2.6 + q * 9, Z / 2.6, 651); let y = land.h[i]; for (const e of [1, -1]) { const t = WILD.half - e * u, a = t < -0.5 ? (-0.5 - t) * 1.6 : Math.max(0, t - 0.6), b = Math.max(0, Math.abs(v) - 2.1 - 0.5 * n), h = way(WILD.gap + e * WILD.half) - 0.5 - 0.66 * Math.hypot(a, b) + 0.12 * noise(X / 1.7, Z / 1.7, 652); if (h > y) { y = h; land.surf[i] = noise(X / 2.4 + v * 0.05, Z / 2.4, 653) + 0.55 * noise(X / 0.9, Z / 0.9, 656) > 0.12 + 0.05 * (b - 4) ? 15 : noise(X / 3.4, Z / 3.4, 657) > -0.1 ? 10 : 3; } } const s = crest(WILD.gap) + 1.7 - 0.55 * Math.max(0, Math.abs(v) - 2.6) - Math.max(0, Math.abs(u) - 6) * 2; if (s > y) { y = s; land.surf[i] = noise(X / 2.4, Z / 2.4, 653) > -0.15 ? 15 : 3; } land.h[i] = y; land.open[i] = 1; }); /* level ground under the ruined tower */ const t = beyond(WILD.tower, 0); land.around(t.x * q, t.z * q, 15, (i, _d, ox, oz) => { const e = Math.max(Math.abs(ox * t.dx + oz * t.dz), Math.abs(ox * t.dz - oz * t.dx)); land.h[i] = lerp(crest(WILD.tower) + (e < WILD.room ? 0.05 : 0.2), land.h[i], smoothstep(WILD.room + 0.8, WILD.room + 4, e)); if (e < WILD.room + 2) land.open[i] = 1; }); }
  /* the ground before the two mouths of the galleries is dug away, so that they open in an upright wall */ for (const [x, z, y, ax] of [[-13.2, -176, 0.1, 0], [23.4, -134.6, 0.3, 1]] as const) land.around(x, z, 14, (i, _d, dx, dz) => { const out = ax ? dz : -dx, side = Math.abs(ax ? dx : dz); if (out < 0 || out > 13 || side > 7) return; const h = y + Math.max(0, side - 2.6) * 1.5; land.h[i] = Math.min(land.h[i], h); if (side < 2.6) { land.h[i] = Math.max(land.h[i], y - 0.3 - 0.02 * out); land.surf[i] = 6; } land.open[i] = 1; });
  // ---- cover in the open valleys: banks between the plots, boulders on the slopes
  const lines = [...ROADS, ...RAILS, ...PATHS, ...LANE.flatMap((l) => [l, turned(l)]), ...BIG_ROADS, ...BIG_PATHS, INCLINE, TRAM], free = (x: number, z: number) => { let d = 30; for (const l of lines) d = Math.min(d, seg(x, z, l)[0] - 2.4); for (const [, a, b, , s] of [...HOUSES, ...BIG_HOUSES]) d = Math.min(d, Math.hypot(a - x, b - z) - Math.max(s, 5) - 3); for (const t of TERRACES) d = Math.min(d, Math.max(t.x0 - x, x - t.x1, t.z0 - z, z - t.z1) - 4); if (z < 0) d = Math.min(d, inPit(x, z) - 33, seg(x, z, MINE.spine)[0] - 22); else d = Math.min(d, Math.max(STUPAS.x0 - x, x - STUPAS.x1, STUPAS.z0 - z, z - STUPAS.z1) - 1); return Math.min(d, dWall(x, z) - 14); };
  const late: (() => void)[] = [], q = new Rng(733), slope = (x: number, z: number) => Math.hypot(land.height(x + 2, z) - land.height(x - 2, z), land.height(x, z + 2) - land.height(x, z - 2)) / 4;
  for (const side of [-1, 1]) for (let gz = 112; gz < 222; gz += 9.5) for (let gx = -168; gx < 168; gx += 11) { const x = gx + q.range(0, 7), z = side * (gz + q.range(-2.5, 2.5)), kind = q.next(), a = q.next(), b = q.next(), c = q.next(), d = free(x, z), s = slope(x, z); if (d < 3 || inBigField(x, z, 3)) continue;
    if (s < 0.2 && kind < 0.55 && d > 5) { const yaw = (a < 0.4 ? U : 0) + 0.5 * (b - 0.5), long = Math.min(4 + 3.5 * c, d), high = 0.85 + 0.25 * b, C = Math.cos(yaw), S = Math.sin(yaw); land.around(x, z, long + 2, (i, _d, dx, dz) => { const u = Math.abs(dx * C - dz * S), v = Math.abs(dx * S + dz * C), h = high * smoothstep(1.75, 0.45, v) * smoothstep(long, long - 1.8, u); if (h > 0.02) { land.h[i] += h; land.open[i] = Math.max(land.open[i], 0.6); } }); }
    else if (s < 0.7 && kind < 0.86) late.push(() => { things.stone('rockC', x, z, 0.75 + 0.5 * a, b * 6.28); things.stone('rockA', x + 1.8 * Math.cos(c * 6.28), z + 1.8 * Math.sin(c * 6.28), 0.8 + 0.5 * b, a * 6.28); if (c > 0.5) things.stone('rockB', x - 1.4 * Math.sin(c * 6.28), z + 1.9 * Math.cos(c * 6.28), 1, c * 6.28); }); }
  // ---- what the ground is made of
  for (const [, x, z, , s] of BIG_HOUSES) if (s) land.around(x, z, s + 3, (i, d) => { if (d < s - 0.4 + 2.4 * noise(x / 3 + d, z / 3, 653)) land.surf[i] = 6; });
  land.each((x, z, i) => { if (Math.abs(z) < SEAM[0] + 5 || land.surf[i] === 6 || land.surf[i] === 15) return; const dx = land.height(x + 1, z) - land.height(x - 1, z), dz = land.height(x, z + 1) - land.height(x, z - 1), steep = Math.hypot(dx, dz) / 2, coal = z < 0 && x > -20 ? Math.min(inPit(x, z) - 31, seg(x, z, MINE.spine)[0] - 20, Math.max(Math.abs(x - 74) - 25, Math.abs(z + 146) - 13)) + 5 * noise(x / 6, z / 6, 654) + 2 * noise(x / 1.9, z / 1.9, 655) : 9; const y = land.h[i], bed = z < 0 && inPit(x, z) < 30 && ((y > -7.4 && y < -5.4) || (y > -1.6 && y < -0.2)); /* seams of coal in the walls of the pit */ land.surf[i] = (steep > 0.93 + 0.22 * noise(x / 4, z / 4, 52) ? (bed ? 9 : 4) : coal < 0 || land.surf[i] === 9 ? 9 : grove(x, z) > 0.5 + 0.16 * noise(x / 3, z / 3, 53) ? 7 : dry(x, z, land.h[i]) > 0.5 ? 10 : 5) as SurfaceId; });
  /* whoever walks here has coal on his boots */ land.each((x, z, i) => { if (z > -122 || x < -28 || land.surf[i] !== 6) return; const n = 4 * noise(x / 3, z / 3, 658), d = Math.min(inPit(x, z) - 33, seg(x, z, MINE.spine)[0] - 23, Math.max(Math.abs(x - 74) - 25, Math.abs(z + 146) - 13)); if (d + n < 0) land.surf[i] = 9; });
  // ---- under the hill with the galleries the ground gives way
  const roof = land.h.slice(); made = { land, things, tracks, roof }; land.each((x, z, i) => { const k = mineRoof(x, z); if (k > 0) { land.h[i] = Math.min(roof[i] - 0.1 - 0.9 * smoothstep(0, 1.6, k), k > 1.2 ? MINE.low(x, z) : 1e9); land.open[i] = 1; } });
  // ---- everything that stands on it
  for (const t of old.things.items) if (Math.abs(t.z) < 118) things.items.push({ ...t }); for (const s of old.things.stones) if (Math.abs(s.z) < 114) things.stones.push({ ...s }); dressBig(land, things); for (const f of late) f(); void CLAYS; return made;
}
/** Heaps of spoil: middle, height, half length and half width. */
export const HEAPS: readonly (readonly [number, number, number, number, number])[] = [[128, -196, 13, 21, 17], [20, -219, 8, 17, 10], [140, -160, 7, 12, 14]];
