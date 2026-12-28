import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import type { Post } from './honkajarvi';
import { Land, Things, noise, type Mark } from './Land';
import { floorsOf, type Floors } from './floors';
import floors from './marmo_floors.json';
import { LAMPS, under } from './marmoclay';
import { EDGE, RAIL, SIZE, STREAM, Y, bare, dStream, foot, waterAt, type P3 } from './marmoplan';
import { banks, beside, curve, rings, type P2 } from './shapes';
/** The Marble Mountain, Apuan Alps, April 1945: the land round the mountain and everything that stands on it. The mountain itself is in marmoclay.ts, the numbers both share in marmoplan.ts, the thoughts behind it in plans/marmo/plan.md. */
export { EDGE, SIZE };
const { abs, hypot, max } = Math;
export const BASES = { us: { x: -179, z: 30, yaw: -Math.PI / 2 + 0.1 }, de: { x: 179.5, z: -14, yaw: Math.PI / 2 } } as const;
export const FLAGS: Post[] = [
  { id: 'mill', name: 'The Saw Mill', x: -113, z: 25, side: 'us' }, { id: 'hall', name: 'The Marble Hall', x: -24, z: 4, side: 'none', y: Y.yard, high: 16, r: 14 }, { id: 'crown', name: 'The Crown Quarry', x: -15, z: -29, side: 'none', y: Y.top, low: 22, r: 15 },
  { id: 'pass', name: 'Chestnut Pass', x: -7, z: -106, side: 'none', r: 15 }, { id: 'viaduct', name: 'The Viaduct', x: 4, z: 83, side: 'none', r: 15 }, { id: 'village', name: 'San Rocco', x: 98, z: -4, side: 'de' },
];
// ------------------------------------------------------------------ ways on the ground
/** Roads a lorry can take: west and north round the mountain to the village, and along the stream. */
export const ROADS: P2[][] = [
  [[-206, 34], [-184, 31], [-160, 31], [-136, 40], [-112, 42], [-90, 34], [-76, 20]], [[-90, 34], [-94, 10], [-98, -24], [-90, -58], [-64, -86], [-34, -101], [4, -105], [38, -99], [66, -82], [84, -56], [94, -30], [98, -14]], [[4, -105], [-6, -90], [-17, -75]],
  [[97, 5], [94.4, 15], [94, 27], [90, 46], [74, 66], [48, 80], [20, 82], [4, 82], [-20, 82], [-52, 80], [-78, 62], [-86, 44], [-90, 34]], [[206, -16], [178, -14], [150, -10], [124, -6], [110, -4]],
];
/** Foot paths: behind the mill along the water, over the southern slope, through the woods in the north, up the terraces. */
export const PATHS: P2[][] = [
  [[-112, 42], [-104, 54], [-84, 92], [-60, 108], [-30, 113], [10, 119], [40, 113], [70, 106], [100, 84], [116, 58], [111, 38], [110, 17]], [[-98, -24], [-108, -60], [-88, -96], [-54, -120], [-12, -128], [30, -124], [66, -112], [98, -86], [111, -60], [110, -40], [109, -22]],
  [[92, -19], [84, -21.8], [74, -21.4], [64, -22], [54, -22]], [[90, 3], [75, 5], [63, 9], [53, 10]], [[52, 12], [54, 32], [48, 52], [28, 66], [5, 67]], [[5, 67], [-18, 65], [-46, 62], [-66, 54], [-76, 40]], [[54, -24], [54, -42], [44, -62], [22, -76], [-14, -78]], [[-18, -78], [-44, -78], [-68, -62], [-76, -44]], [[5, 67], [-2, 76], [4, 82]], [[27, -67], [25, -74], [18, -82], [6, -92]], /* through the wood of the charcoal burners */ [[-150, 4], [-152, -24], [-142, -52], [-122, -84], [-104, -94], [-88, -96]],
];
export const dRoad = beside(ROADS.map((l) => curve(l)), 14), dPath = beside(PATHS.map((l) => curve(l)), 14);
/** Banks of earth in front of both camps, so that nobody can be shot at from far away while he is still getting up. */
const SHELTER = banks([...rings(BASES.us, BASES.de, [[24, -90, -4], [24, 22, 104], [34, -10, 34]]), ...rings(BASES.de, BASES.us, [[25, -84, -10], [25, 12, 98], [36, 8, 34], [36, -34, -8]])], 3, 5.5, dRoad, dPath);
// ------------------------------------------------------------------ houses: name, x, z, where the front looks, radius of the level ground
type House = [string, number, number, number, number, number];
/** Where the stairs run in a house: across which axis, how far from the middle. */
const LANE: Record<string, ['x' | 'z', number][]> = { casa_t: [['z', -2.31], ['x', 2.31]], casa_a: [['x', -4.21]] };
/** Houses with an upper floor stand square to the grid on which the bots think, and so that a row of its cells runs up the middle of the stairs. */
const laned = (h: House): House => { let [n, x, z, a, b, k] = h; const q = Things.face(a, b), c = Math.cos(q), s = Math.sin(q), fit = (v: number, d: number) => v - (((((v + d + SIZE / 2) % 0.75) + 0.75) % 0.75) - 0.375); for (const [axis, u] of LANE[n] ?? []) { const dx = axis === 'x' ? u * c : u * s, dz = axis === 'x' ? -u * s : u * c; if (abs(dx) > 1) x = fit(x, dx); if (abs(dz) > 1) z = fit(z, dz); } return [n, x, z, a, b, k]; };
export const HOUSES: House[] = ([
 
  /* San Rocco: a square with a fountain, the church on its northern side, the tower house at the edge of the terraces, farms round about */ ['pieve', 100, -36, 0, 1, 11], ['casa_t', 82, -13, 1, 0, 6], ['casa_a', 80, 14, 1, 0, 8], ['casa_b', 119, -20, -1, 0.1, 7], ['casa_a', 119, 8, -1, 0, 8], ['casa_b', 102, 25, 0, -1, 7], ['casa_b', 73, -38, 1, 0.3, 7], ['casa_b', 134, 34, -1, -0.3, 7], ['casa_a', 72, 41, 0, 1, 8],
  /* the lanes behind the square: back doors look into the gardens */ ['casa_a', 119, -42, -1, 0, 8], ['casa_b', 135, -28, -0.3, 1, 7], ['casa_b', 136, 9, -1, 0, 7], ['casa_a', 120, 26, -1, 0, 8], ['casa_b', 84, 30.5, 1, -0.3, 7], ['casa_b', 96, -61, -0.8, 0.5, 7],
  /* the mill */ ['segheria', -116, 24, 1, 0, 16], ['casa_b', -90.4, 61, -0.2, -1, 7], ['casa_a', -136, 58, 0, -1, 8], ['casa_b', -138, 0, 1, 0.2, 7],
  /* the pass: huts of the charcoal burners, a wayside chapel */ ['lato', -13, -120, 0.3, 1, 5], ['aitta', 25, -93, -1, -0.4, 5], ['edicola', 4, -117, 0, 1, 4],
  /* the loading place behind the viaduct */ ['casa_b', 27, 123, -0.4, -1, 7],
] as House[]).map(laned);
/** Things round the flags and in the camps: name, x, z, turn, height of the floor (none = ground). */
const H = Math.PI / 2;
export const BITS: [string, number, number, number, number?][] = [
  /* the square */ ['fontana', 92, -6, 0.2], ['carrello', 108.5, 3, 0.5], ['sandbags', 88.5, 2.5, -1.2], ['sandbags', 104.5, -13, 0.3], ['sandbags', 110, 13.5, 0.8], ['penkki2', 99.4, 18.6, Math.PI], ['heinakuorma', 143, 27, 0.5], ['stapel', 111, -29, 0.2], ['well', 99, 34.4, 0.3], ['muro_a', 128, -14, 0.1], ['muro_a', 128, 0.4, 0.2], ['muro_a', 111, 18.4, H], ['muro_b', 111, 32, H + 0.1], ['muro_a', 97.6, 41, 0.3], ['muro_a', 71, -3.4, H + 0.1], ['muro_a', 72, -24, H - 0.1], ['muro_a', 87, -44, H + 0.2], ['muro_a', 129, -44, H], ['muro_b', 144, 20, H], ['muro_a', 127.6, 17, H], ['muro_b', 92, 9.4, 0.15], ['muro_b', 109, -4.4, H], ['aura', 124, -7, 0.6], ['tynnyri', 113.4, 13.6, 0], ['pihapoyta', 84.4, -21, 0.5],
  /* the mill: slabs waiting for the wagon, blocks waiting for the saw */ ['lastre', -98.5, 14, 0.2], ['lastre', -97.6, 27, 1.4], ['lastre', -101.4, 4.6, 1.2], ['blocco_a', -102, 34.6, 0.3], ['blocco_b', -99.6, 20.4, 1.1], ['blocco_a', -125.6, 41.8, 0.6], ['lastre', -128, 13, 0.2], ['blocco_b', -127.4, 27, 0.1], ['blocco_a', -110, 5, 1.2], ['stapel', -126, 4.6, 1.3], ['sandbags', -104.2, 45.6, 1.4],
  /* the sheepfold on the north-western meadow, walls of the pastures round it */ ['muro_a', -112, -77.6, 0], ['muro_a', -117.4, -72.6, H], ['muro_a', -106.6, -72.6, H], ['muro_b', -109.4, -67.4, 0], ['muro_a', -115, -67.4, 0], ['stapel', -114.6, -75.4, 0.1], ['muro_a', -98.4, -64.4, 0.7], ['muro_a', -128, -61, -0.4], ['muro_b', -122.6, -54, 0.5], ['muro_a', -104.6, -51, 1.2], ['muro_a', -133, -73, 1.3], ['heinakuorma', -125, -80.6, 0.8], ['muro_a', -104, -90, 0.2],
  /* the pass */ ['carbonaia', 13.5, -110.5, 0.6], ['carbonaia', -9.5, -98.6, 2.2], ['muro_a', -2, -111.4, 0.1], ['muro_a', 9.4, -98.6, 0.25], ['muro_b', 0.8, -97.7, -0.1], ['muro_a', -14.4, -107.4, 1.9], ['muro_a', 20.6, -104.4, 1.2], ['logpile', -20.4, -112.8, 0.4], ['logpile', 27.6, -108.4, 1.2], ['logpile', 13, -121, 0.2], ['stapel', 2.4, -103.4, 0.9],
  /* under the viaduct: a train that will not run any more, a lorry road between the piers */ ['carrello', 1, 76.8, 0.5], ['blocco_a', -3.4, 88, 0.4], ['blocco_b', 12.8, 78.6, 1.3], ['blocco_a', 14.4, 88.4, 0.7], ['blocco_a', -8.4, 78, 1.2], ['blocco_b', -14, 86, 0.2], ['blocco_a', 21, 78.6, 0.5], ['lastre', 1.6, 92.6, 0.2], ['sandbags', -6, 71.4, 0.1], ['sandbags', 16.4, 71.2, -0.2], ['blocco_b', 26, 88, 1.0], ['blocco_a', -24, 77, 0.8],
  /* on the rails */ ['carrello', 9.3, 111.6, -0.1, RAIL.y + 0.0], ['blocco_a', 14.6, 126, 0.4], ['blocco_a', 5, 126.6, 1.2],
  /* in front of the mountain and on top */ ['lizza', -70.6, 51.6, 2.4], ['derrick', 1.4, -8, -H, Y.top], ['lizza', -27.4, -12.4, 0.2, Y.top], ['lastre', -13.4, -20, 0.5, Y.top], ['lastre', -60.4, 22, 0.2],
  /* the wood of the charcoal burners behind the camp */ ['carbonaia', -139, -84, 1.1], ['stapel', -147, -64, 0.4], ['stapel', -129, -94, 1.2], ['stapel', -160, -46, 1.4], ['muro_a', -140, -40, 0.3], ['muro_b', -160, -28, 1.3], ['muro_a', -124, -104, 0.4],
  /* the American camp */ ['teltta_us', -190, 14, H], ['teltta_us', -190, 47, H], ['kuorma_us', -175, 18.6, 1.3], ['jeep', -172, 41, 1.9], ['crate_supply', -181.6, 41, 0.4], ['drums', -186, 21, 0.2], ['radio', -181, 20.4, 0.4], ['sandbags', -160, 22, H], ['sandbags', -158.6, 41, 1.4], ['blocco_b', -152.6, 18, 0.3], ['blocco_a', -154, 47, 1.1],
  /* the German camp */ ['tent_fi', 189, 5, -H], ['tent_fi', 190, -31, -H], ['fieldkitchen', 175.6, 3.6, 0.4], ['maptable', 180.4, -24, 0.3], ['radio', 183, 0, 0.3], ['crate_supply', 172.6, -25.6, 0.7], ['drums', 184.4, -21.6, 0.2], ['sandbags', 157, -21, H], ['sandbags', 156, 0.4, 1.7], ['nest', 142, 6, -H], ['heinakuorma', 148.6, -27, 0.7],
];
/** Rails out of the hall, through the tunnel, over the viaduct to the loading place. */
export const TRACK: readonly P3[] = [[-13, 3, 6.5], [-8.6, 3, 16.6], [-3.4, 4.2, 31], [1, 6.2, 46], [4, 7.95, 59], [RAIL.x0, RAIL.y, RAIL.z0]];
/** Blocks of marble: name, x, z, turn, height of the floor (none = ground). a = one, b = two on top of each other, c = a very big one. */
export const BLOCKS: [string, number, number, number, number?][] = [
  /* the yard: stacks with lanes between them, thickest in front of the hall */
  ['blocco_b', -66, 6, 0.1], ['blocco_c', -67, -3, 1.4], ['blocco_a', -73, 1, 0.5], ['blocco_b', -76, -10, 0.2], ['blocco_b', -72, -19, 1.2], ['blocco_a', -80, -4, 0.9], ['blocco_c', -84, 6, 0.1], ['blocco_b', -74, 14, 1.5], ['blocco_b', -70, 24, 0.3], ['blocco_a', -78, 27, 1.0], ['blocco_c', -84, 20, 1.35], ['blocco_b', -72, 34, 0.9], ['blocco_a', -82, 38, 0.4], ['blocco_b', -88, -14, 0.8], ['blocco_a', -82, -26, 0.2], ['blocco_b', -74, -34, 1.4], ['blocco_c', -84, -40, 0.4], ['blocco_a', -90, -4, 1.3], ['blocco_a', -64, 15, 0.2],
  /* fallen from the slide: the southern slope on both sides of the viaduct */ ['blocco_b', -62, 70, 0.4], ['blocco_a', -54, 66, 1.2], ['blocco_c', -46, 73, 0.3], ['blocco_a', -38, 68, 0.8], ['blocco_b', -34, 77, 1.5], ['blocco_a', -52, 84, 0.2], ['blocco_a', -40, 88, 1.0], ['blocco_b', -26, 92, 0.5], ['blocco_a', -66, 82, 1.4], ['blocco_a', 31, 73, 0.3], ['blocco_b', 38, 66, 1.1], ['blocco_a', 44, 76, 0.6], ['blocco_c', 36, 88, 1.3], ['blocco_a', 54, 70, 0.9], ['blocco_a', 51, 87, 0.1], ['blocco_b', 63, 62, 0.5],
  /* the hall */ ['blocco_b', -31, 11, 0.2, 3], ['blocco_a', -20, 13, 1.1, 3], ['blocco_c', -18, 2, 0.05, 3], ['blocco_a', -30, -4, 0.7, 3], ['blocco_b', -40, -7, 1.5, 3], ['blocco_a', -42, 14, 0.4, 3], ['carrello', -9.4, 14.6, 0.41, 3], ['blocco_a', -7, -1, 0.3, 3], ['blocco_a', -24, -7, 1.45, 3],
  /* between them: a ring of sandbags round the flag with gaps to all sides, racks of slabs, the sledge in the mouth, a corner of supplies under the gallery */ ['sandbags', -29.4, 5, H, 3], ['sandbags', -25, 9, 0.15, 3], ['sandbags', -21.6, -2.6, 0.1, 3], ['lizza', -44.6, 4.4, 1.35, 3], ['lastre', -34, 17.4, H, 3], ['lastre', -12.6, -4.4, 0.2, 3], ['lastre', -33.4, -8.6, 0.1, 3], ['blocco_b', -14.6, 18.6, 0.2, 3], ['blocco_a', -38.6, 19.4, 1.3, 3], ['blocco_b', -10.6, 6.4, 1.5, 3], ['crate_supply', -4.6, -7.4, 0.3, 3], ['drums', -8.6, -8.4, 0.2, 3], ['blocco_a', -47, -4.6, 0.2, 3], ['scarto_a', -33.4, -1.4, 1.42, 3], ['scarto_b', -40.6, 9.6, 0.12, 3], ['scarto_b', -9.8, 2.9, 1.5, 3],
  /* lower bench */ ['blocco_a', -58, -14, 1.5, 10], ['blocco_a', -57, -24, 0.1, 10], ['blocco_b', -56, -36, 1.4, 10], ['blocco_a', -58, 17, 1.5, 10], ['blocco_b', -57, 40, 0.3, 10],
  /* upper bench */ ['blocco_a', -46.4, -22, 1.5, 17], ['blocco_a', -46, -8, 1.4, 17], ['blocco_b', -44, 0, 0.1, 17], ['blocco_a', -46, 22, 1.5, 17], ['blocco_a', -42, 30, 0.4, 17],
  /* the top */ ['blocco_b', -31, -20, 0.2, 25], ['blocco_a', -34, -33, 1.5, 25], ['blocco_c', -26, -34, 1.2, 25], ['blocco_b', -14, -40, 0.3, 25], ['blocco_a', -5, -37, 1.0, 25], ['blocco_c', 5, -33, 0.2, 25], ['blocco_b', 9, -23, 1.45, 25], ['blocco_a', 13, -30, 0.6, 25], ['blocco_a', 9, -14.6, 0.3, 25], ['blocco_b', 7, -1.4, 1.3, 25], ['blocco_a', -20, -24, 0.1, 25], ['blocco_a', -24, -2, 1.4, 25], ['blocco_a', 1, -20, 1.5, 25], ['blocco_a', -35, -14, 1.5, 25],
  /* walls of waste stone: each way up has one that covers whoever arrives, and one from which it is watched */ ['scarto_a', -31.4, -26.4, H, 25], ['scarto_a', -20.6, -38.8, 0.12, 25], ['scarto_b', -9.6, -31.6, H, 25], ['scarto_a', -26.4, -16, 0.08, 25], ['scarto_b', -20.4, -16.4, H, 25], ['scarto_a', 3.6, -26.6, 1.2, 25], ['scarto_b', 12, -19.4, H, 25], ['scarto_a', 13.4, -8.6, 0.3, 25], ['scarto_b', -22.4, 1.4, 0.1, 25], ['scarto_b', -30, -44, H, 25], ['scarto_a', 6.4, -40.4, 1.35, 25], ['scarto_a', 14.6, -38, 0.15, 25],
  ['lastre', -36, -39.6, 1.45, 25], ['lastre', -10, -20.6, 0.15, 25], ['lastre', 18.6, -26, H, 25], ['lizza', 1, -12.6, 1.4, 25], ['blocco_b', -14.4, -47, 0.1, 25], ['blocco_c', 17.6, -1, 0.2, 25], ['blocco_b', -5.4, 2, 0.2, 25], ['scarto_b', -16.4, -33.8, 0.1, 25], ['sandbags', -11.4, -25.2, -0.5, 25], ['crate_supply', -3.6, -33.4, 0.5, 25], ['drums', 8.4, -37.6, 0.3, 25],
];
export interface Marmo { land: Land; things: Things; tracks: { marks: Mark[]; half: number }[] }
let made: Marmo | null = null;
export function marmo(): Marmo {
  if (made) return made; const land = new Land(SIZE, true), r = new Rng(1911), things = new Things(land, r), F = Things.face, T = things.add.bind(things), tracks: Marmo['tracks'] = [];
  land.each((x, z, i) => { land.h[i] = bare(x, z) + SHELTER(x, z); });
  /* olive terraces: steps of a good metre, shallow enough at their edge to climb */ land.each((x, z, i) => { const k = smoothstep(51, 56, x) * smoothstep(96, 84, x) * smoothstep(-60, -50, z) * smoothstep(48, 40, z); if (k <= 0) return; const s = 1.25, y = land.h[i] / s, q = Math.floor(y); land.h[i] = lerp(land.h[i], s * (q + smoothstep(0.72, 1, y - q)), k); });
  land.flat(-92, -48, -58, 48, Y.yard, 9); land.brook(STREAM.filter((_, i) => i % 3 === 0).map(([x, z]) => [x, z, { w: 3.1, b: 3 }]), waterAt, (x, z) => 0.34 + 0.12 * noise(x / 7, z / 7, 731));
  const road = (l: readonly P2[], half: number, grade: number, y: Record<number, number> = {}) => { const marks = land.road(l.map(([x, z], i) => [x, z, y[i] === undefined ? {} : { y: y[i] }]), { half, grade, soft: 3, clear: 1.6, surface: 6 }); tracks.push({ marks, half }); };
  land.flat(88, -20, 110, 12, 7.2, 8); for (const [, x, z, , , k] of HOUSES) land.pad(x, z, k, 0, 0.5);
  road(ROADS[0], 2.2, 0.14, { 6: Y.yard }); road(ROADS[1], 2.1, 0.17); road(ROADS[2], 2, 0.24, { 2: 19.6 }); road(ROADS[3], 2, 0.17); road(ROADS[4], 2.2, 0.14); road(PATHS[0], 1, 0.3); road(PATHS[1], 1, 0.3); road(PATHS[2], 1, 0.42, { 3: 13.1 }); road(PATHS[3], 1, 0.42, { 3: 9.2 }); road(PATHS[4], 1, 0.34, { 0: 9.2, 4: 8 }); road(PATHS[5], 1, 0.3, { 0: 8 }); road(PATHS[6], 1, 0.36, { 0: 13.1 }); road(PATHS[7], 1, 0.36); road(PATHS[8], 1, 0.45, { 0: 8 }); road(PATHS[9], 1, 0.4); road(PATHS[10], 1, 0.3);
  /* level ground under every block and wall on a slope */ for (const [n, x, z, , y] of [...BLOCKS, ...BITS]) if (y === undefined && /^(blocco|carrello|lastre|muro|carbonaia)/.test(n) && (z > 48 || z < -40)) land.pad(x, z, n === 'muro_a' || n === 'carrello' ? 2.6 : 2.1, 0, 0.6);
  /* in front of the tunnel and behind the viaduct the ground is as high as the rails */ for (const [x, z] of [[RAIL.x0, RAIL.z0 + 1], [RAIL.x1, RAIL.z1 + 2]]) land.each((a, b, i) => { const d = hypot(max(0, abs(a - x) - 3), max(0, abs(b - z) - 2)); if (d < 3) land.h[i] = lerp(RAIL.y, land.h[i], smoothstep(0.3, 3, d)); });
  // ---- what the ground is made of
  land.each((x, z, i) => {
    const d = dStream(x, z), n = noise(x / 6, z / 6, 741), m = noise(x / 2.7, z / 2.7, 742), e = foot(x, z), y = land.h[i], sx = land.height(x + 1, z) - land.height(x - 1, z), sz = land.height(x, z + 1) - land.height(x, z - 1), steep = hypot(sx, sz) / 2; let s: SurfaceId = 5;
    const yard = x < -50 && x > -96 + 3 * n && abs(z) < 52 + 4 * n, tip = Math.max(0, 1 - hypot((x + 58) / 22, (z - 68) / 20)), scree = z < -60 && e > -14 - 5 * n && e < 1 && z > -96;
    if (land.wet[i]) s = 9; else if (dRoad(x, z) < 1.9 + 0.35 * m || dPath(x, z) < 0.8 + 0.35 * m) s = 6; else if (yard || tip > 0.1 + 0.1 * n || scree || (abs(x - 5) < 5 && z > 58 && z < 70)) s = 17; else if (steep > 0.9) s = 4; else if (d < 7 + 2 * n && y < waterAt(x) + 1) s = 9; else if (wood(x, z) > 0.35) s = 14; else if (n > 0.45) s = 10; land.surf[i] = s;
  });
  /* under the mountain the ground gives way */ land.each((x, z, i) => { const y = under(x, z, land.h[i]); if (y < land.h[i]) { land.h[i] = y; land.open[i] = 1; land.surf[i] = 17; } });
  // ---- everything that stands on it
  for (const [n, x, z, a, b] of HOUSES) T(n, x, z, F(a, b)); for (const [n, x, z, yaw, y] of BLOCKS) T(n, x, z, yaw, y === undefined ? {} : { y }); for (const [n, x, z, yaw, y] of BITS) T(n, x, z, yaw, y === undefined ? {} : { y }); T('viadotto', (RAIL.x0 + RAIL.x1) / 2, (RAIL.z0 + RAIL.z1) / 2, F(RAIL.x1 - RAIL.x0, RAIL.z1 - RAIL.z0), { y: RAIL.y });
  /* sleepers and rails, six metres at a time, up the slope of the tunnel; a wagon stands half way */ { const seg = TRACK.slice(1).map((b, i) => { const a = TRACK[i]; return { a, d: [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l: hypot(b[0] - a[0], b[2] - a[2]) }; }), all = seg.reduce((s, q) => s + q.l, 0), n = Math.round(all / 6); for (let i = 0; i < n; i++) { let t = ((i + 0.5) * all) / n, k = 0; while (k + 1 < seg.length && t > seg[k].l) t -= seg[k++].l; const { a, d, l } = seg[k], q = t / l; things.items.push({ n: 'binario', x: a[0] + d[0] * q, y: a[1] + d[1] * q, z: a[2] + d[2] * q, yaw: F(d[0], d[2]), pitch: 0, roll: -Math.atan2(d[1], l) }); if (i === 7) things.items.push({ n: 'carrello', x: a[0] + d[0] * q, y: a[1] + d[1] * q, z: a[2] + d[2] * q, yaw: F(d[0], d[2]), pitch: 0, roll: -Math.atan2(d[1], l) }); } }
  for (const [x, y, z] of LAMPS) T('lampada', x, z, 0.4, { y });
  /* walls of dry stone hold up the terraces, with gaps where they have fallen */ { const s = 1.25; for (let z = -57; z < 47; z += 6.1) for (let x = 50, q = Math.floor(bare(x, z) / s); x < 95; x += 0.25) { const p = Math.floor(bare(x, z) / s); if (p === q) continue; q = p; const gx = bare(x + 1.5, z) - bare(x - 1.5, z), gz = bare(x, z + 1.5) - bare(x, z - 1.5), g = hypot(gx, gz) / 3; if (g < 0.06 || dRoad(x, z) < 6.5 || dPath(x, z) < 4.2 || foot(x, z) > -4 || r.next() < 0.36 || things.items.some((t) => hypot(t.x - x, t.z - z) < (HOUSES.some((h) => h[0] === t.n) ? 9 : 4))) continue; const tx = -gz / hypot(gx, gz), tz = gx / hypot(gx, gz), ys = [-2, -1, 0, 1, 2].map((q) => land.height(x + tx * q, z + tz * q)); if (max(...ys) - Math.min(...ys) > 0.8) continue; T(r.chance(0.75) ? 'muro_a' : 'muro_b', x, z, F(-gx, -gz)); } }
  return (made = { land, things, tracks });
}
/** Chestnut woods in the north and on the mountains round about, 0 to 1. */
export const wood = (x: number, z: number) => { const q = 5 * noise(x / 13, z / 13, 751) + 2 * noise(x / 5, z / 5, 752); let w = smoothstep(-74, -84, z + q) * smoothstep(96, 84, abs(x) + q); w = max(w, /* the wood of the charcoal burners fills the corner behind the American camp: a hidden way to the pass */ 0.92 * smoothstep(-34, -48, z + q) * smoothstep(-106, -118, x + q) * smoothstep(9, 16, hypot(x + 114, z + 72)), smoothstep(-112, -122, z + q), smoothstep(128, 138, z + q), smoothstep(196, 206, abs(x) + q)); w *= smoothstep(-13, -17, foot(x, z)); return w * clamp01((dRoad(x, z) - 3) / 3) * smoothstep(4, 12, dStream(x, z)); };
export const level = (x: number, z: number) => { const { land } = marmo(); return land.tide?.[land.index(x, z)] ?? DRY; };
/** Every floor that is not the ground: hall, tunnels, benches, the top, the viaduct, upper storeys. Written by tests/marmo_floors.test.ts. */
export const decks = floorsOf(floors as Floors);
// ------------------------------------------------------------------ ways to attack: flag, how much it is wanted, corners (x, z, height if not on the ground)
type Way = [string, number, ...[number, number, number?][]];
export const WAYS: Way[] = [
  /* into the hall: the big mouth, the door on the bench, the rail tunnel, the old drift, the stair in the shaft */
  ['hall', 1.2, [-74, 6], [-54, 8, 3], [-44, 10, 3]], ['hall', 1, [-68, -8], [-54, -2, 3], [-44, -2, 3]], ['hall', 1, [-63.3, -10], [-63.3, -28, 10], [-54, -26, 10], [-47, -12.5, 10], [-25, -9.6, 7]], ['hall', 0.9, [-50, 58], [-54.4, 44, 9], [-41, 39, 9.4], [-39, 20, 3]], ['hall', 1.1, [5, 66, 8], [1, 46, 6.2], [-7, 19, 3]], ['hall', 1.2, [56, 10], [36, 12, 7.4], [19, 7, 5], [-4, 12, 3]], ['hall', 0.8, [-13.4, -3.4, 25], [-3.4, -4, 20], [-4, -12.6, 15], [-17, -12.4, 10], [-25, -9.6, 7]],
  /* onto the top: the slide, the steps, the cutting, the mule steps, the spine, up the shaft */
  ['crown', 1.1, [-65, 45], [-54.6, 29.2, 10], [-43, 11.7, 17], [-32, -5, 25]], ['crown', 1.1, [-63.3, -28, 10], [-49.6, -18, 10], [-47, -33, 17], [-39.6, -44, 17], [-37, -27, 25]], ['crown', 1.1, [-17, -76], [-21, -60, 22.6], [-22, -44, 25]], ['crown', 1.2, [56, -22], [31, -19, 21.4], [16, -18, 25]], ['crown', 0.9, [-19, 65], [-24, 38, 15.4], [-11, 3, 25]], ['crown', 0.8, [-25, -9.6, 7], [-17, -12.4, 10], [-4, -12.6, 15], [-3.4, -4, 20], [-14, -3.4, 25]],
  ['crown', 1, [28, -70], [27, -60, 19.4], [13, -41, 25]], ['crown', 0.9, [-46, -69], [-44, -50, 17], [-39.6, -44, 17], [-37, -27, 25]],
  /* the viaduct: road under the arches, ledge beside the rock, southern slope, out of the tunnel, down the spine */
  ['viaduct', 1.1, [-52, 80], [-22, 82]], ['viaduct', 1, [-46, 62], [-18, 65]], ['viaduct', 1, [-60, 108], [-10, 115]], ['viaduct', 0.9, [-7, 19, 3], [1, 46, 6.2], [5, 66, 8]], ['viaduct', 1.1, [48, 80], [24, 82]], ['viaduct', 1, [54, 32], [28, 66]], ['viaduct', 1, [70, 106], [30, 114]], ['viaduct', 0.8, [-39, 20, 3], [-41, 39, 9.4], [-54.4, 44, 9], [-50, 58], [-20, 65]], ['viaduct', 0.7, [-11, 3, 25], [-24, 38, 15.4], [-19, 65]],
  /* the pass: road, scree under the rock, woods, down from the cutting */
  ['pass', 1.1, [-64, -86], [-34, -101]], ['pass', 1, [-68, -62], [-44, -78], [-18, -84]], ['pass', 1.2, [-152, -24], [-140, -56], [-104, -94], [-54, -120], [-14, -126]], ['pass', 1.1, [66, -82], [38, -99]], ['pass', 1, [54, -42], [44, -62], [22, -78]], ['pass', 1, [98, -86], [66, -112], [30, -123]], ['pass', 0.8, [-22, -44, 25], [-17, -76]], ['pass', 0.7, [13, -41, 25], [27, -60, 19.4], [24, -80]],
  /* the mill */ ['mill', 1, [-76, 4], [-94, 10]], ['mill', 1, [-78, 60], [-98, 48]], ['mill', 1, [-96, -30], [-106, 0]], ['mill', 0.7, [-84, 92], [-116, 74], [-130, 48]],
  /* the village */ ['village', 1, [56, 10], [74, 8]], ['village', 1, [56, -22], [76, -18]], ['village', 1, [84, -56], [94, -26]], ['village', 1, [74, 66], [94, 44], [98, 20]], ['village', 0.7, [120, 56], [126, 14]], ['village', 0.7, [118, -52], [126, -10]],
];
export type { P3 };
