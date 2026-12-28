import type { P2 } from './shapes';
/** Numbers that both the land and the sculpted places of the big Hürtgen map need. */
/** The dam: middle of its crest, how far its bow is from the middle of the circle, half its length, height of the road along the top, of the gallery inside, and the floor of the tunnel for the stream: at the valley end, at the lake end. */
export const DAM = { x: -12, z: 146, R: 154, half: 66, crest: 16.4, hall: 7.6, low: 0, high: 2.5 } as const;
/** Along the dam (positive = east) and across it (positive = towards the lake). */
export const onDam = (x: number, z: number): P2 => { const a = x - DAM.x, b = z - DAM.z + DAM.R; return [DAM.R * Math.atan2(a, b), Math.hypot(a, b) - DAM.R]; };
export const damAt = (u: number, v: number): P2 => { const a = u / DAM.R, r = DAM.R + v; return [DAM.x + r * Math.sin(a), DAM.z - DAM.R + r * Math.cos(a)]; };
/** Its two faces at a height: the one to the valley slants, the one to the lake is nearly upright. */
export const valleyFace = (y: number) => -2.7 - 0.31 * Math.max(0, 15 - y), lakeFace = (y: number) => 2.6 + 0.07 * Math.max(0, 15 - y);
/** Doors of the gallery: along the dam. Towards the valley they open on the lower ledge, towards the lake on the slope of the shore. */
export const DOORS = { valley: 33, lake: 47 } as const;
/** The middle line of the empty lake, how high its bed lies, and its old shore. */
export const LAKE = { axis: [[-12, 138], [-9, 165], [-7, 190], [-7, 262]] as P2[], bed: 3.1, shore: 15.6 } as const;
/** The drowned village: its walls stand in the mud. Middle, half length and depth, turn, how high at most, which sides have a door (0 = +z, 1 = +x, 2 = -z, 3 = -x) and where in it. */
export interface Ruin { x: number; z: number; a: number; b: number; t: number; h: number; doors: readonly (readonly [number, number])[]; seed: number }
export const RUINS: readonly Ruin[] = [
  { x: 14.5, z: 169.5, a: 4.6, b: 3.6, t: 0.25, h: 3.0, doors: [[0, -1.2], [3, 0.6]], seed: 1 }, { x: -1.5, z: 162.5, a: 4.0, b: 3.3, t: -0.15, h: 2.3, doors: [[0, 1.0], [2, -1]], seed: 2 },
  { x: 25.5, z: 184, a: 3.4, b: 4.4, t: 0.12, h: 2.8, doors: [[3, 1.2], [1, -1.4]], seed: 3 }, { x: -31.5, z: 171, a: 4.6, b: 3.6, t: 0.32, h: 3.1, doors: [[1, 0.4], [0, 1.6]], seed: 4 },
  { x: -34, z: 187, a: 3.5, b: 4.3, t: -0.1, h: 2.4, doors: [[1, -1.2], [2, 0.5]], seed: 5 }, { x: -27, z: 202.5, a: 4.3, b: 3.4, t: -0.35, h: 2.9, doors: [[2, 1.2], [1, 0]], seed: 6 },
  { x: 13, z: 206.5, a: 4.4, b: 3.5, t: 0.2, h: 2.6, doors: [[2, -1], [3, -0.8]], seed: 7 }, { x: -5.5, z: 208, a: 3.6, b: 3.2, t: -0.2, h: 2.1, doors: [[2, 0.8], [1, 0.4]], seed: 8 },
];
/** The church: nave and stump of the tower. */ export const CHAPEL = { x: 10.5, z: 190, a: 7.6, b: 4.3, t: 0.06, tower: -10.2, half: 2.9, high: 9.6 } as const;
/** The old bridge over the stream: middle, which way one walks over it, half length, half width. */ export const SPAN = { x: -15.6, z: 179, t: 0.08, long: 7.2, half: 1.65, high: 2.15 } as const;
/** Low walls round gardens and the churchyard. */
export const FENCES: readonly (readonly P2[])[] = [[[3.6, 176.4], [13, 177.6], [20.6, 178.2]], [[23.8, 194.5], [22.6, 200], [13.5, 200.6], [5, 199.4]], [[-3.6, 197.2], [1.2, 198.4]], [[-24, 165.5], [-22.6, 175.2]], [[-24.8, 184], [-26, 194.4], [-31, 196.2]], [[6.4, 161.6], [8.8, 165]], [[-9.4, 163.6], [-10.6, 170.6]], [[-22.6, 206.6], [-13.4, 209.6]], [[20, 209.4], [27, 205.6]]];
/** The dragon's teeth: a band of five rows across the meadow. Middle, which way it runs, half its length. */
export const TEETH = { x: 7, z: -166, dx: 0.666, dz: -0.746, half: 64 } as const;
export const teethAt = (t: number, v: number): P2 => [TEETH.x + TEETH.dx * t - TEETH.dz * v, TEETH.z + TEETH.dz * t + TEETH.dx * v];
/** Into the frame of a ruin: along its length, across it. */
export const inRuin = (r: { x: number; z: number; t: number }, x: number, z: number): P2 => { const c = Math.cos(r.t), s = Math.sin(r.t), a = x - r.x, b = z - r.z; return [a * c - b * s, a * s + b * c]; };
/** Metres to the nearest wall down there. */
export const ruinsAt = (x: number, z: number) => { let d = 1e9; for (const r of RUINS) { const [a, b] = inRuin(r, x, z); d = Math.min(d, Math.hypot(Math.max(0, Math.abs(a) - r.a - 0.3), Math.max(0, Math.abs(b) - r.b - 0.3))); } { const [a, b] = inRuin(CHAPEL, x, z); d = Math.min(d, Math.hypot(Math.max(0, Math.abs(a - 1.5) - 11.8), Math.max(0, Math.abs(b) - 5))); } { const [a, b] = inRuin(SPAN, x, z); d = Math.min(d, Math.hypot(Math.max(0, Math.abs(a) - SPAN.long - 1.5), Math.max(0, Math.abs(b) - 2.2))); } for (const l of FENCES) for (let i = 1; i < l.length; i++) { const [ax, az] = l[i - 1], dx = l[i][0] - ax, dz = l[i][1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz))); d = Math.min(d, Math.hypot(x - ax - dx * t, z - az - dz * t) - 0.3); } return d; };
