import type { Post } from './honkajarvi';
import { curve, type P2 } from './shapes';
/** The numbers the Dutch town is built from; everything else about it asks here. x = east, z = south, metres. */
export const SIZE = 640, EDGE = [-256, -136, 256, 132] as const;
/** Heights: streets, all standing water, the bed below it, the top of the dyke, the land before it, the yard and the quay of the brickworks. */
export const TOWN = 1.2, WATER = -0.35, BED = -1.55, CROWN = 5.2, FORE = 1.0, YARD = 2.4, WHARF = 1.6;
export const W = -Math.PI / 2, E = Math.PI / 2, N = Math.PI, S = 0;
export const BASES = { us: { x: -243, z: 26, yaw: E }, de: { x: 222, z: 26, yaw: W } } as const;
export const MILL = { x: -150, z: 48 }, WAAG = { x: -74, z: -65 }, CHURCH = { x: -78, z: -104 }, FARM = { x: 112, z: -90 }, KILN = { x: 142, z: 88 }, PIT = { x: 222, z: 97, r: 17 }, LOCK = 75, ARCH = -88 as const;
export const FLAGS: Post[] = [{ id: 'mill', name: 'The Windmill', x: MILL.x + 10.6, z: MILL.z + 3, side: 'us' }, { id: 'market', name: 'The Market', x: WAAG.x + 9.5, z: WAAG.z + 1, side: 'none' }, { id: 'bridge', name: 'The Lift Bridge', x: 3.6, z: 0, side: 'none', y: TOWN + 0.5 }, { id: 'farm', name: 'The Orchard Farm', x: FARM.x - 7, z: FARM.z + 23, side: 'none' }, { id: 'works', name: 'The Brickworks', x: KILN.x - 25, z: KILN.z + 3, side: 'de' }];
/** Names of places without a flag. */
export const WORDS: [string, number, number][] = [['Church', -78, -112], ['Lock', 0, 84], ['Harbour', 34, 33], ['Moat', -126, -46], ['Orchard', 82, -40], ['Glider', 168, -40], ['Clay pit', 222, 96], ['Willow fields', -196, -62], ['Broken bridge', -52, 118], ['Drying sheds', 190, 112]];
/** The middle line of the dyke. */
export const DYKE: readonly P2[] = curve([[-330, 74], [-256, 74], [-200, 64], [-150, 62], [-100, 70], [-50, 76], [-14, 75], [14, 75], [50, 72], [100, 63], [150, 57], [200, 58], [250, 70], [330, 86]], 7);
/** How wide the road on it is; how wide its top: at the lock wider. */
export const crest = (x: number) => 3.2 + 6.3 * Math.max(0, Math.min(1, (34 - Math.abs(x)) / 18));
/** Where the river begins. */
export const shore = (x: number) => 119 + 4 * Math.sin(x / 47 + 1) + 2 * Math.sin(x / 19);
/** The canal, x from -6 to 6, and the harbour beside it. */
export const HALF = 6, HARBOUR = { x0: 6, x1: 30, z0: 20, z1: 44 } as const, NORTH = -124;
/** The moat of the old town: its middle, half its width, where it ends in the south, its two plank bridges. */
export const MOAT = { x: -118, half: 3.6, end: 38, bridges: [0, -88] } as const;
/** Stairs down to the water: side of the canal (-1 west), z. All on the grid of the wall pieces. */
export const STAIRS: readonly (readonly [-1 | 1, number])[] = [[-1, 32], [-1, -24], [-1, -64], [-1, -112], [1, -24], [1, -56], [1, -104], [1, 8]];
/** The part of the ground that belongs to the town: x0, z0, x1, z1. */
export const TOWNS = [-111, NORTH, 60, 58] as const;
/** Ditches in the fields: straight lines, as men have dug them. */
export const DITCHES: readonly (readonly P2[])[] = [
  [[-262, -20], [-128, -20]], [[-262, -58], [-128, -58]], [[-262, -98], [-128, -98]], [[-196, -20], [-196, -140]], [[-160, -58], [-160, -140]], [[-226, -2], [-226, -58]], [[-262, 48], [-232, 50], [-204, 42], [-176, 32], [-140, 26], [-126, 30]],
  [[62, -18], [170, -18], [262, -14]], [[170, -18], [170, -140]], [[134, -122], [262, -118]], [[208, -16], [208, -118]], [[66, 40], [100, 38], [150, 33], [200, 36], [262, 48]], [[84, -18], [84, 39]]];
