import { floorsOf, type Floors } from './floors';
import floors from './shanghai_floors.json';
import { noise } from './Land';
import type { Post } from './honkajarvi';
import { Town, type P2, type Square, type Street } from './Town';
/** Shanghai, October 1937, the last light of an evening after rain. A great warehouse stands with its feet in the Suzhou Creek and closes the way along the water: whoever wants to pass goes through it, over it, below it by the boats, or behind it by the godown road. In the north-west lie the lanes with their stone gates, in the north what fire has left of more lanes, in the west a bank, in the east a tea house and the bridge. Across the creek begins another city that nobody can reach. x = east, z = south; the streets lie at height 0. */
export const SIZE = 320;
export const EDGE = [-72, -68, 72, 41] as const;
/** The bots' map ends here: on the creek side already at the outermost boats, except on the bridge. */
export const RIM = [-70, -62.5, 70, 38] as const;
/** Heights: water, landing, cellar, street, hall, first and second storey, roof. */
export const Y = { water: -3.6, boat: -2.9, cellar: -2.8, hall: 1.0, one: 5.8, two: 9.8, roof: 13.8 } as const;
/** Middle of the warehouse and half its size. */
export const HOUSE = { x: 0, z: 14, hw: 24, hd: 12 } as const;
export const BASES = { jp: { x: -56, z: -60, yaw: Math.PI }, cn: { x: 58, z: -46, yaw: Math.PI / 2 } } as const;
export const FLAGS: Post[] = [
  { id: 'gate', name: 'The Stone Gate', x: -51, z: -31, side: 'jp', r: 11 }, { id: 'bank', name: 'The Bank', x: -44, z: 4, side: 'none', r: 11 }, { id: 'hall', name: 'The Loading Hall', x: 0, z: 11, y: Y.hall, side: 'none', r: 14 },
  { id: 'roof', name: 'The Roof', x: 6, z: 19, y: Y.roof, low: Y.two + 1, side: 'none', r: 13 }, { id: 'landing', name: 'The Landing', x: 2, z: 32, y: Y.boat, side: 'none', r: 13 }, { id: 'tea', name: 'The Tea House', x: 48, z: 6, side: 'cn', r: 11 },
];
export interface Put { n: string; x: number; z: number; yaw: number; y?: number; pitch?: number; roll?: number }
/** Middle of the bank. */
export const BANK = { x: -44, z: 3.5 } as const;
/** Middle of the tea house. */
export const TEA = { x: 49.9, z: 10.5 } as const;
/** Yaw for a front that looks north, east, south, west. */
export const N = Math.PI, E = Math.PI / 2, S = 0, W = -Math.PI / 2;
/** Rows of lane houses: model, middle, which way their gates look. */
export const ROWS: [n: string, x: number, z: number, yaw: number][] = [['lilong_b', -56, -44.85, N], ['lilong_c', -58.5, -30.35, S], ['lilong_a', -56, -15.75, N], ['lilong_r', -32, -44.85, N], ['lilong_a', -32, -30.35, S], ['lilong_b', -32, -15.75, N], ['lilong_x', -6, -44.9, N], ['lilong_r', -6, -30.5, S], ['lilong_x', -6, -16.5, N], ['lilong_r', 16, -44, S], ['lilong_x', 16, -28, N]];
const { x: hx, z: hz, hw, hd } = HOUSE, QUAY = hz + hd;
/** The pit of the alley stair that leads down to the cellar door. */
const PIT = { x0: hx - hw - 2.9, z0: 1.4, z1: 8.4 } as const;
const COAST: P2[] = [[-220, -220], [220, -220], [220, QUAY], [hx + hw, QUAY], [hx + hw, hz - hd], [hx - hw, hz - hd], [hx - hw, PIT.z0], [PIT.x0, PIT.z0], [PIT.x0, PIT.z1], [hx - hw, PIT.z1], [hx - hw, QUAY], [-220, QUAY]], FAR: P2[] = [[-220, 66], [220, 66], [220, 220], [-220, 220]];
const rect = (x0: number, x1: number, z0: number, z1: number): P2[] => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
const STREETS: Street[] = [
  { pts: [[-150, 19.4], [-24, 19.4]], half: 3.6, walk: [1.8, 0] }, { pts: [[24, 21.4], [150, 21.4]], half: 3, walk: [1.2, 0] }, { pts: [[-31, -4], [36, -4]], half: 3.4, walk: [1.4, 0], stone: 'cobble' }, { pts: [[30, -150], [30, -2]], half: 3.1, walk: 1.7 }, { pts: [[30, -4], [30, 20]], half: 3.4, walk: 0.8 }, { pts: [[-29.5, -4], [-29.5, 18]], half: 1.5, stone: 'cobble' }, { pts: [[64, -150], [64, 21]], half: 2.8, walk: 1.3 }, { pts: [[31, -9], [64, -9]], half: 2, walk: 0.8, stone: 'cobble' }, { pts: [[4.5, -60], [4.5, -6]], half: 1.5, stone: 'cobble' }, { pts: [[-19, -56], [-19, -6]], half: 1.4, stone: 'cobble' }, { pts: [[-62.5, -8], [-62.5, 18]], half: 3, walk: 1.2 },
  { pts: [[-150, 71], [150, 71]], half: 3.4, walk: 1.4 },
];
const SQUARES: Square[] = [{ poly: rect(-46, -42, -52, -6), stone: 'slab' }, { poly: rect(-68, -20.5, -24.5, -21.5), stone: 'slab' }, { poly: rect(-68, -20.5, -39, -36), stone: 'slab' }, { poly: rect(-51, -46, -36, -24.5), stone: 'slab', turn: 0.6 }, { poly: rect(-68, -31, -10, -6.5), stone: 'slab' }, { poly: rect(-70, 26, -62, -50.5), stone: 'cobble' }, { poly: rect(38, 60, -5.6, 5.8), stone: 'cobble', turn: 0.2 }, { poly: rect(38, 57, -40, -18), stone: 'slab' }];
const land = () => 0;
const plan = () => new Town({ size: SIZE, water: Y.water, land, bed: (x, z) => Y.water - 1.05 + 0.18 * noise(x / 6, z / 6, 31), seed: 37, shores: [{ poly: COAST, wide: 1.2 }, { poly: FAR, wide: 2 }], streets: STREETS, squares: SQUARES, ground: (x, z) => (noise(x / 6, z / 6, 13) > 0.1 ? 5 : 6), gaps: [],
  /* the pond of the tea garden is a sheet of rain on cobbles that never dries */ pools: [[45, -0.6, 5.2, 1.4], [49.5, -0.4, 5.4, 1.4], [53.5, -0.8, 4.6, 1.4], [-40, 20, 3.4], [-60, 17.6, 2.6], [30, -30, 2.6], [10, -5, 2.6], [40, 22, 3], [56, 20.6, 2.4], [30, 10, 2.4], [-44, -23, 1.8], [-48, -30, 1.8], [-12, -56, 2.6], [64, -20, 2.4]] });
