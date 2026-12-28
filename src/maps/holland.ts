import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import { Land, Things, noise, type Pt } from './Land';
import { dress } from './hollanddress';
import { dig, dyke, far, mid, moat, ramp, wild } from './hollandland';
import { BASES, CHURCH, FARM, HARBOUR, KILN, LOCK, MOAT, NORTH, PIT, SIZE, TOWN, TOWNS, WATER, WHARF, house, lots, shore, street } from './hollandplan';
import { beside, curve, type P2 } from './shapes';
/** Veerdam, a small Dutch town behind the river dyke, September 1944: canal, lift bridge, weigh house, windmill, an orchard with hay barracks, a brickworks on the river. The plan behind it is in plans/holland. */
export * from './hollandplan';
export { dyke, mid, moat, far as beyond };
const way = (p: P2[]) => curve(p, 6), up = (x: number): P2 => [x, mid(x)];
export const TRACKS = {
  /* the road through the whole map: field, moat, main street, lift bridge, fields */ west: way([[-238, 26], [-222, 14], [-200, 9], [-176, 2], [-150, -1], [-132, 0], [-123.2, 0]]), main: way([[-112, 0], [-60, 0], [-8, 0]]), main2: way([[8, 0], [40, 0], [62, 0]]), east: way([[62, 0], [84, 2], [106, 3], [134, 4], [166, 11], [200, 18], [224, 24], [240, 26]]),
  /* the dyke */ dyke: way([[-256, mid(-256)], up(-228), up(-200), up(-175), up(-150), up(-125), up(-100), up(-75), up(-50), up(-25), up(0), up(25), up(50), up(75), up(100), up(125), up(150), up(175), up(200), up(225), [256, mid(256)]]),
  mill: way([[-138, -1], [-136, 16], [-131, 36], [-126, 52], up(-120)]), camp: way([[-238, 26], [-237, 44], [-231, 58], up(-220)]), north: way([[-176, 2], [-180, -24], [-178, -50], [-166, -74], [-146, -86], [-123.2, -88]]), square: way([[-112, -88], [-98, -88]]), arch: way([[-48, -88], [-8, -88]]), arch2: way([[8, -88], [60, -88]]),
  kerk: way([[-62, -4], [-62, -42]]), alley: way([[-48, -42], [-12, -42]]), quayW: way([[-11, -120], [-11.4, 0], [-11.5, 48]]), quayE: way([[11, -120], [11.4, -4], [11.4, 14], [20, 17.6], [35, 18.4], [35.4, 46], [14, 50]]), under: way([[-61, 5], [-61, 50]]), low: way([[-104, 50], [-61, 50], [-14, 50]]),
  farm: way([[106, 3], [105, -20], [104, -40], [104, -58], [106, -70]]), back: way([[60, -88], [78, -83], [92, -74], [106, -70]]), farm2: way([[106, -70], [126, -62], [150, -60], [182, -58], [210, -38], [226, -6], [234, 20]]),
  works: way([[134, 4], [131, 22], [126, 40], up(120)]), works2: way([up(120), [114, 74], [109, 84]]), east2: way([[200, 18], [207, 34], [212, 48], up(214)]), east3: way([up(214), [214, 72], [208, 84]]),
  rampW: way([[-11.5, 48], [-12, 60], [-14, 73]]), rampE: way([[11.5, 49], [12, 60], [14, 73]]), rampM: way([[-61, 50], [-68, 60], up(-82)]),
} as const;
/** Trodden paths, not roads: along the river below the dyke. */
export const PATHS = { shoreW: way([up(-228), [-214, 84], [-184, 90], [-150, 92], [-110, 98], [-70, 103], [-34, 103], [-12, 101]]), shoreE: way([[12, 101], [40, 101], [70, 97], [94, 91], [109, 88]]), wood: way([[-222, 14], [-214, -30], [-206, -74], [-180, -112], [-140, -118], [-123, -88]]) } as const;
export const onWay = beside([...Object.values(TRACKS)], 12), onPath = beside(Object.values(PATHS), 12);
/** Fields: x0, z0, x1, z1. */
type Rect = readonly [number, number, number, number]; const within = (l: readonly Rect[], x: number, z: number) => { let d = -99; for (const [a, b, c, e] of l) d = Math.max(d, Math.min(x - a, c - x, z - b, e - z)); return d; };
const BEET: readonly Rect[] = [[88, 9, 119, 34], [175, -112, 205, -72], [-157, -53, -130, -25], [-256, -94, -200, -64]], STUBBLE: readonly Rect[] = [[139, -15, 205, 1], [112, -52, 166, -22], [-192, -54, -164, -25], [174, -52, 205, -22], [-256, -54, -230, -25]], ORCHARD: readonly Rect[] = [[66, -64, 97, -22]];
export const beets = (x: number, z: number) => within(BEET, x, z), stubble = (x: number, z: number) => within(STUBBLE, x, z), orchard = (x: number, z: number) => within(ORCHARD, x, z);
/** The yard of the brickworks: red dust everywhere. */
export const yard = (x: number, z: number) => Math.min(x - 97, 211 - x, z - mid(x) - 8.5, 121 - z);
const S_ = { mud: 3, cobble: 4, grass: 5, road: 6, field: 7, bed: 9, dry: 10, grit: 15 } as const;
function paint(land: Land) {
  const { surf } = land; land.each((x, z, i) => {
    const n = noise(x / 9, z / 9, 1221), n2 = noise(x / 27, z / 27, 1222), w = onWay(x, z), p = onPath(x, z), h = land.h[i], d = dyke(x, z), s = shore(x) - z; let k: number = S_.grass;
    if (n2 * 0.7 + 0.5 * n > 0.44 || (Math.abs(d) > 2 && Math.abs(d) < 12 && n + 0.5 * n2 > 0.36)) k = S_.dry; if (beets(x, z) > -0.5) k = S_.field; if (stubble(x, z) > 0.4 * n) k = S_.dry; if (Math.hypot(x - FARM.x + 3, z - FARM.z - 20) < 11 + 2.5 * n) k = S_.field;
    const t = Math.min(x - TOWNS[0], TOWNS[2] - x, z - TOWNS[1], mid(x) - 13 - z); if (t > 0) { const [q, bricks] = street(x, z), g = house(x, z); if (n + n2 * 0.4 > 0.02) k = S_.field; else k = S_.grass; if (q < 0.5 + 0.2 * n) k = bricks ? S_.road : S_.cobble; else if (g < 1.5 + n) k = S_.cobble; if (Math.hypot(x - CHURCH.x, (z - CHURCH.z) * 1.6) < 25 && q > 0.5) k = S_.grass; }
    { const y = yard(x, z); if (y > 1.5 * n) k = n2 + 0.5 * n > 0.34 ? S_.mud : S_.grit; /* a lane of cobbles from the ramp round the kiln to the wharf */ if (y > 0 && (Math.abs(z - 104) < 1.7 + 0.3 * n && x > 112 && x < 176 || Math.abs(x - 116.4) < 1.7 + 0.3 * n && z > 74 && z < 105 || Math.abs(x - 135) < 1.8 && z > 103)) k = S_.cobble; if (Math.hypot(x - PIT.x, z - PIT.z) < PIT.r + 2 + 1.5 * n && d > 8) k = S_.mud; if (x > 98 && x < 160 && z > 111 && z < 120.5) k = x > 120.4 && x < 151.6 ? S_.cobble : z > 113 || k !== S_.cobble ? S_.grass : k; }
    if (d > 5 && s < 7 + 2 * n && !(x > 118 && x < 153)) k = s < 3 + 1.5 * n ? S_.bed : S_.mud; if (h < WATER + 0.12) k = S_.mud; const m = moat(x, z); if (m > 3 && m < 4.6 + n) k = S_.mud; if (z < -138 + 4 * n && h < -0.1) k = S_.mud;
    if (w < 1.9 + 0.25 * n && (t < 0 || Math.abs(d) < 14) && !(Math.abs(x) < 4 && z > 40)) k = S_.road; if (p < 0.8 + 0.4 * n && k === S_.grass) k = S_.field; surf[i] = k as SurfaceId;
  });
}
/** Where wheels have kept the bricks clean: all streets in the town, two tracks' worth on the roads outside. Elsewhere grass grows between them. */
export const worn = () => { const { land } = holland(); return { n: land.n, data: Uint8Array.from(land.surf, (s, i) => { if (s !== S_.road) return 0; const x = (i % land.n) - SIZE / 2, z = Math.floor(i / land.n) - SIZE / 2; return x > TOWNS[0] && x < TOWNS[2] && z > TOWNS[1] && z < 56 ? 230 : Math.round(60 + 50 * noise(x / 6, z / 6, 1229)); }) }; };
export interface Holland { land: Land; things: Things }
let made: Holland | null = null;
export function holland(): Holland {
  if (made) return made; const land = new Land(SIZE, true), rng = new Rng(1744), things = new Things(land, rng, true), tide = (land.tide = new Float32Array(land.n * land.n).fill(DRY)); land.each((x, z, i) => { land.h[i] = wild(x, z); });
  for (const [x, z, r] of [[BASES.us.x, BASES.us.z, 11], [BASES.de.x, BASES.de.z, 11], [FARM.x, FARM.z, 17], [FARM.x + 24, FARM.z + 14, 7], [92, -8, 5.5], [121, 14.6, 5.5], [176, 6, 8.5], [-206, 2.4, 5.5]] as const) land.pad(x, z, r, 0.12, 0.5);
  for (const k of ['west', 'east', 'mill', 'camp', 'north', 'farm', 'back', 'farm2', 'works', 'works2', 'east2', 'east3', 'rampW', 'rampE', 'rampM'] as const) { const l: Pt[] = TRACKS[k].filter((_, i, a) => i % 6 === 0 || i === a.length - 1).map(([x, z]) => (x === -123.2 ? [x, z, { y: 0.9 }] : [x, z])); land.road(l, { half: 1.9, soft: 2.4, grade: k.startsWith('ramp') ? 0.27 : 0.21, clear: 1.4 }); }
  land.each((x, z, i) => { land.h[i] += ramp(x, z); if (z > 111 && x >= 121 && x <= 151 && z < 140) land.h[i] = z <= 119 ? WHARF : Math.min(land.h[i], -1.75); else if (z > 104 && z < 119 && x > 112 && x < 160) { const t = smoothstep(112, 119, x) * smoothstep(160, 153, x) * smoothstep(119, 116, z); land.h[i] += (Math.max(land.h[i], WHARF) - land.h[i]) * t; } });
  /* the lift bridge has solid heads: the quays stay level under them */ land.each((x, z, i) => { land.h[i] = dig(x, z, land.h[i], onWay(x, z)); }); { const { x0, x1, z1 } = HARBOUR, c = (x0 + x1) / 2; for (let x = c - 3; x <= c + 3; x++) land.h[land.index(x, z1 + 1)] = -1.55; }
  /* water wherever the ground lies low, and a little beyond its edge */ { const n = land.n, low = (i: number) => land.h[i] < WATER + 0.06; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) if (low(j * n + i)) for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const u = i + a, v = j + b; if (u >= 0 && v >= 0 && u < n && v < n) tide[v * n + u] = WATER; } }
  paint(land); made = { land, things }; dress(made, rng); return made;
}
void smoothstep; void KILN; void LOCK; void MOAT; void NORTH; void TOWN; void lots;
