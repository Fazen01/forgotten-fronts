import { Rng } from '../core/Rng';
import { clamp, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import { openEnds } from './Trench';
import { floorsOf, type Floors } from './floors';
import floors from './bocage_floors.json';
import { Land, Things, noise, type Mark } from './Land';
import { dress, pads } from './bocagedress';
import { BROOK, EDGE, HALF, HOLES, LANEWALL, ROOMS, curves, road, roadX, smooth, walls, type Crop } from './bocageplan';
export * from './bocageplan';
/** Hedge country in Normandy, July 1944: the ground and everything on it. Where the banks, lanes and doors are is decided in bocageplan.ts. The Americans come from the west, the Germans from the east. Made up after the land between Carentan and Saint-Lô, no building is a copy. */
export const SIZE = 640, N = Math.PI, S = 0, E = Math.PI / 2, W = -Math.PI / 2;
/** Floors that lie over the ground. Written by tests/bocage_floors.test.ts. */ export const decks = floorsOf(floors as Floors);
const brook = smooth(BROOK), brookZ = (x: number) => { let i = 0; while (i + 2 < brook.length && brook[i + 1][0] < x) i++; const [a, b] = [brook[i], brook[i + 1]]; return lerp(a[1], b[1], clamp((x - a[0]) / (b[0] - a[0] || 1), 0, 1)); };
/** Height of the water: the weir of the mill holds it up. */ export const WEIR = -79; export const waterY = (x: number) => lerp(-1.9, -3.0, smoothstep(WEIR - 1.5, WEIR + 1.5, x));
export const MILL = { x: -80, z: 101 } as const, KNOLL = { x: 108, z: -78 } as const, BRIDGE = { x: roadX(112), z: 112, y: 0.15 } as const;
/** The land without anything on it. */
export function lie(x: number, z: number) {
  const d = brookZ(x) - z; let y: number; if (d > -7) y = lerp(-1.5, 1.7, smoothstep(5, 48, d)) + 2.6 * smoothstep(40, 130, d); else y = -1.5 + 1.6 * smoothstep(7, 22, -d) + 3.4 * smoothstep(20, 70, -d);
  y += 1.9 * Math.exp(-((x / 52) ** 2) - (((z - 10) / 40) ** 2)); /* the crest where the ways cross */
  y += 6.2 * smoothstep(54, 22, Math.hypot((x - KNOLL.x) * 0.92, z - KNOLL.z)); /* church hill */
  y += 1.1 * smoothstep(44, 16, Math.hypot(x + 108, z + 46)); /* the farm */
  y -= 1.7 * smoothstep(1, 0.25, Math.hypot((x + 4) / 56, (z + 104) / 38)); /* the field of the glider lies like a dish */
  y += 1.8 * smoothstep(-90, -150, z) * smoothstep(20, 80, x); return y + 0.42 * noise(x / 38, z / 38, 1) + 0.16 * noise(x / 13, z / 13, 2) + 0.05 * noise(x / 3.7, z / 3.7, 3);
}
/** Where men have dug, and the ditch that lets one creep across the glider field. */
export const DITCH: [number, number][][] = [[[-57, -127], [-40, -122], [-22, -117], [-10, -112]], [[4, -98], [18, -90], [30, -86], [40, -84]]];
/** The trench that runs round the inside of the dug-in field, with a spur to the dugout in the middle. */
export const TRENCH: [number, number][][] = [[[-9, 80], [2, 78], [20, 73.5], [31, 71.5], [33.5, 80], [35, 91]], [[34, 98], [33, 110], [31, 115], [18, 119], [10, 119.6]], [[4, 119], [-9, 115.6], [-11.6, 107]], [[-12.4, 97], [-11, 88], [-9, 80]]];
export const CRATERS: [number, number, number, number][] = [
  [-34, -98, 2.6, 1.0], [-24, -128, 2.2, 0.85], [20, -120, 2.5, 0.95], [30, -106, 2.0, 0.8], [-8, -80, 2.4, 0.9], [-42, -82, 1.9, 0.75], [44, -132, 2.0, 0.8], [10, -134, 1.8, 0.7],
  [8, -40, 2.3, 0.9], [44, -34, 2.4, 0.95], [50, -4, 1.9, 0.75], [34, 2, 2.2, 0.85], [76, -24, 2.0, 0.8], [146, -80, 2.4, 0.9], [164, -92, 2.0, 0.8], [-150, 20, 2.2, 0.85], [-112, 22, 2.4, 0.9], [-98, 40, 2.0, 0.8], [-60, 30, 2.2, 0.85], [-56, 62, 1.9, 0.75], [40, 36, 2.0, 0.8], [120, 14, 2.3, 0.9], [124, 38, 1.9, 0.75], [154, 20, 2.1, 0.8], [50, 82, 2.2, 0.85], [54, 108, 1.9, 0.75], [-26, 108, 2.0, 0.8], [152, 74, 2.2, 0.85], [-150, 74, 2.0, 0.8], [-126, -118, 2.3, 0.9], [-80, -128, 2.1, 0.8], [108, -130, 2.0, 0.8],
];
/** How deep the lanes lie here, 0 to 1: they come up to the road, to the crossroads and to the camps. */
const sunk = (x: number, z: number, d: number) => smoothstep(7, 17, d) * smoothstep(12, 30, Math.hypot(x, z - 10)) * smoothstep(EDGE[0] + 38, EDGE[0] + 56, x) * smoothstep(EDGE[2] - 38, EDGE[2] - 56, x);
export interface Bocage { land: Land; things: Things; /** Which room every square metre belongs to: number in ROOMS, -1 = none. */ rooms: Int8Array; tracks: { marks: Mark[]; half: number }[] }
let made: Bocage | null = null;
const marks = (l: readonly (readonly number[])[], half: number): Mark[] => l.map(([x, z]) => ({ x, z, y: 0, w: half, b: 1, pin: false }));
export function bocage(): Bocage {
  if (made) return made; const land = new Land(SIZE, true), n = land.n, c = n * n, tide = (land.tide = new Float32Array(c).fill(DRY)), W_ = walls(); land.each((x, z, i) => { land.h[i] = lie(x, z); });
  /* the brook */ const bd = new Float32Array(c).fill(99); for (const [bx, bz] of brook) land.around(bx, bz, 14, (i, d) => { if (d < bd[i]) bd[i] = d; }); land.each((x, z, i) => { const d = bd[i] + 0.5 * noise(x / 6, z / 6, 5); if (d > 13) return; const w = waterY(x), pond = 2.6 * smoothstep(-108, -92, x) * smoothstep(-77, -80, x), half = 2.1 + pond; if (d < half + 2.6) land.h[i] = Math.min(land.h[i], lerp(w - 0.75 - 0.35 * (pond / 2.6), land.h[i], smoothstep(half - 0.6, half + 2.6, d))); if (land.h[i] < w + 0.05) land.surf[i] = 9; if (d < half + 3) tide[i] = w; });
  /* banks and hedges: how far to the nearest one, and how open it is there */ const wd = new Float32Array(c).fill(99), op = new Float32Array(c); for (const w of W_) for (let k = 0; k < w.pts.length; k++) land.around(w.pts[k][0], w.pts[k][1], 3.2, (i, d) => { if (d < wd[i]) wd[i] = d; });
  /** Height of the bank that is left in an opening. */ const LEFT = { gate: 0, gap: 0.16, breach: 0.3, stile: 0.62, window: 0.86 } as const, left = new Float32Array(c).fill(1);
  for (const [x, z, k] of HOLES) { const H = HALF[k]; land.around(x, z, H + 5, (i, d) => { op[i] = Math.max(op[i], smoothstep(H + 1.1, H + 0.1, d)); if (d < H + 1.1) left[i] = Math.min(left[i], lerp(LEFT[k], 1, smoothstep(H + 0.1, H + 1.1, d))); }); }
  /* lanes: a floor of trodden earth, steep sides, a ramp wherever a door leads out */ const ld = new Float32Array(c).fill(99), deep = new Float32Array(c), ramp = new Float32Array(c); for (const l of curves) for (const [lx, lz] of l.line) land.around(lx, lz, 9, (i, d) => { if (d < ld[i]) { ld[i] = d; deep[i] = l.deep; } });
  for (const [x, z, k] of HOLES) if (k !== 'window' && ld[land.index(x, z)] < LANEWALL + 1.4) land.around(x, z, HALF[k] + 5.5, (i, d) => { ramp[i] = Math.max(ramp[i], smoothstep(HALF[k] + 3.2, HALF[k] + 1.2, d)); });
  const rd = new Float32Array(c).fill(99); for (const [x, z] of road) land.around(x, z, 18, (i, d) => { if (d < rd[i]) rd[i] = d; });
  land.each((x, z, i) => {
    if (ld[i] > 9 && wd[i] > 3.2) return; const s = ld[i] < 9 ? sunk(x, z, rd[i]) : 0; if (ld[i] < 9 && s > 0) { const a = lerp(1.7, 0.9, ramp[i]), b = lerp(3.0, 7.2, ramp[i]); land.h[i] -= deep[i] * s * (1 - smoothstep(a, b, ld[i])); }
    if (wd[i] < 3.2) { const high = 1.12 * left[i] * (1 - smoothstep(0.55, 2.0, wd[i] + 0.12 * noise(x / 3, z / 3, 6))); if (rd[i] > 3.5) land.h[i] += high; }
  });
  /* the road: hard and slightly arched, a ditch on each side */ 
  land.each((x, z, i) => { const d = rd[i]; if (d > 10.5) return; const y0 = lie(roadX(z + 0), z), over = Math.abs(z - BRIDGE.z) < 26 ? smoothstep(26, 9, Math.abs(z - BRIDGE.z)) : 0, y = lerp(y0, Math.max(y0, BRIDGE.y), over) + 0.12, k = smoothstep(6.4, 3.4, d); if (bd[i] < 5.2 && d < 8) return; land.h[i] = lerp(land.h[i], y - 0.02 * d, k); if (over > 0 && d < 9) land.h[i] = Math.max(land.h[i], lerp(land.h[i], y - 0.2, smoothstep(9.4, 5.2, d) * over)); if (d < 3.1) land.surf[i] = 17; if (over < 0.2 && ld[i] > 5.5 && Math.hypot(x, z - 10) > 22) land.h[i] -= 0.62 * (1 - smoothstep(0.35, 1.5, Math.abs(d - 7))) * (1 - op[i]); });
  /* which room is where */ const rooms = flood(land, W_, rd, ld, bd), room = (i: number): Crop | null => (rooms[i] < 0 ? null : ROOMS[rooms[i]][3]);
  land.each((x, z, i) => { if (land.surf[i] === 17 || land.surf[i] === 9) return; const m = noise(x / 5, z / 5, 11), g = noise(x / 2.3, z / 2.3, 12); let s: SurfaceId = 5; const k = room(i), b = wd[i];
    if (ld[i] < 1.55 + 0.25 * m) s = 6; else if (ld[i] < 3.4 || b < 1.3) s = 14; else if (k === 'hay') s = 10; else if (k === 'wheat') s = b > 2.6 ? 8 : 5; else if (k === 'roots') s = b > 2.6 ? 13 : 5; else if (k === 'yard') s = 5; else if (k === 'wild') s = m > 0.35 ? 10 : 5; if (op[i] > 0.4 && b < 3 && g > -0.55) s = 6; land.surf[i] = s; });
  /* the square where the ways cross, and a worn yard and drive at the farm, the church path and the mill */ land.around(1, 10, 15, (i, d) => { if (d < 11.5 + noise(i % 640 / 7, i / 6400, 13)) land.surf[i] = 17; }); for (const [x0, z0, x1, z1, half] of [[-108, -46, -108, -8, 2.2], [-108, -46, -126, -46.5, 1.8], [-108, -46, -86, -48, 1.6], [104, -38, 104, -56, 1.5], [104, -56, 106, -72, 1.4], [-86, 82, -90, 93, 2.0], [100, 60, 98, 76, 1.8]] as const) for (let t = 0; t <= 1; t += 0.02) land.around(lerp(x0, x1, t), lerp(z0, z1, t), half + 0.8, (i, d) => { if (d < half && land.surf[i] !== 9) land.surf[i] = 6; }); land.around(-108, -46, 14, (i, d) => { if (d < 10 && noise((i % 640) / 5, i / 3200, 14) > -0.25) land.surf[i] = 6; });
  /* a hollow path that climbs the church hill out of sight, from the road to the gap in the wall of the churchyard */ land.gully([[63, -95], [70, -90], [77, -84], [84, -80]], 1.05, 0.9, 2.2);
  for (const [x, z, r, d] of CRATERS) land.crater(x, z, r, d); for (const p of DITCH) land.gully(p, 0.95, 0.7, 1.9);
  /* the trench on the inside of the dug-in field: it opens where a door leads through the bank */ const ends = openEnds(TRENCH); land.trenches(TRENCH, 1.3, (x, z) => { let k = 1; for (const p of ends) k = Math.min(k, smoothstep(0.6, 4.2, Math.hypot(x - p[0], z - p[1]))); return k; });
  pads(land); const things = new Things(land, new Rng(44)); dress(things, land); return (made = { land, things, rooms, tracks: [{ marks: marks(road, 2.4), half: 2.4 }, ...curves.map((l) => ({ marks: marks(l.line, l.half), half: l.half }))] });
}
/** Everything between the same banks is one room. */
function flood(land: Land, W_: ReturnType<typeof walls>, rd: Float32Array, ld: Float32Array, bd: Float32Array) {
  const { n } = land, o = new Int8Array(n * n).fill(-1), shut = new Uint8Array(n * n); for (const w of W_) for (let k = 0; k + 1 < w.pts.length; k++) for (const t of [0, 0.5]) land.around(lerp(w.pts[k][0], w.pts[k + 1][0], t), lerp(w.pts[k][1], w.pts[k + 1][1], t), 0.95, (i) => { shut[i] = 1; });
  land.each((x, z, i) => { if (rd[i] < 10.4 || ld[i] < 4.2 || bd[i] < 6 || x < EDGE[0] + 28 || x > EDGE[2] - 28 || z < EDGE[1] + 2 || z > EDGE[3] - 2) shut[i] = 1; });
  ROOMS.forEach(([, x, z], r) => { const q = [land.index(x, z)]; while (q.length) { const i = q.pop()!; if (shut[i] || o[i] >= 0) continue; o[i] = r; q.push(i + 1, i - 1, i + n, i - n); } }); return o;
}
