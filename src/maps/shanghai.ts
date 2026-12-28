import { noise } from './Land';
import type { Post } from './honkajarvi';
import { Town, type P2, type Square, type Street } from './Town';
/** Shanghai, October 1937, the last light of an evening after rain. A great warehouse stands with its feet in the Suzhou Creek and closes the way along the water: whoever wants to pass goes through it, over it, below it by the boats, or behind it by the godown road. In the north-west lie the lanes with their stone gates, in the north what fire has left of more lanes, in the west a bank, in the east a tea house and the bridge. Across the creek begins another city that nobody can reach. x = east, z = south; the streets lie at height 0. */
export const SIZE = 320;
export const EDGE = [-72, -68, 72, 41] as const;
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
/** Yaw for a front that looks north, east, south, west. */
export const N = Math.PI, E = Math.PI / 2, S = 0, W = -Math.PI / 2;
const { x: hx, z: hz, hw, hd } = HOUSE, QUAY = hz + hd;
const COAST: P2[] = [[-220, -220], [220, -220], [220, QUAY], [hx + hw, QUAY], [hx + hw, hz - hd], [hx - hw, hz - hd], [hx - hw, QUAY], [-220, QUAY]], FAR: P2[] = [[-220, 66], [220, 66], [220, 220], [-220, 220]];
const rect = (x0: number, x1: number, z0: number, z1: number): P2[] => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
const STREETS: Street[] = [
  { pts: [[-150, 19.4], [-24, 19.4]], half: 3.6, walk: [1.8, 0] }, { pts: [[24, 21.4], [150, 21.4]], half: 3, walk: [1.2, 0] }, { pts: [[-31, -4], [36, -4]], half: 3.4, walk: [1.4, 0], stone: 'cobble' }, { pts: [[30, -150], [30, -2]], half: 3.1, walk: 1.7 }, { pts: [[30, -4], [30, 20]], half: 3.4, walk: 0.8 }, { pts: [[-28.4, -4], [-28.4, 18]], half: 2.2, stone: 'cobble' }, { pts: [[66, -150], [66, 21]], half: 2.8, walk: 1.3 }, { pts: [[31, -9], [66, -9]], half: 2, walk: 0.8, stone: 'cobble' }, { pts: [[-19, -60], [-19, -6]], half: 1.7, walk: 0.9, stone: 'cobble' },
  { pts: [[-150, 71], [150, 71]], half: 3.4, walk: 1.4 },
];
const SQUARES: Square[] = [{ poly: rect(-46, -42, -51.5, -8), stone: 'slab' }, { poly: rect(-68, -21, -25.5, -21.5), stone: 'slab' }, { poly: rect(-68, -21, -40, -37), stone: 'slab' }, { poly: rect(-56, -46, -37, -25.5), stone: 'slab', turn: 0.6 }];
const land = () => 0;
const plan = () => new Town({ size: SIZE, water: Y.water, land, bed: (x, z) => Y.water - 1.05 + 0.18 * noise(x / 6, z / 6, 31), seed: 37, shores: [{ poly: COAST, wide: 1.2 }, { poly: FAR, wide: 2 }], streets: STREETS, squares: SQUARES, ground: (x, z) => (noise(x / 6, z / 6, 13) > 0.1 ? 5 : 6), gaps: [], pools: [[-40, 20, 3.4], [-60, 17.6, 2.6], [30, -30, 2.6], [10, -5, 2.6], [40, 22, 3], [56, 20.6, 2.4], [30, 10, 2.4], [-44, -23, 1.8]] });
export interface ShanghaiMap { town: Town; things: Put[] }
let made: ShanghaiMap | null = null;
export function shanghai(): ShanghaiMap {
  if (made) return made; const town = plan(), things: Put[] = [], T = (n: string, x: number, z: number, yaw = 0, y?: number, pitch = 0, roll = 0) => { things.push({ n, x, z, yaw, y, pitch, roll }); };
  T('cangku', hx, hz, S, 0); return (made = { town, things });
}
/** Heights of all floors over the ground at a spot. */
export function decks(x: number, z: number): number[] {
  const o: number[] = [], u = x - hx, v = hz - z; /* the coordinates of the model: v to the north */ if (Math.abs(u) < hw - 0.3 && Math.abs(v) < hd - 0.3) o.push(Y.cellar, Y.hall, Y.one, Y.two, Y.roof); return o;
}
