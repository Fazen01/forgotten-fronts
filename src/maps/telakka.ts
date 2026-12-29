import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import type { Post } from './honkajarvi';
import { Land, Things, noise, type Mark } from './Land';
import { floorsOf, type Floors } from './floors';
import floors from './telakka_floors.json';
import { DOCKS, EDGE, SIZE, WEST, Y, abs, bare, dock, hollow, hypot, inland, max, min } from './telakkaplan';
import { banks, beside, curve, rings, type P2 } from './shapes';
/** Dockyard Island, Gulf of Finland, September 1944: the land and everything that stands on it. Shape of the island and measures of the docks are in telakkaplan.ts, the thoughts behind it in plans/telakka/plan.md. */
export { EDGE, SIZE };
const H = Math.PI / 2;
export const BASES = { fi: { x: 10, z: -170, yaw: Math.PI }, de: { x: -10, z: 178, yaw: 0 } } as const;
/** Three rows of two flags, and between the rows one flag down in each of the two outer docks. */
export const FLAGS: Post[] = [
  { id: 'harbour', name: 'The Fishing Village', x: -70, z: -112, side: 'fi', pull: 0.35 }, { id: 'tower', name: 'The Old Tower', x: 97, z: -106, side: 'none' },
  { id: 'ship', name: 'The Ship', x: -8, z: 0, side: 'none', y: 4.4, low: -4, high: 14, r: 17 }, { id: 'works', name: 'The Engine Works', x: 74, z: 2, side: 'none', high: 8, r: 15 },
  { id: 'sub', name: 'The Submarine', x: -20.4, z: -47.4, side: 'none', y: Y.floor, low: -7.5, high: 1.7, r: 15 }, { id: 'barge', name: 'The Barges', x: -29.4, z: 56.6, side: 'none', y: 0.6, low: -1.4, high: 1.9, r: 14 },
  { id: 'light', name: 'The Lighthouse', x: -84, z: 112, side: 'none' }, { id: 'yard', name: 'The Boatyard', x: 76, z: 110, side: 'de', pull: 0.2 },
];
// ------------------------------------------------------------------ ways on the ground
export const ROADS: P2[][] = [
  /* from camp to camp past the heads of the docks */ [[10, -174], [14, -150], [18, -132], [28, -118], [44, -102], [49, -84], [49, -60], [49, -20], [49, 20], [49, 60], [48, 84], [38, 100], [38, 118], [22, 142], [0, 152], [-10, 174]],
  /* to the village and out onto the quays */ [[14, -150], [-14, -146], [-38, -132], [-54, -120], [-62, -104], [-66, -88], [-72, -72]], /* to the lighthouse */ [[0, 152], [-26, 132], [-52, 122], [-62, 104], [-66, 88], [-72, 72]],
  /* up to the tower */ [[28, -118], [50, -122], [68, -116], [82, -107]], /* to the boatyard */ [[38, 118], [54, 122], [74, 118]],
];
export const PATHS: P2[][] = [
  /* along the ridge */ [[97, -92], [112, -74], [120, -50], [124, -20], [126, 10], [122, 36], [112, 58], [98, 78], [86, 98]], /* down from the ridge to the works, twice */ [[122, -30], [110, -28], [102, -30], [92, -30], [74, -30], [50, -32]], [[124, 28], [112, 32], [103, 32], [92, 34], [74, 34], [50, 34]],
  /* behind the northern dock and the southern one */ [[49, -84], [26, -80], [-6, -80], [-40, -78], [-66, -80]], [[48, 84], [26, 80], [-6, 80], [-40, 78], [-66, 80]],
  /* through the woods */ [[-38, -132], [-26, -108], [-20, -92], [-18, -80]], [[50, -122], [54, -138], [40, -150], [14, -150]], [[-26, 132], [-20, 108], [-14, 94], [-14, 80]], [[-52, 122], [-56, 140], [-40, 160], [-10, 174]], [[86, 98], [72, 82], [52, 76]], [[82, -107], [72, -88], [60, -76], [50, -70]],
];
export const dRoad = beside(ROADS.map((l) => curve(l)), 14), dPath = beside(PATHS.map((l) => curve(l)), 14);
/** Banks of earth in front of both camps, so that nobody can be shot at from far away while he is still getting up. */
const SHELTER = banks([...rings(BASES.fi, BASES.de, [[24, -66, -6], [24, 30, 100], [34, -4, 46], [38, -60, -13]]), ...rings(BASES.de, BASES.fi, [[29, -84, -50], [24, -40, -4], [24, 30, 78], [33, -14, 40]])], 3, 5.5, dRoad, dPath);
// ------------------------------------------------------------------ houses: name, x, z, where the front looks, radius of the level ground
type House = [string, number, number, number, number, number];
export const HOUSES: House[] = [
  /* the village round its small harbour */ ['pirtti', -58, -128, -0.6, 1, 9], ['torppa', -78, -128, 0.2, 1, 6], ['talo', -48, -108, -1, -0.1, 9], ['aitta', -88, -119, 0.9, 0.4, 5], ['pirtti', -78, -94, 0.4, -1, 9], ['savusauna', -92, -128, 0.3, 1, 5], ['kauppa', -56, -92, -1, -0.2, 8], ['lato', -40, -120, 0.2, 1, 5],
  /* along the northern dock */ ['paja', -30, -84, 0, 1, 5], ['woodshed', 6, -86, 0, 1, 4],
  /* the lighthouse and its keeper */ ['torppa', -70, 121, -1, -0.3, 6], ['aitta', -64, 109, -1, 0.2, 5], ['sauna', -101, 126, 1, -0.4, 4], ['paja', 30, 84, 0, -1, 5], ['woodshed', -6, 86, 0, -1, 4],
  /* the boatyard */ ['sawmill', 62, 100, 0.2, 1, 9], ['makasiini', 88, 126, -0.3, -1, 9], ['pirtti', 58, 132, 0.4, -1, 9], ['torppa', 42, 134, 1, -0.2, 6], ['lato', 96, 92, -0.8, 1, 5], ['aitta', 78, 140, -0.2, -1, 5],
  /* the farm between camp and tower, and the one across the island */ ['cabin', 66, -138, -0.6, 1, 6], ['torppa', -66, 146, 0.6, -1, 6],
];
/** The engine works: four bays of a steel hall beside the heads of the docks. */
export const WORKS = { x: 74, z: 2, bays: 4 } as const;
/** Things: name, x, z, turn, height of the floor (none = ground). */
export const BITS: [string, number, number, number, number?][] = [
  /* the northern quay */ ['tk_tapuli_a', -60, -69.4, 0], ['tk_tapuli_b', -44, -68.4, 0], ['lasti1', -26, -68, 0.3], ['tk_tapuli_a', -12, -69.4, 0], ['romu', 7, -69.4, 0.4], ['lasti3', -70, -67, 1.2], ['drums', -36, -72, 0.3], ['nosturi', -52, -65.4, Math.PI], ['nosturi', 0, -65.4, Math.PI],
  /* between the northern and the middle dock */ ['makasiini', -8, -28, 0], ['umpivaunu', -28, -31, 0], ['avovaunu', -62, -24, 0], ['tk_tapuli_b', -73, -33, 0], ['tk_tapuli_a', -66, -29.4, 0], ['tk_tapuli_b', -56.6, -34, 0], ['tiilikasa', -34, -21, 1.4], ['lasti1', 8, -20.6, 0.2], ['tk_tapuli_a', 13, -33, H], ['tk_tapuli_b', 18, -29, H], ['romu', 24, -26, 0.6], ['sandbags', -20, -19.6, 0.05], ['lasti3', 30, -36, 0.8], ['teras_barrikadi', 36, -24, 1.2], ['hiilikasa', -76, -26, 0.2], ['nosturi', -18, -37.6, 0], ['sandbags', -66, -20, 0.1],
  /* between the middle and the southern dock */ ['makasiini', -36, 28, Math.PI], ['umpivaunu', -12, 31, 0], ['avovaunu', 22, 24, 0], ['tk_levyt', 30, 32, 0.3], ['tk_levyt', 13, 34, 0], ['tiilikasa', -14, 21, 1.4], ['lasti1', -52, 20.6, 0.2], ['tk_levyt', -58, 33, 0.1], ['romu', -62, 22, 0.6], ['sandbags', -24, 19.6, 0.05], ['lasti3', -74, 36, 0.8], ['teras_barrikadi', 36, 22, 1.7], ['hiilikasa', 38, 34, 0.2], ['nosturi', -26, 37.6, Math.PI], ['sandbags', 12, 20, 0.1],
  /* the southern quay */ ['tk_levyt', 6, 69, 0], ['palkit', -12, 69, 0.05], ['lasti1', -30, 68, 0.3], ['tk_levyt', -42, 69, 0], ['romu', -58, 68.6, 0.4], ['lasti3', -72, 67, 1.2], ['drums', -20, 72, 0.3], ['nosturi', -52, 65.4, 0], ['nosturi', 0, 65.4, 0],
  /* the head of the docks */ ['umpivaunu', 40, -52, H], ['avovaunu', 40, 54, H], ['palkit', 32, -46, 1.3], ['tiilikasa', 34, 58, 0.4], ['sandbags', 44, -38, 0.2], ['sandbags', 44, 40, 0.1], ['romu', 60, -36, 0.8], ['teras_barrikadi', 47, -12, 1.5], ['teras_barrikadi', 47.6, 14, 1.7], ['drums', 45, 2, 0.4], ['muotit', 80, -26, 0.1], ['harkot', 66, -24, 0.4], ['muotit', 66, 30, 0.1], ['harkot_b', 95, 30, 0.4], ['hiilikasa', 98, -18, 1.3], ['hiilikasa', 98, 22, 1.1],
  /* in the works */ ['palkit', 60, -4, 0.1, Y.quay], ['muotit', 70, 6, 1.4, Y.quay], ['harkot_b', 83, 8.6, 0.5, Y.quay], ['romu', 88, 8, 0.6, Y.quay], ['tiilikasa', 64, 11, 0.2, Y.quay], ['harkot', 76, 11, 1.2, Y.quay],
  /* on the floor of the northern dock and the middle one */ ['lumberstack', -60, -57.4, 0.2, Y.floor], ['romu', -30, -47.4, 0.3, Y.floor], ['tiilikasa', -13, -58.2, 0.1, Y.floor], ['lumberstack', -36, -57.8, 1.5, Y.floor], ['palkit', -48, -57.6, 0.05, Y.floor], ['drums', -27, -57.6, 0.4, Y.floor], ['lumberstack', -12, -46.4, 0.1, Y.floor], ['tiilikasa', -54, -47.8, 1.5, Y.floor], ['lumberstack', 2, -57, 1.4, Y.floor], ['tiilikasa', 26, -8.6, 0.3, Y.floor], ['lumberstack', -72, 5, 1.3, Y.floor], ['palkit', 22, 7, 0.4, Y.floor], ['romu', -71, -7, 0.5, Y.floor],
  /* the village */ ['sandbags', -62, -99, 0.9], ['sandbags', -76, -104, 0.4], ['sandbags', -66, -120, 0.1], ['stonewall', -70, -122, 0.1], ['stonewall', -52, -118, 1.4], ['stonewall', -64, -84, 0.3], ['stonewall', -44, -98, 0.2], ['well', -66, -109, 0.3], ['kalavene', -92, -112, 0.5, 0.05], ['vene', -93, -104, 0.9, 0.05], ['puulaituri', -84, -108, -H, 0.5], ['pyykit', -70, -133, 0.4], ['woodpile', -58, -118, 0.6], ['fence', -44, -128, 0.7], ['fence', -88, -136, 0.2],
  /* the tower */ ['tykkipesa', 116.5, -112, H], ['tykkipesa', 112, -90, 0.9], ['nest', 80, -96, -0.9], ['nest', 84, -118, -2.2], ['sandbags', 90, -88, -0.2], ['sandbags', 100, -124, 2.9], ['stonewall', 82, -106, 1.4], ['kiviroykkio', 106, -122, 0.4], ['korsu', 67, -97, 0.6], ['concrete', 88, -98, 0.5],
  /* the lighthouse */ ['nest', -72, 100, 2.4], ['nest', -92, 99.6, 2.9], ['sandbags', -79.8, 123.6, 0.2], ['stonewall', -74, 108, 1.4], ['stonewall', -84, 124, 0.1], ['stonewall', -98, 112, 1.5], ['drums', -91, 119, 0.3], ['lasti1', -79, 104, 0.6], ['puulaituri', -112, 96, -H, 0.5], ['rowboat', -112, 100, 0.8, 0.05],
  /* the boatyard */ ['lumberstack', 66, 114, 0.2], ['lumberstack', 88, 104, 1.2], ['lumberstack', 72, 120, 0.8], ['logpile', 52, 112, 0.6], ['kalavene', 96, 112, 1.6, 0.1], ['vene', 100, 104, 0.4, 0.05], ['sandbags', 64, 90, 0.2], ['sandbags', 84, 92, -0.3], ['stonewall', 70, 128, 0.1], ['stonewall', 50, 124, 1.4], ['woodpile', 66, 134, 0.4], ['tiilikasa', 75, 105, 0.3],
  /* pastures between the camps and the docks: walls of stones picked from the field, a hay barn, clearing cairns */ ['stonewall', 22, -134, 0.3], ['stonewall', 26, -133, 0.1], ['stonewall', 14, -124, 1.2], ['stonewall', 13, -120, 1.4], ['stonewall', 25, -112, 0.2], ['stonewall', 29, -111, 0.1], ['stonewall', 5, -112, 1.3], ['stonewall', 4, -108, 1.5], ['stonewall', 14, -103, 0.1], ['stonewall', 18, -102.6, 0.1], ['kiviroykkio', 8, -100, 0.3], ['kiviroykkio', 20, -120, 1.1], ['kiviroykkio', 36, -108, 0.7], ['woodpile', 29, -124, 0.5], ['stonewall', 44, -88, 1.5], ['romu', 42, -78, 0.5],
  ['stonewall', -18, 134, 0.3], ['stonewall', -22, 133, 0.1], ['stonewall', -8, 122, 1.2], ['stonewall', 2, 112, 1.3], ['stonewall', -28, 112, 0.2], ['stonewall', -32, 111, 0.1], ['stonewall', 24, 106, 0.1], ['kiviroykkio', -10, 104, 0.3], ['kiviroykkio', 8, 128, 1.1], ['kiviroykkio', -38, 98, 0.7], ['stonewall', 41, 88, 1.5], ['lumberstack', 40, 78, 0.5],
  /* the camps */ ['tent_fi', 26, -180, -H], ['tent_fi', -8, -181, H], ['tent_fi', 30, -166, -H], ['radio', 0, -176, 0.3], ['crate_supply', 5, -181, 0.4], ['drums', 22, -170, 0.2], ['sandbags', 4, -158, 0.1], ['sandbags', 22, -157, 0.2], ['lasti1', -5, -172, 1.4],
  ['tent_fi', -26, 180, H], ['tent_fi', 8, 181, -H], ['tent_fi', -30, 166, H], ['radio', 0, 176, 0.3], ['crate_supply', -5, 181, 0.4], ['drums', -22, 170, 0.2], ['sandbags', -4, 158, 0.1], ['sandbags', -22, 157, 0.2], ['lasti1', 5, 171, 1.4],
];
/** The timber yard north of the works: boards put up to dry in rows, so high that one cannot see over them, with an open place in the middle. The plate yard south of them: racks of steel and pieces of a ship one can walk through. Name, x, z, turn. */
export const YARDS: [string, number, number, number][] = [
  ...([[0, 'aba'], [1, 'ba.b'], [2, 'a..a'], [3, 'b.la'], [4, 'aba'], [5, 'l.ab']] as const).flatMap(([row, l]) => [...l].flatMap((k, i): [string, number, number, number][] => (k === '.' ? [] : [[k === 'l' ? 'lumberstack' : `tk_tapuli_${k}`, 64.5 + i * 8.6 + (row % 2 ? -3.4 : 0.4), -73.5 + row * 5.6, 0]]))),
  ['tk_lohko', 64, 50, 0], ['tk_lohko', 82, 62, H], ['tk_lohko', 91, 47, 0.35], ['tk_levyt', 77, 47, 0], ['tk_levyt', 71, 56, H], ['tk_levyt', 60, 60, 0], ['tk_levyt', 91, 58, 0], ['tk_levyt', 74, 70, 0], ['tk_levyt', 63, 70, H], ['tk_levyt', 92, 70, H], ['muotit', 82, 74, 0.1], ['harkot', 68, 64, 0.6], ['hiilikasa', 56, 52, 0.4], ['hiilikasa', 58, 74, 1.2],
];
/** The gangways of the ship: x, side of the dock (-1 = north). */
export const GANGWAYS: [number, number][] = [[-2, -1], [-42, -1], [0, 1], [-36, 1]];
export interface Telakka { land: Land; things: Things; tracks: { marks: Mark[]; half: number }[] }
let made: Telakka | null = null;
export function telakka(): Telakka {
  if (made) return made; const land = new Land(SIZE, true), r = new Rng(1944), things = new Things(land, r), F = Things.face, T = things.add.bind(things), tracks: Telakka['tracks'] = [];
  land.each((x, z, i) => { land.h[i] = bare(x, z) + SHELTER(x, z); });
  /* level ground round the docks and the works, a cut into the ridge behind them */ land.flat(-83, -78, 52, 78, Y.quay - 0.04, 9); land.flat(50, -20, 98, 25, Y.quay, 7); land.flat(50, -34, 92, 36, Y.quay, 6); land.flat(56, -77, 95, -41, 2.9, 8); land.flat(54, 42, 97, 77, 2.9, 8);
  for (const [, x, z, , , k] of HOUSES) land.pad(x, z, k, 0, 0.5);
  const road = (l: readonly P2[], half: number, grade: number, y: Record<number, number> = {}) => { const marks = land.road(l.map(([x, z], i) => [x, z, y[i] === undefined ? {} : { y: y[i] }]), { half, grade, soft: 3, clear: 1.6, surface: 6 }); tracks.push({ marks, half }); };
  road(ROADS[0], 2.3, 0.14, { 5: Y.quay, 6: Y.quay, 7: Y.quay, 8: Y.quay, 9: Y.quay, 10: Y.quay }); road(ROADS[1], 2, 0.16, { 6: Y.quay }); road(ROADS[2], 2, 0.16, { 5: Y.quay }); road(ROADS[3], 2, 0.24); road(ROADS[4], 2, 0.16);
  road(PATHS[0], 1, 0.34); road(PATHS[1], 1, 0.42, { 2: 6, 3: Y.quay, 5: Y.quay }); road(PATHS[2], 1, 0.42, { 2: 6, 3: Y.quay, 5: Y.quay }); for (const p of PATHS.slice(3)) road(p, 1, 0.34);
  land.pad(97, -106, 12, 0.2, 0.4); land.pad(116.5, -112, 5.4, 0.2, 0.6); land.pad(112, -90, 5, 0.1, 0.6); land.pad(67, -97, 5.6, 0.1, 0.7); for (const [x, z] of [[-30, 166], [-26, 180], [8, 181], [26, -180], [-8, -181], [30, -166]]) land.pad(x, z, 4.4, 0, 0.5); land.pad(-88, 113, 9, 0.1, 0.5);
  // ---- what the ground is made of
  land.each((x, z, i) => {
    const e = inland(x, z), n = noise(x / 6, z / 6, 841), m = noise(x / 2.7, z / 2.7, 842), y = land.h[i], sx = land.height(x + 1, z) - land.height(x - 1, z), sz = land.height(x, z + 1) - land.height(x, z - 1), steep = hypot(sx, sz) / 2; let s: SurfaceId = 5;
    const yard = (abs(z) < 72 + 3 * n && x < 50 + 2 * n) || (x > 46 && x < 100 + 2 * n && z > -36 + 2 * n && z < 38 + 2 * n);
    if (e < 2.4 + n && y < 1.0) s = 9; else if (dRoad(x, z) < 1.9 + 0.35 * m || dPath(x, z) < 0.8 + 0.35 * m) s = 6; else if (yard) s = n > 0.42 && m > -0.2 ? 5 : n < -0.55 ? 10 : 6; else if (steep > 0.62 + 0.12 * m || (y > 6 && 0.6 * n + 0.5 * m > 0.36)) s = 4; else if (wood(x, z) > 0.35) s = 7; else if (n > 0.4 || y > 9) s = 10; land.surf[i] = s;
  });
  /* nothing grows inside the hall */ land.each((x, z, i) => { if (abs(x - WORKS.x) < WORKS.bays * 5 + 0.4 && abs(z - WORKS.z) < 14.4) land.surf[i] = 6; });
  /* under the docks the ground gives way */ land.each((x, z, i) => { if (hollow(x, z)) { land.h[i] = Y.floor - 1.4; land.open[i] = 1; land.surf[i] = 4; } else if (abs(z) < 75.5 && x < WEST + 0.5) land.h[i] = Math.min(land.h[i], Y.bed); });
  /* beside the quays the shore is a flat beach: whoever fell into the water walks out here */ land.each((x, z, i) => { const az = abs(z), off = WEST - x; if (off < -0.5 || off > 34 || az < 54 || az > 92) return; const n = 2.6 * noise(x / 7, z / 7, 843), k = smoothstep(33, 17, off + n), y = -7.2 + (az + n * smoothstep(1, 8, off) - 54) * 0.3, old = land.h[i], w = smoothstep(79, 91, az); land.h[i] = lerp(old, lerp(min(max(old, y), max(y, -0.4)), old, w), k); });
  // ---- the docks, the ship, the hall
  for (const [k, z0] of [[1, -51.5], [2, 0], [3, 51.5]] as const) for (const [w, x] of [['w', -52], ['e', 12.4]] as const) T(`tk_${k}${w}`, x, z0, 0, { y: 0 }); T('tk_laiva_a', -41, 0, 0, { y: 0 }); T('tk_laiva_f', 5, 0, 0, { y: 0 });
  for (const [x, sg] of GANGWAYS) T('tk_silta', x, sg * DOCKS[1].top, sg < 0 ? Math.PI : 0, { y: Y.quay });
  { const { x, z, bays } = WORKS, o = { y: Y.quay }, at = (n: string, i: number, turn = 0) => T(n, x + (i - (bays - 1) / 2) * 10, z, turn, o), S = Math.PI; T('tk_lattia', x, z, 0, o); T('teras_paaty', x - bays * 5, z, H, o); T('teras_paaty_b', x + bays * 5, z, H, o); for (let i = 0; i < bays - 1; i++) T('teras_kehys', x + (i + 1 - bays / 2) * 10, z, 0, o); for (let i = 0; i < bays; i++) at('teras_rata' + ['', '_p', '', '_b'][i], i);
    ['a', 'b', 'a', 'c'].forEach((k, i) => at('teras_katto_' + k, i)); ['_ovi', '', '_auk', '_ovi'].forEach((k, i) => at('teras_seina' + k, i)); ['_auk', '_ovi', '', '_rik'].forEach((k, i) => at('teras_seina' + k, i, S)); ['', '_b', '', '_c'].forEach((k, i) => at('teras_lava' + k, i)); for (const i of [0, 1, 2, 3]) at('teras_reuna', i); at('teras_uuni', 1); at('teras_uuni', 3); T('teras_nosturi', x + 4, z, 0, o); at('teras_rappu', 2); T('teras_porras', x - 8.6, z, 0, o); T('teras_ramppi', x - bays * 5, z - 7.8, 0, o); T('teras_ramppi', x + bays * 5, z - 7.8, S, o); }
  /* landmarks */ T('pyoreatorni', 97, -106, F(-1, 0.2)); T('tk_majakka', -88, 113.25, H); T('tk_runko', 83, 111, F(1, -0.15)); T('tk_nosturi', -72, 28, 0, { y: Y.quay }); T('piippu', 88, 24.6, 0); T('vesitorni', 77.8, -63.4, F(-1, 0)); T('tk_pumppu', -43.3, -26.3, 0, { y: Y.quay }); T('tk_pumppu', 1.3, 30.5, 0, { y: Y.quay }); T('tk_sukellusvene', -34, -52, 0, { y: 0 });
  /* the flooded dock: pontoons one can cross on, with a barge made fast to two of them: her open hold is cover in the middle of the water */ for (const [x, turn] of [[-30, 0], [-8, Math.PI], [-82.4, 0]] as const) T('tk_ponttoni', x, DOCKS[2].z, turn, { y: 0 }); T('tk_lotja', -34.55, DOCKS[2].z, 0, { y: 0 }); T('tk_lotja', -3.45, DOCKS[2].z, 0, { y: 0 }); T('tk_lotja', -86.95, DOCKS[2].z, 0, { y: 0 });
  for (const [n, x, z, a, b] of HOUSES) T(n, x, z, F(a, b)); for (const [n, x, z, yaw, y] of BITS) T(n, x, z, yaw, y === undefined ? {} : { y }); for (const [n, x, z, yaw] of YARDS) T(n, x, z, yaw);
  /* boulders: along the shore, on the ridge, at the edge of the woods */ { const solid = (x: number, z: number, d: number) => things.items.some((t) => hypot(t.x - x, t.z - z) < d + (t.n.length > 5 && HOUSES.some((h) => h[0] === t.n) ? 6 : 2.6)), sow = (n: string[], count: number, size: [number, number], gap: number, where: (x: number, z: number) => number) => { for (let k = 0, t = 0; t < count * 60 && k < count; t++) { const x = r.range(-126, 170), z = r.range(-204, 204); if ((abs(z) < 77 && x < 48) || (x > 46 && x < 104 && abs(z) < 79) || r.next() > where(x, z) || dRoad(x, z) < 3.4 || dPath(x, z) < 2.4 || solid(x, z, size[1]) || [...FLAGS, ...Object.values(BASES)].some((q) => hypot(q.x - x, q.z - z) < 9) || things.stones.some((s) => hypot(s.x - x, s.z - z) < gap)) continue; things.stone(r.pick(n), x, z, r.range(...size)); k++; } };
    sow(['rockA', 'rockB', 'rockC'], 60, [1, 2], 5, (x, z) => { const e = inland(x, z); return e > -3 && e < 7 ? 1 : 0; }); sow(['rockA', 'rockB', 'rockC'], 34, [1.3, 2.4], 8, (x, z) => (land.height(x, z) > 7 && inland(x, z) > 8 ? 0.8 : 0)); sow(['rockA', 'rockB', 'rockC'], 60, [0.9, 1.8], 7, (x, z) => (inland(x, z) > 8 ? 0.3 : 0)); }
  /* no boulder so near to the tower that one has to squeeze past */ for (let i = things.stones.length - 1; i >= 0; i--) { const q = things.stones[i]; if (hypot(q.x - 97, q.z + 106) < 9.5 + q.s) things.stones.splice(i, 1); }
  return (made = { land, things, tracks });
}
/** Pines and birches, 0 to 1. */
export const wood = (x: number, z: number) => { const e = inland(x, z), q = 5 * noise(x / 13, z / 13, 851) + 2 * noise(x / 5, z / 5, 852); let w = smoothstep(80, 90, abs(z) + q); w = max(w, smoothstep(100, 108, x + q) * smoothstep(80, 70, abs(z))); w *= smoothstep(3, 9, e + q * 0.4); for (const f of FLAGS) w *= smoothstep(16, 26, hypot(x - f.x, z - f.z) + q); for (const b of Object.values(BASES)) w *= smoothstep(16, 26, hypot(x - b.x, z - b.z) + q); w *= smoothstep(-0.35, 0.25, noise(x / 24, z / 24, 853) + 0.25); return w * clamp01((dRoad(x, z) - 3) / 3); };
/** Height of the water: the sea all round, and the southern dock, which has run full. */
export const level = (x: number, z: number) => { if (abs(z) < 75.5 && x > WEST - 0.5 && x < 46) return /* outside the gates */ (x < WEST + 1.5 && DOCKS.some((d) => abs(z - d.z) <= d.top)) || (x <= DOCKS[2].x1 + 1 && abs(z - DOCKS[2].z) <= 11) || /* up the stair at its head */ (x <= DOCKS[2].end - 1 && abs(z - DOCKS[2].z) <= 4) ? 0 : DRY; return inland(x, z) < 8 ? 0 : DRY; };
/** Every floor that is not the ground: quays, docks, culverts, the decks of the ship, upper storeys. Written by tests/telakka_floors.test.ts. */
export const decks = floorsOf(floors as Floors);
export { dock, lerp };
// ------------------------------------------------------------------ ways to attack: flag, how much it is wanted, corners (x, z, height if not on the ground)
type Way = [string, number, ...[number, number, number?][]];
const F_ = Y.floor, Q = Y.quay;
export const WAYS: Way[] = [
  /* onto the ship from the north: two gangways, the plates that are missing in her side, the culvert, the bottom of the dock */
  ['ship', 1.2, [-2, -28], [-2, -15.4, Q], [-2, -6, 4.4]], ['ship', 1.1, [-42, -30], [-42, -15.4, Q], [-42, -6, 4.4]], ['ship', 1.2, [20, -28], [22, -14, Q], [8, -10.4, F_], [-4, -10.4, F_], [0, 4, -3.4]], ['ship', 1.1, [-46, -46, F_], [-46, -14, F_], [-40, -10.4, F_], [-40, 4, -3.4]],
  /* and from the south */ ['ship', 1.2, [0, 28], [0, 15.4, Q], [0, 6, 4.4]], ['ship', 1.1, [-36, 30], [-36, 15.4, Q], [-36, 6, 4.4]], ['ship', 1.2, [-66, 28], [-68, 14, Q], [-54, 10.4, F_], [-44, 10.4, F_], [-40, 4, -3.4]], ['ship', 1.1, [1.3, 39, Q], [1.3, 24.6, F_], [4, 14, F_], [0, 10.4, F_], [0, 4, -3.4]],
  /* from the works along the bottom, over the gate */ ['ship', 1.1, [46, 0], [28, 0, F_], [4, -10.4, F_], [0, 4, -3.4]], ['ship', 1, [46, 0], [28, 0, F_], [10, 10.4, F_], [0, 4, -3.4]],
  /* the submarine: down the stairs in both walls, down the wide stair at the head of the dock, through the culvert */ ['sub', 1.2, [-70, -66, Q], [-52, -58.6, F_]], ['sub', 1.1, [32, -52, Q], [14, -52, F_]], ['sub', 1.2, [8, -40, Q], [-6, -43.4, -5.2]], ['sub', 1.1, [-46, -14, F_], [-46, -42, F_]],
  /* the barges: over the pontoons from either quay */ ['barge', 1.2, [-31, 38, Q], [-31, 45.6, 0.6]], ['barge', 1.2, [-31, 66, Q], [-31, 58, 0.6]], ['barge', 1.1, [-62, 68, Q], [-40, 66, Q], [-31, 62, 1.6]],
  /* the works */ ['works', 1.1, [49, -44], [50, -8]], ['works', 1, [74, -34], [76, -16]], ['works', 1.1, [120, -46], [110, -28], [97, -14]], ['works', 1.1, [49, 44], [50, 12]], ['works', 1, [74, 36], [72, 18]], ['works', 1.1, [122, 36], [111, 32], [97, 16]], ['works', 1, [22, 0, F_], [44, 0, Q], [53, 2]],
  /* the tower */ ['tower', 1.1, [50, -122], [80, -108]], ['tower', 1.1, [60, -76], [76, -92]], ['tower', 1.1, [120, -50], [110, -80]], ['tower', 1, [74, -134], [92, -122]],
  /* the village */ ['harbour', 1.1, [-72, -72], [-66, -92]], ['harbour', 1.1, [-81, -30, Q], [-81, -46, Q], [-80, -76]], ['harbour', 1.1, [-20, -84], [-40, -100]], ['harbour', 1, [-14, -146], [-44, -128]], ['harbour', 1, [-52, -80], [-54, -98]],
  /* the lighthouse */ ['light', 1.1, [-72, 72], [-70, 92]], ['light', 1.1, [-82.4, 38, Q], [-82.4, 66, Q], [-90, 86]], ['light', 1.1, [-20, 84], [-46, 100]], ['light', 1, [-26, 132], [-56, 120]], ['light', 1, [-56, 140], [-80, 132]],
  /* the boatyard */ ['yard', 1.1, [49, 70], [56, 92]], ['yard', 1.1, [122, 40], [112, 60], [90, 92]], ['yard', 1, [38, 118], [58, 122]], ['yard', 1, [68, 58], [72, 84]], ['yard', 0.9, [96, 134], [84, 134]],
];
