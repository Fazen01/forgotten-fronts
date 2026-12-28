import type { Post } from './honkajarvi';
import type { P2 } from './shapes';
/** The numbers the hill in Burma is built from; everything else about it asks here. */
export const SIZE = 640, EDGE = [-262, -150, 262, 148] as const, LAKE = 0;
/** The hill: middle, half the width of the square court on top, heights of the court, of the ring path and of the foot, and where the ring path lies (metres out from the wall of the court). */
export const HILL = { x: 0, z: -8, half: 28, top: 24, ring: 12, foot: 3, in: 24, out: 28.6 } as const;
/** Metres outward from the wall of the court; 0 = in the court. */
export const outward = (x: number, z: number) => Math.hypot(Math.max(Math.abs(x - HILL.x) - HILL.half, 0), Math.max(Math.abs(z - HILL.z) - HILL.half, 0));
/** A flight of stairs: 6 m long, 3 m high. Four go from the court to the ring path and three on to the foot. */
export const FLIGHT = { run: 6, rise: 3, up: 4, down: 3, start: 29, land: 4 } as const;
/** Height of a stairway, metres from the middle of the hill along its axis. */
export const stairAt = (s: number) => { const a = FLIGHT.start, b = a + FLIGHT.up * 6, c = b + FLIGHT.land, d = c + FLIGHT.down * 6; return s < a ? HILL.top : s < b ? HILL.top - (s - a) / 2 : s < c ? HILL.ring : s < d ? HILL.ring - (s - c) / 2 : HILL.foot; };
export const BASES = { uk: { x: -232, z: 14, yaw: -Math.PI / 2 }, jp: { x: 246, z: -12, yaw: Math.PI / 2 } } as const;
export const MONASTERY = { x: -145, z: -35 }, VILLAGE = { x: -24, z: 104 }, TEMPLES = { x: 28, z: -114 }, MILL = { x: 150, z: 38 };
/** The walled yard of the monastery, and the ground every other place stands on. */
export const YARD = { x0: -179, x1: -115, z0: -66, z1: -14, y: 4.4 } as const;
/** The farm between the British camp and the lake: its houses (front = how far the edge of the veranda lies from the middle, door = where the steps stand), and the level ground of its yard. */
export const FARM = [{ n: 'a', x: -170.5, z: 40.5, yaw: 0, front: 4.75, door: 0 }, { n: 'b', x: -187, z: 54, yaw: Math.PI / 2, front: 3.75, door: -0.9 }, { n: 'b', x: -153.4, z: 53, yaw: -Math.PI / 2, front: 3.75, door: -0.9 }] as const;
export const FARMYARD = { x0: -192, x1: -148, z0: 35, z1: 66, y: 4.0 } as const;
/** Huts of the watchmen in the fields, and ox carts left at the road: they get a level place. */
export const HUTS = [[112.5, -34.5, 0.3], [222.5, 34.5, -0.4], [171.5, -43.5, 1.7], [104.5, 40.5, 2.6], [232.5, 73.5, 0.9], [-190.6, 71.4, 0.2]] as const, CARTS = [[-67.4, 57.4, 0.9], [64.4, 64.6, -0.6]] as const;
/** Toddy palms with a ladder. */
export const LADDERS: readonly P2[] = [[-164.2, 63.4], [108.6, -12.4], [236.4, 22.6], [-60.4, 80.2], [142.4, 70.8]];
/** Beds of vegetables: middle, half sizes, what grows there. */
export const BEDS: readonly (readonly [number, number, number, number, 'tomato' | 'cabbage' | 'marigold'])[] = [[-191, 65, 4.4, 2.6, 'tomato'], [-190.4, 75, 4.6, 2.2, 'cabbage'], [-162.5, 73, 5, 2.4, 'marigold'], [-174, 73.4, 3.6, 2.4, 'tomato']];
/** The long teak bridge over the bay: both ends, and the height of its planks. */
export const BRIDGE = { a: [35.5, 104] as P2, b: [150, 88] as P2, y: 2.5 } as const;
export const FLAGS: Post[] = [{ id: 'monastery', name: 'The Teak Monastery', x: MONASTERY.x, z: MONASTERY.z, side: 'uk' }, { id: 'village', name: 'The Lake Village', x: VILLAGE.x, z: VILLAGE.z, side: 'none', y: 1.6 }, { id: 'pagoda', name: 'The Golden Pagoda', x: 0, z: 13, side: 'none', y: HILL.top, low: HILL.top - 2, watch: { y: HILL.top + 4.26, r: 12, from: HILL.top + 2.4, fight: 0.14 } }, { id: 'temples', name: 'The Brick Temples', x: TEMPLES.x, z: TEMPLES.z + 6.9, side: 'none', y: 5.3, watch: { y: 12.2, r: 10, from: 9, fight: 0.22 } }, { id: 'mill', name: 'The Rice Mill', x: 150, z: 52, side: 'jp', watch: { y: 6.25, r: 15, from: 4.8, fight: 0.14 } }];
