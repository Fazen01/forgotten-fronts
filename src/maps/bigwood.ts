import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import type { Post } from './honkajarvi';
import { Land, Things, noise, type Mark } from './Land';
import { deep, openEnds, snowBanks, trenchParts, type Bank } from './Trench';
import { dressWood } from './bigwooddress';
import { DAM, DOORS, LAKE, SPAN, TEETH, damAt, onDam, ruinsAt, teethAt } from './bigwoodplan';
import { damLow } from './bigwoodclay';
import { BASES as CAMPS, FLAGS as OLD, KALL, huertgen, muddy, spruce as spruceOld, wood as woodOld } from './huertgen';
import { beside, curve, even, grid, type P2 } from './shapes';
/** The Hürtgen Forest, the big map: everything of the smaller one stands where it stood, and the gorge goes on in both directions. Downstream it opens into a meadow that the concrete teeth of the Westwall cross; upstream an old dam closes it, behind which the lake has been let out, so that the village on its bottom stands in the daylight again. The plan behind it is in plans/huertgen/big.md. */
export const SIZE = 512, EDGE = [-176, -212, 176, 224] as const, BASES = CAMPS;
/** Up to here the old map is taken as it is, and from there on the new land begins. */ const SEAM = [94, 108] as const;
export const FLAGS: Post[] = [{ id: 'teeth', name: 'The Dragon’s Teeth', x: 13, z: -160.5, side: 'de', r: 14, pull: 0.4 }, ...OLD, { id: 'lake', name: 'The Drowned Village', x: -2, z: 180, side: 'none', r: 14, pull: 0.5 }];

// ------------------------------------------------------------------ the stream
/** The same stream as before, and beyond the old map: north in a wide bend through the meadow, south straight under the dam and along the bottom of the lake. */
const NORTH: P2[] = [[21.5, -118], [13, -132], [3, -146], [-3.4, -160], [-5, -174], [-1, -188], [6, -202], [11, -218], [8, -238], [2, -262]], SOUTH: P2[] = [[-20.4, 116], [-14.2, 127], [-12, 137], [-12, 155], [-14.4, 167], [-15.6, 179], [-14, 191], [-9, 203], [-6, 215], [-7, 234], [-9, 262]];
const old = KALL.filter(([, z]) => Math.abs(z) < 107); export const STREAM: P2[] = curve([...NORTH.slice().reverse(), ...old, ...SOUTH], 4), dStream = beside([STREAM], 175), dAxis = beside([LAKE.axis], 175); export const dStreamAt = dStream;
/** Where the stream runs at this height of the map. */ export const streamX = (z: number) => { let i = 1; while (i < STREAM.length - 1 && STREAM[i][1] < z) i++; const a = STREAM[i - 1], b = STREAM[i]; return lerp(a[0], b[0], clamp01((z - a[1]) / (b[1] - a[1] || 1))); };
/** Height of the water: down in the valley as before, in the lake two and a half metres higher; in the tunnel under the dam it runs down. */
const line = (z: number) => lerp(-0.05, DAM.high - 0.05, smoothstep(DAM.z - 7.4, DAM.z + 2.6, z)) + 0.35 * smoothstep(DAM.z + 6, 224, z);
export const level = (x: number, z: number) => { if (dStream(x, z) > 7.5) return DRY; const [u, v] = onDam(x, z); return v > -7.6 && v < 4 && Math.abs(u) > 2.6 ? DRY : line(z); };
export const flow = (x: number, z: number): P2 => { const a = streamX(z - 2), b = streamX(z + 2), l = Math.hypot(b - a, 4), k = Math.abs(z - DAM.z) < 12 ? 1.6 : 0.8; void x; return [(-(b - a) / l) * k, (-4 / l) * k]; };
/** 1 on the west side of the valley, -1 on the east side. */ export const west = (x: number, z: number) => (x < (z > 130 ? seg0(z) : streamX(z)) ? 1 : -1);
const seg0 = (z: number) => { const l = LAKE.axis; let i = 1; while (i < l.length - 1 && l[i][1] < z) i++; return lerp(l[i - 1][0], l[i][0], clamp01((z - l[i - 1][1]) / (l[i][1] - l[i - 1][1]))); };
/** The place on the other side of the valley, for everything both sides get: a mirror along the stream. High up on the ridges it is the middle of the map that counts. */
export const across = (x: number, z: number): P2 => { const c = z > 130 ? seg0(z) : streamX(z), k = c * (1 - smoothstep(88, 128, Math.abs(x - c))); return [2 * k - x, z]; };

