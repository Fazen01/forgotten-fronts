import type { Post } from './honkajarvi';
import type { P2 } from './shapes';
/** The numbers the palace park in Courland is built from; everything else about it asks here. x = east, z = south. */
export const SIZE = 640, EDGE = [-262, -150, 262, 146] as const;
/** Heights: court and terrace, the flower beds below the terrace, water of the pond, water of the round basin. */
export const HIGH = 6, LOW = 4.2, POND = 1.6, BASIN = 3.95;
export const PALACE = { x: 0, z: -51.6 } as const;
/** Level ground the palace stands on, and where the terrace ends with a wall in the south. */
export const PLATEAU = { x0: -48, x1: 48, z0: -114, z1: -26 } as const;
/** Where the terrace wall is shot through, and the heap under the torn corner of the palace: a way up to its upper floor. */
export const BREACH = { x: 19, z: -26 } as const, HEAP = { x: -27.2, z: -43 } as const;
export const GARDEN = { x0: -42, x1: 42, z0: -24, z1: 46 } as const, ROUND = { x: 0, z: 27, r: 9 } as const;
export const RUIN = { x: -104, z: 82, y: 13, r: 10 } as const;
export const STABLES = { x: -196, z: -40, y: 5, x0: -226, x1: -166, z0: -68, z1: -12 } as const;
export const GLASS = { x: 196, z: -30, y: 4.8, x0: 146, x1: 214, z0: -66, z1: 8 } as const;
export const MAZE = { x: 98, z: 76, y: 4.6, x0: 75, x1: 121, z0: 55, z1: 97 } as const;
export const BASES = { su: { x: -246, z: 6, yaw: -Math.PI / 2 }, de: { x: 246, z: 4, yaw: Math.PI / 2 } } as const;
/** The pond: middle line with half widths, and its island. */
export const WATER: readonly (readonly [number, number, number])[] = [[-172, 50, 7], [-150, 40, 14], [-126, 30, 18], [-104, 27, 20], [-82, 32, 17], [-64, 44, 11]], ISLAND = { x: -106, z: 26, r: 8.5, y: 2.9 } as const;
/** Middle of the palm hall, and of the ring of stables. */
export const HALL = { x: 198, z: -30 } as const, RING = { x: STABLES.x, z: STABLES.z, r: 18.1 } as const;
export const FLAGS: Post[] = [{ id: 'stables', name: 'The Stables', x: STABLES.x, z: STABLES.z, side: 'su' }, { id: 'ruin', name: 'The Ruin', x: RUIN.x, z: RUIN.z, side: 'none' }, { id: 'palace', name: 'The Palace', x: 0, z: PALACE.z + 3, side: 'none', y: HIGH + 0.6 }, { id: 'maze', name: 'The Maze', x: MAZE.x, z: MAZE.z, side: 'none', y: MAZE.y + 0.48 }, { id: 'glass', name: 'The Glasshouse', x: HALL.x - 4.8, z: HALL.z, side: 'de', y: GLASS.y + 0.06 }];
export type { P2 };
