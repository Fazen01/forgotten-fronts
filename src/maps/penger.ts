import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import type { Species, Tree } from '../render/Forest';
import type { Post } from './honkajarvi';
import { Land, Things, noise, type Mark, type Pt } from './Land';
import { deep, openEnds, snowBanks, trenchParts, type Bank } from './Trench';
import { floorsOf, type Floors } from './floors';
import floors from './penger_floors.json';
import { BASES, EDGE, GAP, HALF, HOLES, RAMP, RUN, SIZE, STEPS, TOP, YARD, abs, bank, bare, cut, hypot, max, min, type P2 } from './pengerplan';
import { beside, curve } from './shapes';
/** The Railway Bank, Ardennes, January 1945. A bank as high as a house carries the railway across a valley, lengthwise from one camp to the other: white fields on its northern side, dark forest on its southern side, five ways through it and a halt on top of it. */
export { BASES, EDGE, SIZE, TOP };
export const FLAGS: Post[] = [
  { id: 'farm', name: 'The White Farm', x: -72, z: -62, side: 'us' }, { id: 'saw', name: 'The Sawmill', x: -50, z: 57, side: 'none' },
  { id: 'halt', name: 'The Halt', x: 2.5, z: -7.6, side: 'none', y: TOP, low: 4.5, r: 15 },
  { id: 'mill', name: 'The Water Mill', x: 54, z: -56, side: 'none' }, { id: 'hunt', name: 'The Hunting Lodge', x: 70, z: 60, side: 'de' },
  { id: 'chapel', name: 'The Chapel', x: 7.5, z: -95, side: 'none', r: 15 },
];
// ------------------------------------------------------------------ ways on the ground
const G0 = 0.02;
export const ROADS = {
  north: [[-146, -8], [-128, -18], [-112, -34], [-96, -48], [-82, -54], [-62, -52], [-46, -60], [-24, -68], [0, -66], [20, -62], [38, -52], [54, -45], [72, -44], [86, -44], [98, -42], [114, -28], [128, -18], [140, -8]],
  south: [[-140, 8], [-128, 18], [-112, 30], [-96, 40], [-80, 43], [-62, 42], [-40, 37], [-18, 33], [0, 31], [22, 35], [44, 42], [62, 46], [80, 47], [96, 43], [112, 30], [128, 18], [146, 8]],
  cross: [[0, -66], [0, -46], [0, -28, { y: G0 }], [0, -20, { y: G0 }], [0, 6, { y: G0 }], [0, 13, { y: G0 }], [0, 31]], ramp: [[20, -62], [19, -56, { y: 0.2 }], [19, -38, { y: 3.6 }], [19, -20, { y: TOP }]],
} satisfies Record<string, Pt[]>;
export type RoadName = keyof typeof ROADS;
/** Trodden paths: how many went there, then the way. */
export const TRAILS: [number, ...P2[]][] = [
  /* through the bank */ [5, [-44, -60], [-44, -30], [-44, -10], [-44, 10], [-44, 24], [-43, 38]], [4, [-82, -54], [-84, -34], [-84, -10], [-84, 10], [-82, 28], [-80, 46]], [4, [84, -44], [84, -28], [84, -10], [84, 10], [84, 28], [80, 47]], [5, [36, -53], [41, -34], [44, -14], [45, 0], [44, 14], [40, 28], [44, 42]],
  /* up its sides */ [4, [-46, -28], [-50, -14], [-60, -9], [-69, -5.4], [-72, 0]], [4, [50, -26], [56, -14], [66, -9], [75, -5.4], [78, 0]], [4, [-84, 22], [-77, 13], [-66, 9], [-58, 5.4], [-55, 0]], [4, [84, 22], [81, 13], [71, 9], [62, 5.4], [60, 0]], [4, [10, 31], [10.1, 17]],
  /* along the top */ [5, [-140, 3], [-110, 2.6], [-86, 2.8], [-60, 2.8], [-40, 2.8], [-24, 2.8]], [5, [140, -3], [112, -2.6], [86, -2.8], [70, -2.6], [62, -2.6]],
  /* on the fields */ [4, [-60, -76], [-34, -88], [-10, -98], [4, -100], [26, -92], [40, -80], [47, -66]], [3, [0, -66], [2, -84], [4, -98]], [3, [-118, -36], [-108, -62], [-94, -78], [-78, -88], [-60, -86], [-34, -88]], [3, [118, -36], [110, -62], [96, -80], [80, -74], [66, -62]], [3, [-96, -48], [-84, -34], [-62, -30], [-44, -30]], [3, [98, -42], [84, -28], [62, -30], [43, -30]],
  /* through the forest */ [4, [0, 31], [4, 52], [2, 72], [4, 86], [2, 100]], [4, [-44, 66], [-34, 76], [-14, 80], [4, 80], [28, 74], [52, 68]], [3, [-118, 36], [-110, 60], [-96, 76], [-74, 84], [-44, 87], [-18, 89], [4, 86], [28, 88], [54, 87], [76, 82], [98, 72], [112, 56], [118, 36]], [3, [-40, 38], [-30, 56], [-14, 80]], [3, [44, 42], [32, 58], [28, 74]],
];
/** The mill stream comes from the pond, runs through the breach and past the sawmill. */
const STREAM_N: Pt[] = [[69, -80, { w: 2.4, b: 3 }], [68, -68, { w: 1.7, b: 2.5 }], [66, -54, { w: 1.7, b: 2.5 }], [58, -38, { w: 1.7, b: 3 }], [49, -22, { w: 1.8, b: 3 }], [45, -8, { w: 1.8, b: 3 }], [44.6, 2, { w: 1.8, b: 3 }]];
const STREAM_S: Pt[] = [[44.6, 1, { w: 1.8, b: 3.5 }], [44, 14, { w: 1.8, b: 4 }], [36, 28, { w: 1.8, b: 5 }], [26, 46, { w: 1.8, b: 6 }], [16, 60, { w: 1.9, b: 6 }], [-4, 68, { w: 1.9, b: 6 }], [-24, 66, { w: 1.9, b: 6 }], [-42, 70, { w: 2, b: 5 }], [-56, 80, { w: 2, b: 5 }], [-72, 84, { w: 2.2, b: 5 }], [-88, 92, { w: 2.2, b: 6 }], [-98, 112, { w: 2.2, b: 7 }], [-104, 140, { w: 2.2, b: 7 }], [-108, 206, { w: 2.2, b: 7 }]];
const POND: Pt[] = [[60, -86], [64, -100], [78, -107], [92, -101], [94, -89], [84, -81], [72, -79]];
export const ICE = { n: -0.8, s: -1.5, pond: -0.3 } as const;
/** The lane in the fields is dug in, and so deep that a kneeling man cannot be seen. */
const LANE: Pt[] = [[-50, -58], [-24, -68], [0, -66], [18, -62.5], [32, -56]];
// ------------------------------------------------------------------ houses: name, x, z, where the front looks, radius of the level ground
type House = [string, number, number, number, number, number];
/** Where the stair stands in a house, across its front. A house that stands straight is moved a little, so that its stair lies in the middle of a row of cells of the bots' grid: then they go upstairs. */
const STAIR: Record<string, number> = { haus_a: -4.29, haus_b: 4.92, scheune: -4.85, muehle: -5.11, saegewerk: -5.11 }, row = (v: number) => Math.round((v - 0.125) / 0.75) * 0.75 + 0.125;
const snug = (n: string, x: number, z: number, yaw: number): P2 => { const l = STAIR[n], c = Math.cos(yaw), s = Math.sin(yaw); return l === undefined ? [x, z] : abs(s) < 0.01 ? [row(x + l * c) - l * c, z] : abs(c) < 0.01 ? [x, row(z - l * s) + l * s] : [x, z]; };
export const HOUSES: House[] = [
  /* the farm */ ['haus_a', -85, -70, 1, 0, 8], ['scheune', -66, -79, 0, 1, 8], ['haus_b', -58, -62, -1, 0, 8], ['woodshed', -77, -81, 0.6, 1, 3], ['outhouse', -94, -62, 1, 0, 2],
  /* the mill */ ['muehle', 58, -68, -1, 0, 8], ['haus_b', 42, -61, 1, 0, 8], ['woodshed', 47, -73, 1, 0.4, 3],
  /* the sawmill */ ['saegewerk', -60, 65, 0, -1, 8], ['sawmill', -37, 57, -1, 0.1, 8], ['woodshed', -67, 51, 1, 0.2, 3],
  /* the hunting lodge */ ['forsthaus', 78, 66, -1, -0.2, 7], ['woodshed', 80, 54, -1, 0.3, 3], ['unterstand', 58, 72, 0.3, -1, 5], ['unterstand', 92, 60, -1, -0.4, 5], ['unterstand', 54, 52, -1, -0.2, 5],
  /* the chapel on the hill */ ['pe_kappeli', 4, -106, 0, 1, 8],
  /* lonely ones */ ['cabin', -34, 93, 1, -0.4, 6], ['cabin', 104, 80, -1, -0.3, 6],
];
/** German trenches round the hunting lodge, with open ends. */
export const TRENCHES: P2[][] = [[[46, 60], [50, 64], [48, 70], [53, 77], [60, 80], [68, 78]], [[60, 40], [66, 37.5], [72, 40], [78, 38], [86, 40]]];
const CRATERS: [number, number, number, number][] = [[-20, -30, 2.6, 1.1], [14, -46, 2.2, 0.9], [-36, -44, 2.4, 1], [30, -32, 2.8, 1.2], [-10, -52, 2.0, 0.9], [36, -18, 2.4, 1], [54, -20, 2.6, 1.1], [-62, -40, 2.2, 0.9], [62, -28, 2.2, 0.9], [-30, -26, 2, 0.8], [-22, 22, 2.2, 0.9], [18, 24, 2.4, 1], [34, 60, 2.2, 0.9], [-48, 60, 2.2, 0.9], [-16, 48, 2.4, 1], [58, 22, 2.4, 1], [-60, 24, 2.2, 0.9]];
/** Snow drifts on the open fields: x, z, half length, half width, height, turn. */
const DRIFTS: [number, number, number, number, number, number][] = [[-22, -40, 6, 2.6, 1.6, 0.4], [-54, -26, 6, 2.4, 1.5, -0.2], [12, -34, 5.5, 2.5, 1.5, 1.2], [32, -44, 6, 2.6, 1.6, 0.1], [54, -34, 5.5, 2.4, 1.5, 0.8], [-34, -78, 6.5, 2.8, 1.7, 0.5], [28, -80, 6.5, 2.8, 1.7, -0.4], [-14, -84, 5.5, 2.4, 1.5, 1.1], [-104, -34, 6, 2.5, 1.6, 0.9], [104, -32, 6, 2.5, 1.6, -0.9], [-98, -66, 6, 2.6, 1.6, 1.5], [100, -60, 6, 2.6, 1.6, 1.4]];
export interface MapData { land: Land; things: Things; roads: Record<RoadName, Mark[]>; poles: P2[][]; trees: Tree[]; banks: Bank[] }
const ROW = (z0: number, z1: number, x: number, step = 4): [number, number][] => { const o: [number, number][] = []; for (let z = z0; z <= z1; z += step) o.push([x, z]); return o; };
export const dTrail = beside(TRAILS.map(([, ...p]) => curve(p)), 12), dRoad = beside(Object.values(ROADS).map((r) => curve(r.map((q) => [q[0], q[1]] as P2))), 14), dStream = beside([STREAM_N, STREAM_S].map((r) => curve(r.map((q) => [q[0], q[1]] as P2))), 14);
/** Half size of the big things, so trees and rocks keep clear of them. */
export const BIG: Record<string, number> = { haus_a: 7.5, haus_b: 7.5, scheune: 7.5, muehle: 8.5, saegewerk: 8.5, sawmill: 8.5, forsthaus: 6.5, unterstand: 5, cabin: 5.5, pe_kappeli: 6, woodshed: 3.4, outhouse: 2.2, umpivaunu: 5, avovaunu: 5, hiilivaunu: 5, veturi: 5, tenderi: 3, logpile: 2.8, lumberstack: 2.6, tent_su: 3, sherman: 3.4, truck_burnt: 3.2, truck_snowed: 3.4, panzer: 3 };
let made: MapData | null = null;
/** Everything about the map that does not need graphics, so tests can walk through it too. */
export function penger(): MapData {
  if (made) return made; const land = new Land(SIZE), r = new Rng(1945), things = new Things(land, r), T = things.add.bind(things), F = Things.face, put = things.put.bind(things);
  // ---- the valley, its stream, the pond
  land.each((x, z, i) => { land.h[i] = bare(x, z); }); land.lake(POND, ICE.pond, 7); land.river(STREAM_N, ICE.n); land.river(STREAM_S, ICE.s); land.gully(LANE, 1.95, 2.6, 3.4);
  land.pad(8, -93.5, 4, 0, 0.7); for (const [, x, z, , , q] of HOUSES) land.pad(x, z, q, 0, 0.7); for (const b of Object.values(BASES)) land.pad(b.x, b.z, 15, 0, 0.6); for (const f of FLAGS) if (f.id !== 'halt' && f.id !== 'chapel') land.pad(f.x, f.z, 8, 0, 0.8);
  const roads = {} as Record<RoadName, Mark[]>; roads.north = land.road(ROADS.north, { half: 2.1, banks: 0.35, grade: 0.17, soft: 4, clear: 2.2, surface: 1 }); roads.south = land.road(ROADS.south, { half: 2.1, banks: 0.3, grade: 0.17, soft: 4, clear: 2.2, surface: 1 }); roads.cross = land.road(ROADS.cross, { half: 1.9, banks: 0.2, grade: 0.12, soft: 3, clear: 2, surface: 1 }); roads.ramp = land.road(ROADS.ramp, { half: 1.9, grade: 0.24, soft: 3, clear: 2, surface: 1 });
  for (const c of CRATERS) land.crater(...c); land.soften(); for (const d of DRIFTS) land.bump(...d);
  // ---- the bank
  land.each((x, z, i) => {
    if (abs(x) > 150 || z < RAMP.z1 - 6 || z > 14) return; const b = bank(x, z), near = z > -13 && z < 13, h = land.h[i], base = near ? lerp(0, h, smoothstep(8, 13, abs(z))) : h, inn = abs(x) < 118 ? 1 : 0;
    if (near && x > GAP.x0 - 1 && x < GAP.x1 + 1) land.h[i] = min(h, base); else if (near && inn) land.h[i] = abs(z) < 13 ? lerp(h, base, smoothstep(118, 108, abs(x))) : h;
    if (b > land.h[i] - 0.05 && b > -2) { land.h[i] = max(b, land.h[i]); land.firm[i] = 1; land.open[i] = 1; land.wet[i] = 0; if (b < TOP - 0.05 && !(abs(x - RAMP.x) < 2.2 && z < YARD.z0)) land.surf[i] = 0; } if (abs(z) < 13 || (abs(x) < 30 && z < 0 && z > -30)) land.open[i] = 1;
  });
  /* rubble in the breach */ land.each((x, z, i) => { if (x > GAP.x0 - GAP.run && x < GAP.x1 + GAP.run && abs(z) < 9 && land.h[i] > 0.3 && land.h[i] < TOP - 0.4 && noise(x / 2.2, z / 2.2, 868) > 0.1) land.surf[i] = 3; });
  /* the yard is trodden */ land.each((x, z, i) => { if (x > YARD.x0 + 1 && x < YARD.x1 - 1 && z > YARD.z0 + 1 && z < HALF - 0.5) land.surf[i] = 1; }); land.each((x, z, i) => { if (cut(x, z)) { land.h[i] = -0.35; land.open[i] = 1; land.firm[i] = 1; land.surf[i] = 1; } });
  const ends = openEnds(TRENCHES), top = land.trenches(TRENCHES, 1.5, (x, z) => deep(ends, x, z));
  // ---- what is built into the bank
  T('pe_holvi', 0, 0, 0, { y: 0 }); T('pe_kaari', HOLES.arch, 0, 0, { y: 0 }); for (const x of [HOLES.creepW, HOLES.creepE]) T('pe_rumpu', x, 0, 0, { y: 0 }); T('pe_portaat', STEPS.x, STEPS.z, 0, { y: 0 });
  const yard = { y: TOP }; for (let x = -159; x <= 159; x += 6) if (x < GAP.x0 - GAP.run - 2 || x > GAP.x1 + GAP.run + 2) T('rata', x, 0, 0, { y: TOP - 0.16 });
  T('haus_a', ...snug('haus_a', -7.6, -14.4, 0), 0, yard); T('scheune', ...snug('scheune', 11.4, -14.2, 0), 0, yard); T('umpivaunu', -12.5, 0, 0, yard); T('avovaunu', -22, 0, 0, yard); T('hiilivaunu', 8.6, 0, 0, yard); T('vesikurki', 17.5, -2.6, Math.PI, yard); T('opastin', -28, 3.4, 0, yard); T('opastin', 26.5, -3.4, Math.PI, yard);
  put('pe_sakit', [[-1.6, -5.4, 0.2], [5.4, -18.6, 0.05], [21.4, -12, 1.5], [-21.6, -8, 1.6], [16.4, -7.4, 0.3], [-16.6, -7.6, -0.2], [21.6, -3.4, 1.4], [-15.6, 3.6, 0]]); put('crate_supply', [[4.6, -9.4, 0.4], [5.6, -9.2, 1.1], [-15.4, -11.6, 0.3]]); put('drums', [[18.6, -17.6, 0.5]]); put('sleigh', [[-19.4, -17.4, 0.6]]);
  /* along the top */ T('avovaunu', -57, 0, 0, yard); T('umpivaunu', -97, 0, 0, yard); T('umpivaunu', 69, 0.5, 0.06, yard); T('hiilivaunu', 101, 0, 0, yard); put('pe_sakit', [[-36, 3.6, 1.5], [-36.4, -3.6, 1.6], [-76, -3.6, 1.55], [-66, 3.6, 1.5], [28, 3.6, 1.5], [62.4, 3.6, 1.5], [80, 3.6, 1.6], [91, -3.6, 1.5], [-89, 3.6, 1.5], [-108, -3.6, 1.6], [110, 3.6, 1.6]]); put('lumberstack', [[-48, 3.2, 0], [-81, 3.2, 0.05], [88, 3.2, 0], [-102, 3.3, 0.02], [76, -3.2, 0.03]]);
  /* the engine that ran into the breach */ T('veturi', 33.6, 0.2, 0.05, { y: 4.4, h: undefined }); { const v = things.items[things.items.length - 1]; v.roll = -0.5; } T('hiilivaunu', 56, -10.5, 1.2, { y: 0.4 });
  // ---- houses, yards
  for (const [n, x, z, a, b] of HOUSES) T(n, ...snug(n, x, z, F(a, b)), F(a, b));
  const wall = (pts: [number, number][], along: number) => pts.forEach(([x, z]) => T('pe_muuri', x, z, along));
  /* walls across the fields */ wall(ROW(-49, -25, -31), Math.PI / 2); wall(ROW(-50, -30, 33), Math.PI / 2); wall([[-20, -57], [-16, -57], [-12, -57], [10, -55], [14, -54.5]], 0); wall([[-60, -36], [-56, -36], [-52, -36]], 0); wall([[46, -40], [50, -38.5], [54, -37]], 0.35); wall(ROW(-96, -84, -46), Math.PI / 2); wall(ROW(-98, -82, 46), Math.PI / 2);
  /* round the churchyard, open in front and at its corners */ wall([[-11, -84.6], [-7, -84], [17, -84], [21, -84.6]], 0); wall(ROW(-101, -93, -16), Math.PI / 2); wall(ROW(-101, -93, 27), Math.PI / 2);
  /* the graves: two rows to the left of the path to the door, two to the right */ for (const [i, x] of [-9.4, -6.8, -4.1, -1.6, 13.2, 15.9, 18.5].entries()) for (const [j, z] of [-98.4, -91.2].entries()) if ((i + j * 3) % 5 !== 3) T(['grave_stone', 'grave_iron', 'grave_stone', 'grave_wood'][(i + j * 2) % 4], x + 0.5 * ((i * 7 + j * 3) % 3) - 0.5, z + 0.35 * ((i * 5 + j) % 3), 0.05 * ((i * 3 + j) % 3) - 0.05);
  /* round the farm yard */ wall([[-66, -48], [-70, -48], [-88, -58], [-92, -56]], 0); wall(ROW(-94, -86, -56), Math.PI / 2);
  put('haystack', [[-24, -36, 0], [-21.6, -37.4, 1], [24, -48, 0.4], [26.4, -46.6, 1.4], [35.6, -44, 0], [-52, -44, 1], [-40, -52, 0.6], [-74, -92, 0], [44, -86, 1], [-18, -92, 0], [22, -88, 1.2]]); put('hayrack', [[-14, -30, 0.2], [24, -36, 1.4], [-60, -90, 0.3], [32, -72, 0.6]]); put('well', [[-73, -72, 0.4], [50, -52, 1.8]]); put('sleigh', [[-68, -68, 0.5], [49, -62, 1.2]]); put('woodpile', [[-92, -78, 1.5], [52, -77, 0.2], [84, 72, 1.2]]);
  put('pe_sakit', [[-76, -54, 0.1], [-64, -57, 1.4], [-80, -60, 0.4], [48, -48.6, -0.2], [62, -48, 0.6], [45, -50.4, 0.7], [-28, -66, 1.2], [22, -57.6, 0.3], [2, -92, 0.1], [-10, -94, 0.4], [16, -92, -0.4], [-52, 48, 0.1], [-46, 65, 0.4], [64, 52, 0.4], [74, 56, 1.4], [66, 68, 0.2], [-6, 37, 0.2], [8, 37, -0.2], [4, 76, 0.1]]);
  /* what the last days left behind */ T('panzer', -13, -42, 2.2); T('sherman', -57, -29, 1.9); T('sherman', 37.5, -24, -1.2); T('truck_burnt', -24, 29.6, 1.35); T('truck_snowed', 29, 41, -1.9); T('pe_kiskot', (GAP.x0 + GAP.x1) / 2, 0, 0, yard);
  /* the timber place */ put('logpile', [[-52, 72, 0.1], [-46, 72.5, 0.2], [-33, 46, 0.1], [-74, 58, 1.5], [-74, 64, 1.4], [-30, 66, 1.3], [-14, 60, 0.3], [-10, 74, 0.2], [12, 72, 0.4], [20, 82, 1.2], [-22, 88, 0.2], [32, 88, 0.6], [14, 42, 0.4], [-20, 44, 1.2]]); put('lumberstack', [[-58, 48.6, 0.1], [-63, 48.4, 0.05], [-70, 55, 1.5], [-46, 51, 1.5], [-54, 53, 0.1], [-42, 64.6, 0.1]]);
  things.fence([-96, -74], [-100, -84], [-92, -94], [-76, -98]); things.fence([36, -87], [43, -90]); things.fence([49, -95], [53, -104]); things.fence([88, 72], [90, 82], [78, 88], [66, 84]);
  for (const p of trenchParts(TRENCHES)) { T(p.n, p.x, p.z, p.yaw, p.n === 'duckboard' ? {} : { h: top }); if (p.n === 'duckboard') things.items[things.items.length - 1].y += 0.04; }
  /* camps */ { const { us, de } = BASES; put('tent_su', [[us.x - 9, us.z + 8, 0.6], [us.x - 2, us.z + 13, 0.1], [us.x - 12, us.z - 22, 1.2], [us.x - 3, us.z - 27, 0.2], [de.x + 9, de.z - 8, 3.7], [de.x + 2, de.z - 13, 3.2], [de.x + 12, de.z + 22, 4.3], [de.x + 3, de.z + 27, 3.3]]); put('campfire', [[us.x - 8, us.z + 1, 0], [de.x + 8, de.z - 1, 1]]); put('crate_supply', [[us.x - 5, us.z - 19, 0.3], [de.x + 5, de.z + 19, 0.5]]); put('fueldrum', [[us.x + 4, us.z + 14], [de.x - 4, de.z - 14]]); put('pe_sakit', [[us.x + 14, us.z - 2, 1.5], [us.x + 13, us.z - 18, 1.7], [de.x - 14, de.z + 2, 1.5], [de.x - 13, de.z + 18, 1.7]]); }
  /* the corner between yard and bank, where one would only slide about */ things.stone('rockC', -28.8, -9.6, 1.9, 0.4); things.stone('rockA', -27.2, -10.6, 1.6, 2);
  // ---- telegraph line on the southern edge of the bank
  const poles: P2[][] = [[-136, -106, -74.5, -46.6, -27].map((x) => [x, 4.0] as P2), [66, 96, 124, 142].map((x) => [x, 4.0] as P2)];
  // ---- the trees
  const solid = (x: number, z: number, pad: number) => things.items.some((t) => { const k = BIG[t.n] ?? 2.2; return abs(t.x - x) < k + pad && abs(t.z - z) < k + pad; }), wood = (x: number, z: number) => {
    const i = land.index(x, z), o = land.open[i]; if (o >= 1 || land.wet[i]) return 0; const q = 4 * noise(x / 13, z / 13, 871) + 1.6 * noise(x / 5, z / 5, 872); let d = smoothstep(13, 19, z + 0.3 * q) * smoothstep(122, 112, abs(x) - 6 * smoothstep(40, 60, z)); d = max(d, smoothstep(150, 158, abs(x) + 0.5 * q), smoothstep(112, 120, -z + 0.5 * q) * 0.9, smoothstep(118, 126, abs(x)) * smoothstep(26, 38, abs(z) + 0.4 * q) * 0.9);
    /* fields: a few trees by the lane, the pond and on the rise */ if (z < -13 && d < 0.05) d = 0.045 + 0.10 * smoothstep(12, 4, dStream(x, z)) + 0.16 * smoothstep(-70, -88, z) * smoothstep(0.05, 0.4, noise(x / 17, z / 17, 873));
    for (const f of FLAGS) if (f.id !== 'halt') d *= 0.06 + 0.94 * smoothstep(13, 23, hypot(x - f.x, z - f.z) + 0.6 * q); for (const b of Object.values(BASES)) d *= smoothstep(16, 24, hypot(x - b.x, (z - b.z) * 0.8) + q); d *= smoothstep(3.0, 4.6, dRoad(x, z)) * smoothstep(1.1, 2.0, dTrail(x, z)); return d * (1 - o) * (0.75 + 0.35 * noise(x / 19, z / 19, 874));
  };
  const trees: Tree[] = [], C = 3.4, N = Math.floor(SIZE / C); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    let x = (i + r.range(0.08, 0.92)) * C - SIZE / 2, z = (j + r.range(0.08, 0.92)) * C - SIZE / 2; const a = r.next(), b = r.next(), u = r.next(), s = r.range(0.78, 1.2), t = r.range(0, 6.28); if (max(abs(x), abs(z)) > SIZE / 2 - 4) continue; /* planted in rows, as foresters do */ const rows = (x > -56 && x < -8 && z > 20 && z < 62) || (x > 14 && x < 48 && z > 60 && z < 98); if (rows) { x = (i + 0.5) * C - SIZE / 2 + 0.25 * (b - 0.5); z = (j + 0.5) * C - SIZE / 2 + 0.25 * (a - 0.5); }
    const far = max(abs(x) - 166, abs(z) - 128); if (a > wood(x, z) * (far > 20 ? 0.36 : rows ? 0.86 : 0.76) || solid(x, z, 1.4)) continue; const field = z < -13, kind: Species = field ? (b < 0.55 ? 'birchA' : u < 0.5 ? 'spruceB' : 'pineA') : rows ? (u < 0.8 ? 'spruceA' : 'spruceB') : b < 0.07 ? 'birchA' : u < 0.42 ? 'spruceA' : u < 0.72 ? 'spruceB' : u < 0.84 ? 'pineA' : 'spruceC';
    trees.push({ x, y: land.height(x, z) - 0.08, z, kind, scale: s, rot: t });
  }
  // ---- rocks, logs, stumps
  const cells = new Map<string, Tree[]>(); for (const t of trees) { const k = `${Math.floor(t.x / 6)},${Math.floor(t.z / 6)}`, l = cells.get(k); if (l) l.push(t); else cells.set(k, [t]); } const byTree = (x: number, z: number, d: number) => { for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const t of cells.get(`${Math.floor(x / 6) + a},${Math.floor(z / 6) + b}`) ?? []) if (abs(t.x - x) < d && abs(t.z - z) < d) return true; return false; };
  const sow = (n: string[], count: number, d: number, size: P2, where: (x: number, z: number) => number, gap = 0) => { let k = 0; for (let t = 0; t < count * 40 && k < count; t++) { const x = r.range(-164, 164), z = r.range(-124, 114); if (r.next() > where(x, z) || dRoad(x, z) < 3 || dTrail(x, z) < 1.8 || land.wet[land.index(x, z)] || (abs(z) < 14 && abs(x) < 118) || solid(x, z, 0.8) || byTree(x, z, d) || (gap && things.stones.some((s) => hypot(s.x - x, s.z - z) < gap))) continue; things.stone(r.pick(n), x, z, r.range(...size)); k++; } };
  sow(['rockA', 'rockB', 'rockC'], 90, 1.4, [0.9, 1.9], (_x, z) => (z > 14 ? 0.35 + 0.5 * smoothstep(80, 104, z) : z < -74 ? 0.3 : 0.05), 7); sow(['log'], 34, 3, [0.8, 1.1], (_x, z) => (z > 20 ? 0.8 : 0), 8); sow(['stump'], 60, 0.8, [0.8, 1.2], (x, z) => (hypot(x + 50, z - 57) < 34 ? 1 : z > 20 ? 0.15 : 0), 3.4);
  const banks = snowBanks(TRENCHES, (x, z) => land.height(x, z, top), (x, z) => land.height(x, z), noise); return (made = { land, things, roads, poles, trees, banks });
}
/** Floors that are not the ground: what lies over the hollows in the bank, stairs, upper storeys. Written by tests/penger_floors.test.ts. */
export const decks = floorsOf(floors as Floors);
export { clamp01, RUN };
// ------------------------------------------------------------------ ways to attack: flag, how much it is wanted, corners (x, z, height if not on the ground)
type Way = [string, number, ...[number, number, number?][]];
export const WAYS: Way[] = [
  /* the halt: along the rails, up the road, up the steps, through the passage, out of the breach */
  ['halt', 1.1, [-90, 2.8, TOP], [-40, 2.8, TOP], [-24, -5, TOP]], ['halt', 1.1, [90, -2.8, TOP], [62, -2.6, TOP], [45, 0], [28, 3, TOP]], ['halt', 1.2, [20, -62], [19, -40], [19, -20, TOP]], ['halt', 1.2, [10, 31], [10.1, 17], [10.1, 4, TOP]], ['halt', 1.1, [0, -40], [0, -18, 0.02], [6, -4.1, 0.9], [16, -4.1, TOP]], ['halt', 1.1, [0, 30], [0, 2, 0.02], [0, -10, 0.02], [-6, -12.4, 0.02], [-21, -12.4, TOP]],
  /* the farm */ ['farm', 1.7, [-84, 26], [-84, 0, 0.02], [-84, -36]], ['farm', 1.1, [-44, 24], [-44, 0, 0.02], [-44, -30], [-56, -48]], ['farm', 1.1, [0, -66], [-30, -66], [-54, -56]], ['farm', 1, [0, -98], [-34, -88], [-60, -80]], ['farm', 1, [-60, 2.8, TOP], [-69, -5, TOP], [-52, -14], [-58, -44]],
  /* the chapel: from the farm and from the mill along the foot of the hill, straight up from the lane, round behind it */ ['chapel', 1.2, [-56, -78], [-34, -88], [-14, -97]], ['chapel', 1.2, [47, -66], [40, -80], [26, -92]], ['chapel', 1.1, [0, -66], [2, -82]], ['chapel', 1, [-92, -78], [-60, -87], [-24, -108], [-6, -110]], ['chapel', 1, [96, -80], [54, -108], [22, -108]],
  /* the sawmill */ ['saw', 1.6, [-84, -30], [-84, 0, 0.02], [-82, 28], [-62, 48]], ['saw', 1.1, [-44, -26], [-44, 0, 0.02], [-43, 36], [-47, 46]], ['saw', 1.1, [4, 80], [-34, 76], [-44, 66]], ['saw', 1, [0, 31], [-34, 37], [-44, 48]], ['saw', 1, [-18, 89], [-60, 86], [-70, 72], [-66, 58]],
  /* the water mill */ ['mill', 1.3, [84, 26], [84, 0, 0.02], [84, -28], [66, -46]], ['mill', 1.1, [44, 24], [45, 0], [41, -34], [48, -46]], ['mill', 1.1, [0, -66], [30, -57], [46, -50]], ['mill', 1, [4, -98], [40, -80], [47, -66]], ['mill', 1, [78, 0, TOP], [75, -5, TOP], [57, -14], [56, -40]],
  /* the hunting lodge */ ['hunt', 1.3, [84, -30], [84, 0, 0.02], [84, 28], [78, 48]], ['hunt', 1.1, [44, -26], [45, 0], [40, 28], [52, 44]], ['hunt', 1.1, [4, 80], [28, 74], [52, 68]], ['hunt', 1, [0, 31], [44, 42], [58, 50]], ['hunt', 1, [28, 88], [76, 82], [74, 74]],
];