// ------------------------------------------------------------------ ways
const mirror = (l: readonly P2[]): P2[] => l.map(([x, z]) => across(x, z));
/** From the end of each village street down into the meadow, and to the ends of the dam. */
const ROAD_NW: P2[] = [[-100, -66], [-105, -84], [-101, -104], [-88, -121], [-80, -141], [-86, -160], [-76, -176], [-56, -179], [-40, -171], [-22, -166], [-5, -165], [TEETH.x, TEETH.z]], ROAD_SW: P2[] = [[-104, 56], [-108, 78], [-110, 98], [-103, 116], [-90, 128], damAt(-DAM.half - 2, 0)];
const ROAD_NE: P2[] = [[104, -56], [104, -80], [102, -104], [94, -121], [86, -141], [82, -160], [68, -176], [48, -179], [31, -172], [19, -167], [TEETH.x, TEETH.z]], ROAD_SE: P2[] = [[100, 66], [98, 84], [92, 100], [83, 116], [69, 128], damAt(DAM.half + 2, 0)];
export const BIG_ROADS: P2[][] = [ROAD_NW, ROAD_NE, ROAD_SW, ROAD_SE].map((l) => curve(l));
const SHORE_W: P2[] = [damAt(-DAM.half - 2, 0), [-78, 146], [-77, 162], [-74, 180], [-69, 198], [-58, 210], [-44, 215], [-26, 215], [-8, 217]], DOWN_W: P2[] = [[-77, 162], [-62, 169], [-47, 176], [-36, 179], [-24, 179.6]];
const YARD_W: P2[] = [[-101, -104], [-114, -118], [-119, -140], [-114, -164], [-100, -184], [-80, -198], [-56, -200], [-34, -194], [-18, -184]];
export const BIG_PATHS: P2[][] = [
  /* down the stream: along both lower ledges into the meadow, and from the upper ends of the villages through the dead wood */
  [[2, -102], [-4, -116], [-16, -132], [-26, -148], [-30, -164]], [[-84, -70], [-66, -90], [-50, -110], [-41, -132], [-30, -148]], [[60, -84], [56, -102], [48, -118], [40, -136], [34, -152], [31, -170]], [[95, -60], [82, -84], [70, -106], [56, -126], [40, -136]], YARD_W, mirror(YARD_W),
  /* up the stream: along both lower ledges to the doors of the dam, beside the water to the tunnel */
  [[-60, 84], [-58, 102], [-54, 118], damAt(-DOORS.valley - 5, -9), damAt(-DOORS.valley, -6.6)], [[40, 72], [35, 88], [24, 102], [18, 118], damAt(DOORS.valley + 3, -10), damAt(DOORS.valley, -6.6)], [[-2, 102], [-9, 114], [-8, 126], [-9.6, 135]], [[-60, 84], [-46, 96], [-32, 108], [-21, 122], [-17, 133]],
  /* the lake: along its old shores, down to the village, and in at its upper end */
  SHORE_W, mirror(SHORE_W), DOWN_W, mirror(DOWN_W).slice(0, -1).concat([[4, 180]]), [[-24, 179.6], [SPAN.x, SPAN.z], [-7, 179.4], [4, 180]], [[4, 180], [3.4, 171], [-6.5, 156.5], [-8, 151]], [[2.5, 184], [2, 198], [2, 210], [-8, 217]], [damAt(-DOORS.lake, 4.6), [-52, 146], [-44, 160], [-36, 179]], [damAt(DOORS.lake, 4.6), [30, 146], [22, 158], [18, 178], [4, 180]],
];
export const dRoad = beside(BIG_ROADS, 9), dBigPath = beside(BIG_PATHS, 9);