/** Goods and sacks in the warehouse, in its own coordinates: u to the east, v to the north, floor, model, turn. */
const STORE: [n: string, u: number, v: number, y: number, yaw: number][] = [
  /* loading hall */ ['paalit_b', -12.6, 3.4, Y.hall, 0.05], ['paalit_b', -14.2, -5.4, Y.hall, 1.6], ['teet_b', 3.4, 7.4, Y.hall, 0.1], ['paalit_a', 6.4, 1.8, Y.hall, 1.5], ['paalit_a', -5.4, -4.0, Y.hall, 0.1], ['teet_a', 12.4, -4.4, Y.hall, 0.3], ['paalit_b', 13.4, 4.2, Y.hall, 1.62], ['sakit_a', -18.6, 7.6, Y.hall, 0.4], ['sakit_b', -0.6, 0.8, Y.hall, N], ['teet_c', -6.8, 9.6, Y.hall, 0.7], ['karry', 6.2, 10.0, Y.hall, 1.4], ['sakit_a', 18.2, -1.6, Y.hall, 1.4], ['paalit_c', 19.0, 9.6, Y.hall, 0.2], ['teet_a', -19.4, -9.6, Y.hall, 0.2], ['paalit_a', 2.4, -5.8, Y.hall, 0.9], ['sakit_c', 9.0, 9.2, Y.hall, 0.15],
  /* first storey */ ['paalit_b', -13.0, 9.0, Y.one, 0.04], ['paalit_b', 12.6, -1.0, Y.one, 1.55], ['paalit_b', -15.4, -4.6, Y.one, 1.58], ['sakit_a', -7.6, 3.0, Y.one, E], ['sakit_a', 0, -1.4, Y.one, 0], ['teet_b', 7.6, 8.4, Y.one, 0.2], ['teet_a', -3.0, -9.0, Y.one, 0.4], ['sakit_b', -19.6, 6.0, Y.one, -E], ['paalit_a', 17.6, 5.4, Y.one, 0.2], ['sakit_c', 15, 10.8, Y.one, 0], ['sakit_c', -3, 10.8, Y.one, 0], ['paalit_a', 1.6, -4.8, Y.one, 1.3], ['paalit_c', 18.4, -8.4, Y.one, 0.5], ['teet_c', -9.0, -2.0, Y.one, 0.2],
  /* second storey, burnt: what was carried up later */ ['sakit_a', -7.8, 3.2, Y.two, E], ['sakit_c', -9, -10.8, Y.two, 0], ['sakit_c', 3, -10.8, Y.two, 0], ['sakit_a', 9.0, -2.4, Y.two, 1.2], ['sakit_c', -15, 10.8, Y.two, 0], ['sakit_b', 17.8, -4.6, Y.two, 1.9], ['teet_a', -3.6, -4.6, Y.two, 0.3], ['paalit_a', -14.6, -6.6, Y.two, 1.4], ['paalit_a', 1.0, 8.6, Y.two, 0.2],
  /* roof */ ['sakit_u', 2.6, -5.4, Y.roof, -E], ['sakit_a', 9.6, -1.8, Y.roof, 1.1], ['sakit_a', -8.4, -4.4, Y.roof, 1.45], ['teet_a', -13.6, -9.2, Y.roof, 0.2], ['sakit_c', 18.6, -9.6, Y.roof, 0], ['sakit_a', -15.6, 4.2, Y.roof, 0.2], ['sakit_b', 1.2, 8.2, Y.roof, 0.3], ['paalit_c', 5.8, -9.6, Y.roof, 0.6], ['paalit_c', -3.8, -9.0, Y.roof, 0.1],
  /* cellar */ ['teet_b', -18.6, 8.6, Y.cellar, 0.1], ['paalit_a', -8.4, 5.6, Y.cellar, 1.5], ['sakit_a', 2.6, 1.4, Y.cellar, 0.3], ['teet_a', 6.2, 8.6, Y.cellar, 0.5], ['paalit_b', 15.4, 8.4, Y.cellar, 0.05], ['ruukut', -15, -9.6, Y.cellar, 0.4], ['ruukut', -21.4, -8.2, Y.cellar, 2], ['sakit_c', 15.6, -5.0, Y.cellar, 1.3], ['paalit_c', 3.4, -9.4, Y.cellar, 0.4], ['teet_c', 10.0, 2.6, Y.cellar, 0.9],
];
/** Boats that lie side by side along the quay, bow to the wall: one walks across them from the bank's steps to the landing and on to the eastern quay. */
export const BOATS: [x: number, z: number, kind: 'a' | 'b'][] = [[-34.7, 32.0, 'b'], [-32.6, 32.3, 'a'], [-30.5, 32.0, 'b'], [-28.4, 32.4, 'a'], [-26.3, 32.1, 'b'], [-24.2, 32.3, 'b'], [-22.1, 32.4, 'a'], [-20.0, 32.3, 'b'], [-17.9, 32.6, 'a'], [-15.8, 32.3, 'b'], [-13.7, 32.5, 'a'], [-11.6, 32.4, 'b'], [31.3, 32.0, 'b'], [33.4, 32.2, 'a'], [35.5, 32.0, 'b'], [37.6, 32.2, 'b']];
/** Closed houses all round: model, middle, yaw. Nobody gets past them. */
const BACKS: [n: string, x: number, z: number, yaw: number][] = [['tausta_c', -62, -66, S], ['tausta_a', -42, -66, S], ['tausta_c', -22, -66, S], ['tausta_a', -2, -66, S], ['tausta_c', 16, -66, S], ['tausta_b', 45, -66, S], ['tausta_d', 65, -66, S], ['tausta_b', 73, -52, W], ['tausta_d', 73, -32, W], ['tausta_a', 73, -12, W], ['tausta_b', 73, 7, W], ['tausta_a', -73, -52, E], ['tausta_a', -73, -32, E], ['tausta_c', -73, -12, E], ['tausta_b', -73, 5, E]];
export interface ShanghaiMap { town: Town; things: Put[] }
let made: ShanghaiMap | null = null;
export function shanghai(): ShanghaiMap {
  if (made) return made; const town = plan(), things: Put[] = [], T = (n: string, x: number, z: number, yaw = 0, y?: number, pitch = 0, roll = 0) => { things.push({ n, x, z, yaw, y, pitch, roll }); };
  T('cangku', hx, hz, S, 0); T('cangku_ulko', hx, hz, S, 0); T('vesisailio', 14.5, 20.5, 0.3, Y.roof); T('kattokyltti', -14.6, 5.2, N, Y.roof); T('yinhang', BANK.x, BANK.z, S, 0); T('chalou', TEA.x, TEA.z, S, 0);
  for (const [n, x, z, yaw] of ROWS) T(n, x, z, yaw, 0); for (const [n, x, z, yaw] of BACKS) T(n, x, z, yaw, 0); for (const [n, u, v, y, yaw] of STORE) T(n, hx + u, hz - v, yaw, y);
  /* stairs down to the water, the boats, the bridge */ T('kellariporras', hx - hw, 7, S, 0); T('laituriporras', -41, QUAY, S, 0); T('laituriporras', 32, QUAY, S, 0); T('lotja', 22.4, 32.7, S, Y.water); T('terassilta', 64, QUAY, S, 0); BOATS.forEach(([x, z, k], i) => T(`sampan_${k}`, x, z, (i % 3 ? 1 : -1) * E + ((i * 7) % 5 - 2) * 0.012, Y.water)); T('sampan_a', -3.2, 27.55, 0.02, Y.water); T('sampan_b', -3.1, 21.9, E, Y.water);
  for (const [x, z, k, yaw] of [[-52, 62.6, 'a', 0.1], [-43, 62.9, 'a', -0.1], [-20, 62.4, 'b', 0.05], [6, 62.8, 'a', 0.02], [27, 62.3, 'a', -0.06], [48, 62.7, 'b', 0.1], [-31, 55, 'a', 0.5], [40, 51, 'a', -0.7]] as const) T(`sampan_${k}`, x, z, yaw, Y.water);
  /* mouths of the lanes */ T('longtang', -44, -10.3, S, 0); T('longtang_b', -44, -50.2, S, 0);
  /* garden of the tea house: walls with moon gates, a zigzag bridge over the pond, rocks and a pavilion */ T('silta_puisto', 49, -0.6, S, 0); T('ting', 57, -3.2, 0, 0.02); for (const [n, x, z, yaw] of [['puistokivi_a', 42.6, 2.7, 0.4], ['puistokivi_b', 46.6, -4.0, 1.2], ['puistokivi_b', 52.4, 2.6, 2.6], ['puistokivi_a', 55.0, 3.6, 1.9], ['puistokivi_b', 41.2, -3.4, 0.2]] as const) T(n, x, z, yaw, 0);
  for (const [n, x, z, yaw] of [['qiang_a', 37.5, -4.5, E], ['yuemen', 37.5, -0.5, E], ['qiang_a', 37.5, 3.5, E], ['qiang_a', 37.5, 7.5, E], ['qiang_c', 37.5, 11.5, E], ['qiang_a', 60, -4.5, E], ['qiang_a', 60, -0.5, E], ['yuemen', 60, 3.5, E], ['qiang_c', 60, 7.5, E], ['qiang_a', 60, 11.5, E], ['qiang_a', 39.5, -6.5, S], ['qiang_a', 43.5, -6.5, S], ['yuemen', 47.5, -6.5, S], ['qiang_a', 51.5, -6.5, S], ['qiang_a', 55.5, -6.5, S], ['qiang_b', 58.7, -6.5, S]] as const) T(n, x, z, yaw, 0);
  /* guild hall in the north-east: hall, side houses and gate round a court */ T('dian', 47.5, -42, S, 0); T('xiang', 39.6, -29.4, E, 0); T('xiang', 55.4, -29.4, W, 0); T('menlou', 47.5, -17.6, S, 0); for (const x of [39.5, 43.5, 51.5, 55.5]) T('qiang_a', x, -17.6, S, 0);
  /* street ends */ for (const [x, z, yaw] of [[30, -59, S], [-68, 19.5, E], [69, 21.4, E], [64, 38.6, S], [-62.5, -9.4, S]] as const) T('barrikadi', x, z, yaw, x === 64 ? 0.32 : 0);
  /* cover along the streets */ for (const [n, x, z, yaw] of [['sakit_a', -26, -6, 0.5], ['paalit_a', -13, -4.6, 0.2], ['sakit_b', 2, -5.6, 0.1], ['teet_a', 12, -2.6, 0.4], ['paalit_b', 22.5, -5, 1.3], ['sakit_a', 30.5, -13, 0.05], ['paalit_a', 28.6, 7, 1.4], ['sakit_b', 31, 14.6, 1.6], ['teet_b', 34.6, 21, 0.3], ['sakit_a', 48.6, 20.6, 0.1], ['paalit_a', 58, 21.4, 1.2], ['sakit_a', -30, 20.4, 1.4], ['paalit_b', -37, 18.4, 0.1], ['sakit_c', -46.4, 17.2, 0], ['teet_a', -53, 21, 0.6], ['paalit_a', -60.4, 12, 1.5], ['sakit_a', -62.6, 1.4, 0.1], ['sakit_c', -48.4, -26.6, 0.2], ['paalit_a', -43.4, -33, 0.3], ['sakit_a', -20, -23, 1.5], ['sakit_a', 28.4, -30, 0.2], ['paalit_a', 31.6, -40, 1.1], ['sakit_b', 47.6, -24.4, 0], ['sakit_a', 64, -14, 0.05], ['paalit_a', 62.4, 2, 0.4], ['sakit_a', 63.6, 28.6, 0.05], ['paalit_a', 65.8, 33.4, 1.4], ['karry', -56, -8.2, 0.3], ['karry', 40.6, 18.4, 2.4], ['huangbaoche', -46.8, -33.6, 0.8], ['huangbaoche', 34.2, 12.6, 2.2], ['huangbaoche', -53, -8.6, 1.4], ['huangbaoche', 27.4, -20, -0.6], ['ruukut', -50.4, -25.2, 0.3], ['ruukut', 58.4, 16, 1.2]] as const) T(n, x, z, yaw, x === 64 || z > 26 ? (z > 26 ? 0.27 : 0) : 0);
  /* heaps where houses fell into the street */ for (const [n, x, z, yaw] of [['kasa2', -19.6, -31, 0.4], ['kasa2', 5, -36, 1.2], ['kasa1', 4, -21, 0.2], ['kasa2', 27.8, -46, 0.7], ['kasa1', -20, -46, 1.1], ['kasa2', 6.4, -52, 0.1], ['kasa1', -9, -9.6, 0.4], ['kasa2', 24.6, -33.5, 1.5]] as const) T(n, x, z, yaw, 0);
  /* lamps, signs over shops that are shut */ for (const [x, z, yaw] of [[-36, 15.4, 0], [-54, 15.4, 0], [40, 17.6, 0], [55, 17.6, 0], [34.6, -4, 0], [25.4, -14, 0], [34.6, -26, 0], [25.4, -40, 0], [-31, -5.6, 0], [60.2, -20, 0], [-58.6, 1, 0]] as const) T('lyhty', x, z, yaw, 0);
  for (const [i, x, y, z, yaw] of [[0, 69, 3.6, 3, N], [1, 69, 3.6, -34, N], [3, 69, 3.6, -48, N], [2, 69, 3.6, 12, N], [5, 69, 3.6, -27, N], [6, -69, 3.6, 2, S], [7, -69, 3.6, 10, S], [2, -69, 3.6, -3, S], [4, -24.1, 4.9, 24, N], [1, 38, 3.6, -62, W], [3, 50, 3.6, -62, W], [7, 43, 3.6, -62, W], [5, -46, 3.9, -12, S], [0, -42, 3.9, -18, N], [6, -46, 3.9, -40, S], [3, -42, 3.9, -46.5, N], [2, -51.1, 3.4, -27, S]] as const) T(`skyltti${i}`, x, z, yaw, y);
  return (made = { town, things });
}
/** Heights of all floors over the ground at a spot. */
export const decks = floorsOf(floors as Floors);