/** Houses in rows. n: which, w: how wide, d: how deep. */
export const SIZES: Record<string, readonly [w: number, d: number]> = { hl_talo_a: [6.4, 11], hl_talo_b: [5.8, 11.6], hl_talo_c: [6.2, 10.6], hl_talo_d: [8.8, 11], hl_talo_e: [8.4, 7.6], hl_talo_f: [7.2, 12.4], hl_talo_g: [15, 7], hl_kahvila: [9, 11.6], hl_leipomo: [7.6, 11.6], hl_porvari: [8.4, 12], hl_mokki: [9, 7.4], hl_raunio: [7.4, 11.4], hl_raunio2: [8.4, 10.4] };
export interface Lot { n: string; x: number; z: number; yaw: number; hw: number; hd: number }
export const lots: Lot[] = [];
const LONG: Record<string, string> = { a: 'hl_talo_a', b: 'hl_talo_b', c: 'hl_talo_c', d: 'hl_talo_d', e: 'hl_talo_e', f: 'hl_talo_f', g: 'hl_talo_g', K: 'hl_kahvila', L: 'hl_leipomo', P: 'hl_porvari', M: 'hl_mokki', R: 'hl_raunio', Q: 'hl_raunio2' };
/** A row of houses wall to wall: letters, the corner it begins at (on the line of the fronts), which way it goes, where the doors look. '.' = a gap of 3 m. */
function row(l: string, x: number, z: number, dx: number, dz: number, yaw: number) { for (const k of l) { if (k === '.') { x += dx * 3; z += dz * 3; continue; } const n = LONG[k], [w, d] = SIZES[n]; lots.push({ n, x: x + (dx * w) / 2 - (Math.sin(yaw) * d) / 2, z: z + (dz * w) / 2 - (Math.cos(yaw) * d) / 2, yaw, hw: w / 2, hd: d / 2 }); x += dx * w; z += dz * w; } }
/* the western quay, from the lift bridge to the south, to the north, beyond the alley, beyond the street of the arch bridge */
row('KbadcE'.replace('E', 'e'), -16, 5, 0, 1, E); row('PbacR', -16, -5, 0, -1, E); row('dbLac', -16, -45.5, 0, -1, E); row('aQe', -16, -92.5, 0, -1, E);
/* the eastern quay */ row('cb', 16, 5, 0, 1, W); row('daLbc', 16, -5, 0, -1, W); row('Racbd', 16, -45.5, 0, -1, W); row('ge', 16, -92.5, 0, -1, W);
/* the main street: north and south side, both halves */ row('acbd', -28.2, -4.5, -1, 0, S); row('eMe', -79, -4.5, -1, 0, S); row('abPc', -28.2, 4.5, -1, 0, N); row('cdeg', -65.5, 4.5, -1, 0, N);
/* the church street */ row('acb', -66, -5, 0, -1, E); row('cb', -58, -17, 0, -1, W);
/* round the market */ row('acdRb', -66, -42, -1, 0, N); row('d', -58, -42, 1, 0, N); row('bdcaP', -48, -45.5, 0, -1, W); row('dabce', -98, -46, 0, -1, E); row('Mea', -28.4, -92.5, -1, 0, S);
/* low houses below the dyke */ row('ge', -33, 47, -1, 0, S); row('Mge', -66, 47, -1, 0, S);
/* the road to the east */ row('ceg', 28.2, -4.5, 1, 0, S); row('abQ', 28.2, 4.5, 1, 0, N);
/* warehouses at the harbour */ row('fff', 41, 21, 0, 1, W);
/* single houses outside */ lots.push({ n: 'hl_mokki', x: -174, z: 49, yaw: S, hw: 4.5, hd: 3.7 }, { n: 'hl_talo_e', x: 92, z: -8, yaw: S, hw: 4.2, hd: 3.8 }, { n: 'hl_mokki', x: 121, z: 14.6, yaw: N, hw: 4.5, hd: 3.7 }, { n: 'hl_talo_g', x: 176, z: 6, yaw: S, hw: 7.5, hd: 3.5 }, { n: 'hl_talo_e', x: -206, z: 2.4, yaw: S, hw: 4.2, hd: 3.8 });
/** How far a spot is from a house; negative inside. */
export const beside = (h: Lot, x: number, z: number) => { const dx = x - h.x, dz = z - h.z, c = Math.cos(h.yaw), s = Math.sin(h.yaw), u = Math.abs(dx * c - dz * s) - h.hw, v = Math.abs(dx * s + dz * c) - h.hd; return Math.max(u, v) > 0 ? Math.hypot(Math.max(u, 0), Math.max(v, 0)) : Math.max(u, v); };
const cells = new Map<number, Lot[]>(); for (const h of lots) { const r = Math.hypot(h.hw, h.hd) + 4; for (let a = Math.floor((h.x - r) / 16); a <= Math.floor((h.x + r) / 16); a++) for (let b = Math.floor((h.z - r) / 16); b <= Math.floor((h.z + r) / 16); b++) { const k = (a + 99) * 512 + b + 99, l = cells.get(k); if (l) l.push(h); else cells.set(k, [h]); } }
/** Distance to the nearest house, up to 4 m. */
export const house = (x: number, z: number) => { let d = 4; for (const h of cells.get((Math.floor(x / 16) + 99) * 512 + Math.floor(z / 16) + 99) ?? []) d = Math.min(d, beside(h, x, z)); return d; };
/** Streets and quays: x0, z0, x1, z1; true = bricks, else cobbles. */
export const STREETS: readonly (readonly [number, number, number, number, boolean])[] = [[-16, NORTH, -6, 58, false], [6, NORTH, 16, 20, false], [6, 16, 41, 20, false], [30, 16, 41, 58, false], [6, 44, 41, 58, false], [-112, -4.5, -16, 4.5, true], [16, -4.5, 62, 4.5, true], [-98, -97, -48, -42, false], [-66, -42, -58, -4.5, true], [-48, -45.5, -16, -38.6, true], [-48, -92.5, -16, -84, true], [16, -92.5, 60, -84, true], [-65.5, 4.5, -57, 56, true], [-106, 47, -16, 53.5, true], [-112, -92, -98, -84, true]];
export const street = (x: number, z: number) => { let d = 9, k = false; for (const [x0, z0, x1, z1, b] of STREETS) { const q = Math.max(x0 - x, x - x1, z0 - z, z - z1); if (q < d) { d = q; k = b; } } return [d, k] as const; };