// ------------------------------------------------------------------ the land
const gorge = (d: number) => 0.9 * smoothstep(4.2, 6.6, d) + 0.4 * smoothstep(6.6, 12, d) + 6.2 * smoothstep(13, 28, d) + 8.5 * smoothstep(37, 61, d) + 7 * smoothstep(69, 92, d);
const meadow = (d: number) => 0.9 * smoothstep(4.2, 6.6, d) + 0.5 * smoothstep(7, 18, d) + 0.7 * smoothstep(18, 40, d) + 6 * smoothstep(40, 58, d) + 14.9 * smoothstep(65, 105, d);
const lakebed = (d: number) => LAKE.bed + 12.5 * smoothstep(32, 62, d) + 0.6 * smoothstep(62, 66, d) + 6.8 * smoothstep(73, 97, d);
const bare = (x: number, z: number) => {
  const d0 = dStream(x, z), rag = 3.6 * even(x, z, 31, 1) + 1.4 * even(x, z, 13, 2), d = d0 + rag * smoothstep(8, 24, d0), wide = smoothstep(106, 130, -z); let y = lerp(gorge(d), meadow(d), wide); const [u, v] = onDam(x, z);
  if (z > 110) { const a = dAxis(x, z), e = a + 0.6 * rag * smoothstep(20, 40, a), k = smoothstep(-1.5, 2, v) * smoothstep(96, 82, Math.abs(u)); y = lerp(y, lakebed(e) + 0.22 * even(x, z, 9, 31) + 9 * smoothstep(216, 240, z) * smoothstep(5, 18, d0), k); }
  y += (0.75 * even(x, z, 15, 3) + 0.22 * even(x, z, 5.5, 4)) * smoothstep(7, 16, d0) * (z > DAM.z ? smoothstep(30, 44, dAxis(x, z)) : lerp(1, smoothstep(34, 48, d), wide)) + 1.3 * even(x, z, 40, 5) * smoothstep(80, 104, d0); y += 0.16 * even(x, z, 7, 32) * wide;
  const out = smoothstep(164, 226, Math.abs(x)); y += out * (3 + 4 * even(x, z, 44, 6)); const L = line(z), w = 3.7 + 0.8 * even(x, z, 9, 11), bed = L - 0.37 + 0.2 * even(x, z, 4, 12); if (z > DAM.z + 3) y = lerp(Math.min(y, L + 0.35), y, smoothstep(w + 1, w + 4, d0));
  return d0 < w + 2.6 ? lerp(Math.min(y, bed), y, smoothstep(w - 1.2, w + 2.4, d0)) : y;
};
export interface Gorge { tracks: { marks: Mark[]; half: number }[]; land: Land; things: Things; banks: Bank[]; /** The ground before it was dug away under the dam. */ roof: Float32Array }
/** Houses: name, x, z, where the front looks (x, z), radius of the level ground. On the ridges a farm on each side, on the shore an inn and the house of the dam keeper. */
type House = [string, number, number, number, number, number];
const HOUSES_W: House[] = [['haus_b', -127, -128, 1, -0.1, 7.5], ['scheune', -130, -150, 1, 0.1, 7.5], ['haus_a', -124, -174, 0.7, 0.7, 9.5], ['gasthaus', -92, 158, 1, 0.05, 10], ['scheune', -122, 116, 1, -0.2, 7.5], ['haus_b', -122, 138, 1, 0, 7.5]];
const TWIN: Record<string, string> = { gasthaus: 'waerterhaus' };
export const HOUSES: House[] = [...HOUSES_W, ...HOUSES_W.map(([n, x, z, a, b, k]): House => [TWIN[n] ?? n, ...across(x, z), -a, b, k])];
const both4 = (l: [number, number, number, number][]) => [...l, ...l.map(([x, z, a, b]): [number, number, number, number] => [...across(x, z), -a, b])];
/** Dugouts roofed with logs, machine gun nests: x, z, which way they look. */
export const DUGOUTS = both4([[-50, -126, 1, -0.4], [-62, -190, 1, 0.3], [-86, -106, 0.8, -0.6], [-66, 108, 1, 0.3], [-86, 184, 1, 0]]), NESTS = both4([[-44, -160, 1, 0], [-36, -186, 1, 0.4], [-70, 190, 1, -0.2], [-38, 122, 0.4, 1], [-106, -128, 1, -0.3]]);
/** Two small posts of concrete that look along the rows of teeth. */
export const POSTS: [number, number, number, number][] = [[...teethAt(-33, 12), 0.95, -0.55], [...teethAt(33, -12), -0.95, 0.55]];
/** Trenches of the Westwall and what was dug against it, one on each side of the teeth. */
const TRENCH_W: P2[][] = [[[-26, -192], [-30, -184], [-26.5, -176], [-29.5, -171.5]], [[-30.5, -160.5], [-26.5, -154], [-29, -146], [-26, -139]]], /* behind the one end of the teeth on the one side of the stream, behind the other end on the other */ TRENCHES = [TRENCH_W[0], mirror(TRENCH_W[1])]; export const dTrench = beside(TRENCHES, 9);
/** Shell holes: x, z, radius, depth. In the meadow and in the dead wood round it they lie close together. */
export const HOLES: [number, number, number, number][] = (() => { const o: [number, number, number, number][] = [], r = new Rng(1144), far = (x: number, z: number, q: number) => o.every(([a, b, c]) => Math.hypot(a - x, b - z) > c + q + 1.5) && dRoad(x, z) > q + 3 && dBigPath(x, z) > q + 1.6 && dTrench(x, z) > q + 3.4 && dStream(x, z) > q + 7 && [...HOUSES, ...DUGOUTS, ...NESTS, ...POSTS].every(([, a, b, c], i, l) => { const h = l[i] as readonly (string | number)[], X = typeof h[0] === 'string' ? (a as number) : (h[0] as number), Z = typeof h[0] === 'string' ? (b as number) : (h[1] as number); void c; return Math.hypot(X - x, Z - z) > q + (typeof h[0] === 'string' ? 11 : 4.5); }) && !onTeeth(x, z, q + 1); for (let i = 0; i < 900 && o.length < 92; i++) { const z = r.range(-206, -112), x = streamX(z) + r.range(-96, 96), q = r.range(1.7, 3.2); if (far(x, z, q)) o.push([x, z, q, 0.38 * q]); } const n = o.length; for (let i = 0; i < 500 && o.length < n + 18; i++) { const z = r.range(108, 128), x = streamX(z) + r.range(-80, 80), q = r.range(1.8, 2.8); if (far(x, z, q)) o.push([x, z, q, 0.36 * q]); } for (let i = 0; i < 500 && o.length < n + 30; i++) { const z = r.range(152, 212), x = seg0(z) + r.range(-34, 34), q = r.range(1.6, 2.4); if (far(x, z, q) && ruinsAt(x, z) > q + 2.5) o.push([x, z, q, 0.34 * q]); } return o; })();
export function onTeeth(x: number, z: number, more = 0) { const a = x - TEETH.x, b = z - TEETH.z, t = a * TEETH.dx + b * TEETH.dz, v = -a * TEETH.dz + b * TEETH.dx; return Math.abs(t) < TEETH.half + more && Math.abs(v) < 5.4 + more; }
let made: Gorge | null = null;
export function bigwood(): Gorge {
  if (made) return made; const small = huertgen(), land = new Land(SIZE, true), r = new Rng(1945), things = new Things(land, r), F = Things.face, T = things.add.bind(things), tracks: Gorge['tracks'] = [...small.tracks];
  land.each((x, z, i) => { const k = smoothstep(SEAM[0], SEAM[1], Math.abs(z)); land.h[i] = k < 1 ? lerp(small.land.h[i], bare(x, z), k) : bare(x, z); if (k < 1) { land.surf[i] = small.land.surf[i]; land.open[i] = small.land.open[i] * (k < 0.5 ? 1 : 0); land.firm[i] = small.land.firm[i] * (1 - k); } });
  // ---- under the dam the ground gives way; before that the roads learn how high it is
  const before = land.h.slice();
  const road = (l: readonly P2[], half: number, grade: number, a?: number, b?: number, steep?: number) => land.road(l.map(([x, z], i) => [x, z, i === 0 && a !== undefined ? { y: a } : i === l.length - 1 && b !== undefined ? { y: b } : {}]), { half, grade, soft: 3.4, clear: 1.8, surface: 6, steep });
  tracks.push({ marks: road(ROAD_NW, 1.9, 0.21), half: 2.3 }, { marks: road(ROAD_NE, 1.9, 0.21), half: 2.3 }, { marks: road(ROAD_SW, 1.9, 0.2, undefined, DAM.crest), half: 2.3 }, { marks: road(ROAD_SE, 1.9, 0.2, undefined, DAM.crest), half: 2.3 });
  /* where a way crosses the stream it goes down to it and through it */ const ford = () => land.each((x, z, i) => { if (Math.abs(z) < SEAM[1]) return; const d = dStream(x, z); if (d < 7.5) land.h[i] = lerp(before[i], land.h[i], smoothstep(4, 7.5, d)); });
  const E = DAM.hall - 0.06, pin = (l: P2[]) => { const f = (p: P2) => { const [u, v] = onDam(...p); return Math.abs(Math.abs(u) - DAM.half - 2) < 1 && Math.abs(v) < 1 ? DAM.crest : (Math.abs(Math.abs(u) - DOORS.valley) < 0.6 && Math.abs(v + 6.6) < 0.5) || (Math.abs(Math.abs(u) - DOORS.lake) < 0.6 && Math.abs(v - 4.6) < 0.5) ? E : undefined; }; return [f(l[0]), f(l[l.length - 1])] as const; };
  for (const l of BIG_PATHS) { const [a, b] = pin(l); road(l, 1.05, 0.36, a, b); }
  ford(); for (const [, x, z, , , k] of HOUSES) land.pad(x, z, k, 0, 0.6); for (const [x, z] of NESTS) land.pad(x, z, 2.4, 0, 0.7); for (const [x, z] of DUGOUTS) land.pad(x, z, 2.7, -0.85, 0.55); for (const [x, z] of POSTS) land.pad(x, z, 3.2, -0.5, 0.7); for (const h of HOLES) land.crater(...h);
  /* before the doors of the dam there is a level step */ for (const q of [1, -1]) for (const [u, v0, v1] of [[DOORS.valley * q, -9.4, -3], [DOORS.lake * q, 1.4, 7]] as const) land.each((x, z, i) => { if (z < 110 || z > 165) return; const [a, v] = onDam(x, z); if (Math.abs(a - u) < 2.6 && v > v0 && v < v1) land.h[i] = E; else if (Math.abs(a - u) < 5 && v > v0 - 2 && v < v1 + 2) land.h[i] = lerp(E, land.h[i], smoothstep(2.6, 5, Math.max(Math.abs(a - u), v0 - v + 2.6, v - v1 + 2.6))); });
  // ---- trenches
  const ends = openEnds(TRENCHES), top = land.trenches(TRENCHES, 1.5, (x, z) => deep(ends, x, z)), over = (x: number, z: number) => land.height(x, z, top);
  // ---- what the ground is made of
  land.each((x, z, i) => {
    if (Math.abs(z) + 6 * noise(x / 9, z / 9, 46) < SEAM[0] + 6 || (land.surf[i] === 3 && Math.abs(z) > SEAM[1])) return; const d = dStream(x, z), y = land.h[i], n = noise(x / 6, z / 6, 11), m = noise(x / 3.1, z / 3.1, 12), dx = land.height(x + 1, z) - land.height(x - 1, z), dz = land.height(x, z + 1) - land.height(x, z - 1), steep = Math.hypot(dx, dz) / 2; let s: SurfaceId = 5; const w = wood(x, z), inLake = z > 130 && onDam(x, z)[1] > 1 && y < LAKE.shore - 0.6 + 0.5 * n && dAxis(x, z) < 68;
    if (d < 9 && y < line(z) + 0.36 + 0.2 * n) s = 9; else if (dRoad(x, z) < 2.1 + 0.4 * m || dBigPath(x, z) < (inLake ? 0.5 : 0.95) + 0.4 * m || churned(x, z) > 0.46 + 0.16 * m + 0.14 * n) s = 6; else if (inLake) s = 18; else if (steep > 0.95) s = 3; else if (w > 0.25) { const k = spruce(x, z) + 0.16 * n; s = k < 0.5 ? 14 : 7; if (noise(x / 7, z / 7, 15) > (k < 0.5 ? 0.42 : 0.24)) s = 10; } land.surf[i] = s;
  });
  const roof = land.h.slice(); made = { tracks, land, things, banks: [], roof };
  land.each((x, z, i) => { if (z < 115 || z > 160) return; const y = damLow(x, z, land.h[i]); if (y < land.h[i]) { land.h[i] = y; land.open[i] = 1; land.surf[i] = 3; } });
  // ---- everything that stands on it
  for (const t of small.things.items) if (Math.abs(t.z) < 97) things.items.push({ ...t }); for (const s of small.things.stones) if (Math.abs(s.z) < 97) things.stones.push({ ...s });
  for (const [n, x, z, a, b] of HOUSES) T(n, x, z, F(a, b)); for (const [x, z, a, b] of DUGOUTS) T('unterstand', x, z, F(a, b)); for (const [x, z, a, b] of NESTS) T('nest', x, z, F(a, b)); for (const [x, z, a, b] of POSTS) T('mgstand', x, z, F(a, b));
  for (const p of trenchParts(TRENCHES)) { T(p.n, p.x, p.z, p.yaw, p.n === 'duckboard' ? {} : { h: top }); if (p.n === 'duckboard') things.items[things.items.length - 1].y += 0.04; } made.banks.push(...small.banks, ...snowBanks(TRENCHES, over, (x, z) => land.height(x, z), noise));
  dressWood(land, things); return made;
}
/** Where so many boots and wheels have gone that nothing but mud is left. 0 to 1. */
const churned = (x: number, z: number) => { let v = 0; const at = (cx: number, cz: number, r: number) => { v = Math.max(v, 1 - Math.hypot(x - cx, z - cz) / (2 * r)); }; at(TEETH.x, TEETH.z, 9); at(-2, 180, 6); for (const [, hx, hz, a, b, k] of HOUSES) { const l = Math.hypot(a, b), d = k * 0.72 + 1.4; at(hx + (a / l) * d, hz + (b / l) * d, 3.4); } const [u, w] = onDam(x, z); if (Math.abs(w) < 8) v = Math.max(v, 1 - Math.hypot(Math.max(0, DAM.half - Math.abs(u)), Math.abs(Math.abs(u) - DAM.half - 3)) / 14); return v; };
/** What the ground looks like where men and wheels have been: 0 to 1 deep, four times a metre. */
export function mud() {
  const o = muddy(), { land, tracks } = bigwood(), k = 4, q = land.ruts(tracks.slice(huertgen().tracks.length), k), S = SIZE / 2, n = q.n, data = o.data.slice(); for (let j = 0; j < n; j++) { const z = (j + 0.5) / k - S; if (Math.abs(z) > SEAM[0]) data.fill(0, j * n, (j + 1) * n); } for (let i = 0; i < data.length; i++) if (q.data[i] > data[i]) data[i] = q.data[i];
  for (let b = 0; b < land.n - 1; b++) { const z0 = b - S; if (Math.abs(z0) < SEAM[0]) continue; for (let a = 0; a < land.n - 1; a++) { if (land.surf[b * land.n + a] !== 6) continue; const x0 = a - S; for (let j = 0; j < k; j++) for (let i = 0; i < k; i++) { const x = x0 + (i + 0.5) / k - 0.5, z = z0 + (j + 0.5) / k - 0.5, p = Math.round((z + S) * k - 0.5) * n + Math.round((x + S) * k - 0.5); if (p < 0 || p >= data.length) continue; const v = 0.34 + 0.16 * noise(x / 1.3, z / 1.3, 91) + 0.16 * noise(x / 0.5, z / 0.5, 92) + 0.12 * Math.min(1, churned(x, z) * 2); data[p] = Math.max(data[p], Math.round(255 * clamp01(v))); } } } return { n, data };
}

