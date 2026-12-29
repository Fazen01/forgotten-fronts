import type { Post } from './honkajarvi';
import type { P2 } from './shapes';
/** The numbers the Greek island is built from; everything else about it asks here. */
export const SIZE = 640, EDGE = [-276, -148, 276, 128] as const, SEA = 0;
/** Middle of the bay and its size; height of the quay; how much higher every row of houses stands than the one before. */
export const BAY = { x: -30, z: 100, r: 46 } as const, QUAY = 1.3, STEP = 2.9;
/** Where the ground jumps up one storey, as distances from the middle of the bay, and between which directions (degrees, 0 = north, + = east). */
export const RISERS: readonly { r: number; from: number; to: number }[] = [{ r: 66, from: -80, to: 70 }, { r: 78.6, from: -63, to: 63 }, { r: 91.2, from: -41, to: 56.5 }, { r: 103.8, from: -20, to: 47.5 }];
export const level = (k: number) => QUAY + STEP * k;
/** The ends of the terrace walls, where the lane goes over into the hill: number of the wall, direction, which way is out. */
export const ENDS: readonly (readonly [k: number, a: number, out: 1 | -1])[] = RISERS.flatMap((q, k) => (k ? [[k, q.from, -1] as const, [k, q.to, 1] as const] : [[k, q.to, 1] as const]));
/** How far beyond the end of wall k a point lies, in metres along the wall; below 0 = where the wall stands. */
export const beyondWall = (k: number, r: number, a: number) => (a > 0 ? a - RISERS[k].to : k ? RISERS[k].from - a : -1) * (r / 57.3);
export const fromBay = (r: number, a: number): P2 => { const t = (a * Math.PI) / 180; return [BAY.x + r * Math.sin(t), BAY.z - r * Math.cos(t)]; };
export const toBay = (x: number, z: number): P2 => [Math.hypot(x - BAY.x, z - BAY.z), (Math.atan2(x - BAY.x, BAY.z - z) * 180) / Math.PI];
export const BASES = { de: { x: -266, z: 6, yaw: -Math.PI / 2 }, it: { x: 254, z: -26, yaw: Math.PI / 2 } } as const;
export const MILLS = { x: -205, z: -20 }, CASTLE = { x: 80, z: -66, top: 28 }, ABBEY = { x: 205, z: 5, y: 17 }, SQUARE = { x: 9, z: 21 }, HARBOUR = { x: -79, z: 71 };
export const FLAGS: Post[] = [{ id: 'mills', name: 'The Windmills', x: MILLS.x, z: MILLS.z, side: 'de' }, { id: 'harbour', name: 'The Harbour', x: HARBOUR.x, z: HARBOUR.z, side: 'none' }, { id: 'square', name: 'The Square', x: SQUARE.x, z: SQUARE.z, side: 'none' }, { id: 'castle', name: 'The Castle', x: CASTLE.x, z: CASTLE.z, side: 'none', y: CASTLE.top, low: CASTLE.top - 2 }, { id: 'abbey', name: 'The Monastery', x: ABBEY.x, z: ABBEY.z, side: 'it' }];

