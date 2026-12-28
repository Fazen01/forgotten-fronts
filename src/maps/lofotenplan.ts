import type { Post } from './honkajarvi';
import type { P2 } from './shapes';
/** The numbers the northern island is built from; everything else about it asks here. x = east, z = south, metres. */
export const SIZE = 640, EDGE = [-262, -128, 262, 124] as const, SEA = 0;
/** Height of all planks and quays over the sea. */ export const DECK = 1.9;
const W = -Math.PI / 2, E = Math.PI / 2, N = Math.PI, S = 0;
export const BASES = { uk: { x: -246, z: 58, yaw: E }, de: { x: 246, z: -58, yaw: W } } as const;
export const FARM = { x: -165, z: -35, y: 9.2 }, CHURCH = { x: -72, z: -97, y: 17 }, SHIP = { x: 8, z: 87.6 }, WORKS = { x: 92, z: 21.6 }, GUNS = { x: 194, z: 44 } as const;
/** The rocky islet the big quay leans on. */ export const ISLET = { x: 6, z: 54, rx: 34, rz: 21 } as const;
export const FLAGS: Post[] = [{ id: 'farm', name: 'The Farm', x: FARM.x, z: FARM.z, side: 'uk' }, { id: 'church', name: 'The Church', x: -65.4, z: -78.6, side: 'none' }, { id: 'steamer', name: 'The Steamer', x: SHIP.x + 13, z: SHIP.z, side: 'none', y: DECK + 1.0, low: DECK - 1.8 }, { id: 'works', name: 'The Cod-Oil Works', x: WORKS.x - 3, z: WORKS.z, side: 'none', y: DECK + 0.16 }, { id: 'guns', name: 'The Battery', x: GUNS.x, z: GUNS.z, side: 'de' }];
/** Platforms of planks, 8 x 8 m: middle, and which way the ladder looks. */
export const PLACES: readonly (readonly [number, number, number])[] = [[6, 14, S], [-38, 14, S], [-78, 14, W], [-38, 46, W], [42, 14, S], [42, 46, S], [78, 46, E], ...[78, 86, 94, 102, 110].map((x) => [x, 34, S] as const), ...[-20, -12, -4, 4, 12, 20, 28, 36].map((x) => [x, 79, S] as const)];
/** Walks of planks between them, 2.4 m wide: from, to. All lengths are whole pieces of 4 m. */
export const WALKS: readonly (readonly [number, number, number, number])[] = [[6, -14, 6, 10], [6, 18, 6, 38], [2, 14, -34, 14], [-38, 10, -38, -14], [-42, 14, -74, 14], [-82, 14, -106, 14], [-38, 18, -38, 42], [-34, 46, -22, 46], [10, 14, 38, 14], [42, 10, 42, -10], [42, 18, 42, 42], [46, 46, 74, 46], [78, 42, 78, 38]];
/** Where the walks come ashore: there the ground lies as high as the planks. */
export const LANDS: readonly (readonly [number, number, number])[] = [[6, -14.5, 3], [-38, -14.5, 3], [-108, 14, 3.5], [42, -10.5, 3], [6, 39, 3.5], [-22, 46, 3], [36.5, 46, 2.5]];
/** The cabins: model, middle, front. They touch the walks with their own platforms. */
export const CABINS: readonly (readonly [string, number, number, number])[] = [
  /* along the long walk, landward and seaward side */ ['b', -27.2, 8.05, S], ['a', -17.4, 8.55, S], ['e', -8.6, 8.45, S], ['c', -18.6, 19.65, N], ['e', -8.4, 19.55, N], ['a', -50, 8.55, S], ['c', -59.8, 8.35, S], ['a', -69.4, 8.55, S], ['b', -56, 19.95, N], ['e', -66.6, 19.55, N],
  /* at both ends of the main walk */ ['a', 0.55, -2.2, E], ['e', 11.55, -1.2, W], ['b', 0.05, 26.6, E], ['a', 11.45, 26.4, W],
  /* the eastern walks */ ['c', 19.4, 8.35, S], ['a', 29.6, 8.55, S], ['a', 19.8, 19.45, N], ['b', 30.4, 19.95, N], ['e', 36.45, 31.4, E], ['c', 47.65, 28.6, W], ['a', -32.55, 31.2, W], ['d', -43.75, 29.4, E], ['a', 56.8, 40.55, S], ['e', 66, 51.55, N],
  /* off the platform in the west */ ['e', -78, 22.35, N],
  /* on the rock of the islet, a small street up to the quay */ ['b', -5.2, 48.2, E], ['d', 17.2, 48.6, W], ['a', 17.4, 60.4, S], ['e', -4.4, 61.2, S], ['c', 28.6, 53.2, S],
  /* ashore, along the road */ ['a', -58, -31.4, S], ['d', -22.4, -32.6, S], ['b', 34, -30.6, S], ['e', 57, -25.4, S]];
export const NAUSTS: readonly (readonly [number, number, number])[] = [[-128.5, 47.4, 0.72], [-120.4, 36.6, 0.9], [-112.6, 24, 1.14]];
/** What only soldiers and the map know: names of places without a flag. */
export const WORDS: [string, number, number][] = [['Red cabins', -20, 30], ['Cod racks', 20, -62], ['Landing beach', -226, 78], ['Boathouses', -132, 32], ['Road tunnel', 142, -10], ['Lighthouse', 232, 66], ['The Wall', -10, -116], ['Birch slope', -122, -86]];
/** The spur of the mountain that comes down to the sea and hides the headland from the village: x, z, height. */
export const SPUR: readonly (readonly [number, number, number])[] = [[150, -220, 90], [146, -150, 58], [142, -112, 37], [139, -86, 23], [139, -72, 20.5], [140, -56, 24], [142, -30, 26], [143, -8, 25], [143, 8, 20.5], [144, 24, 14.5], [145, 38, 12.5], [147, 50, 8], [148, 62, 4.6]];
/** The road tunnel through it: points of the floor from west to east. */
export const TUNNEL: readonly P2[] = [[118.5, -6.5], [130, -8], [142, -8.4], [154, -7.6], [166.5, -5.6]], TUNNEL_Y = [5.4, 8.9] as const;
void E;