// ------------------------------------------------------------------ the forest
/** Groves on the ridges between the farms: middle, half length and width. */
const GROVES: readonly (readonly [number, number, number, number])[] = [[-150, -102, 20, 9], [-156, -138, 14, 18], [-148, -190, 24, 15], [-104, -206, 22, 10], [-150, 102, 18, 10], [-150, 150, 18, 20], [-126, 172, 15, 16], [-150, 206, 26, 16]];
const wood_ = (x: number, z: number) => {
  const d = dStream(x, z); if (d < 6.5) return 0; const rag = 5 * even(x, z, 14, 21) + 2.4 * even(x, z, 6, 22), wide = smoothstep(106, 130, -z); let w = smoothstep(92, 82, d + rag) * smoothstep(6.5, 11, d); w = lerp(w, smoothstep(47, 55, d + 0.6 * rag) * smoothstep(105, 94, d + rag), wide);
  const [u, v] = onDam(x, z); if (z > 110) { const a = dAxis(x, z), k = smoothstep(-6, 0, v); w = lerp(w, smoothstep(70, 77, a + 0.4 * rag) * smoothstep(100, 90, a + rag), k); if (Math.abs(u) < DAM.half + 10) w *= smoothstep(8, 13, Math.abs(v + 2)); }
  w = Math.max(w, smoothstep(196, 206, -z + 0.6 * rag) * smoothstep(8, 13, d), smoothstep(212, 220, z + 0.4 * rag) * smoothstep(8, 13, d), smoothstep(158, 174, Math.abs(x) + rag)); for (const [gx, gz, a, b] of GROVES) for (const X of [x, -x]) w = Math.max(w, smoothstep(1.15, 0.8, Math.hypot((X - gx) / a, (z - gz) / b) + 0.03 * rag)); return w;
};
const woodNew = grid(wood_); export const wood = (x: number, z: number) => { const k = smoothstep(84, 98, Math.abs(z) + 5 * even(x, z, 15, 44)); return k <= 0 ? woodOld(x, z) : k >= 1 ? woodNew(x, z) : lerp(woodOld(x, z), woodNew(x, z), k); };
/** 1 = black spruce, 0 = golden beech. Round the lake it is mostly spruce, round the meadow mostly beech. */
export const spruce = (x: number, z: number) => { const k = smoothstep(84, 110, Math.abs(z)), n = z > 0 ? smoothstep(-0.55, 0.1, even(x, z, 26, 41)) : smoothstep(0.05, 0.5, even(x, z, 24, 42)); return k <= 0 ? spruceOld(x, z) : lerp(spruceOld(x, z), n, k); };
/** The dead wood: how much of the forest the shells have cut down there, 0 to 1. */
export const dead = (x: number, z: number) => smoothstep(110, 128, 7 * noise(x / 14, z / 14, 45) - z) * smoothstep(38, 46, dStream(x, z)) * (0.55 + 0.45 * smoothstep(-0.25, 0.25, noise(x / 19, z / 19, 43))) * smoothstep(118, 100, dStream(x, z));
