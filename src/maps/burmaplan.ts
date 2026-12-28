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
export const BASES = { uk: { x: -246, z: 14, yaw: -Math.PI / 2 }, jp: { x: 246, z: -12, yaw: Math.PI / 2 } } as const;
export const MONASTERY = { x: -145, z: -35 }, VILLAGE = { x: -24, z: 104 }, TEMPLES = { x: 28, z: -114 }, MILL = { x: 150, z: 38 };
/** The walled yard of the monastery, and the ground every other place stands on. */
export const YARD = { x0: -179, x1: -115, z0: -66, z1: -14, y: 4.4 } as const;
/** The long teak bridge over the bay: both ends, and the height of its planks. */
export const BRIDGE = { a: [35.5, 104] as P2, b: [150, 88] as P2, y: 2.5 } as const;
export const FLAGS: Post[] = [{ id: 'monastery', name: 'The Teak Monastery', x: MONASTERY.x, z: MONASTERY.z, side: 'uk' }, { id: 'village', name: 'The Lake Village', x: VILLAGE.x, z: VILLAGE.z, side: 'none', y: 1.6 }, { id: 'pagoda', name: 'The Golden Pagoda', x: 0, z: 13, side: 'none', y: HILL.top, low: HILL.top - 2 }, { id: 'temples', name: 'The Brick Temples', x: TEMPLES.x, z: TEMPLES.z, side: 'none' }, { id: 'mill', name: 'The Rice Mill', x: 150, z: 52, side: 'jp' }];
