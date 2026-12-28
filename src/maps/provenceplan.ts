import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { beside, curve, grid, type P2 } from './shapes';
/** The Red Gorge: where everything lies. Three roads cross at one spot, one above the other: on the floor of a gorge, on the lower deck of a Roman aqueduct, and in the old water channel on its top. Each army holds the high ground on one wing and the low ground on the other. x = east, z = south, y = up, metres. The drawn plan is in plans/provence/plan.md. */
export const SIZE = 448, EDGE = [-174, -124, 174, 124] as const;
export type P3 = [x: number, y: number, z: number];
/** The three storeys of the land. */ export const Y = { low: 0, mid: 7, top: 15 } as const;
const { abs, hypot, max, min } = Math;
const R2 = Math.SQRT1_2;
/** The gorge has its own axes: q runs along it to the north-east, p across it to the south-east. */
export const at = (q: number, p: number): P2 => [(q + p) * R2, (p - q) * R2]; export const alongGorge = (x: number, z: number) => (x - z) * R2; export const acrossGorge = (x: number, z: number) => (x + z) * R2;
const turn = (l: P2[]): P2[] => l.map(([x, z]) => [-x, -z]);

// ------------------------------------------------------------------ the two table lands and the low ground between them
/** The plateau in the north-west (British) ... */
const HIGH_W: P2[] = [[12, -230], [10, -150], [2, -120], [-3, -98], [2, -83], [-4.5, -74], [-4.5, -58], [1, -46], at(23, -20), at(14, -21.5), at(0, -22), at(-20, -22.5), [-43, -6], [-64, -10], [-86, -13], [-106, -26], [-118, -52], [-126, -90], [-130, -150], [-130, -230]];
/** ... and in the south-east (German): turned half round, with an edge of its own. */
const HIGH_E: P2[] = turn([[14, -230], [8, -150], [4, -120], [-2, -98], [1.5, -84], [-4, -75], [-3.6, -58], [-0.5, -46], at(23, -20), at(14, -21.5), at(0, -22), at(-20, -22.5), [-43, -6], [-64, -9], [-86, -14], [-107, -25], [-117, -52], [-127, -90], [-130, -150], [-130, -230]]);
/** The low ground: vineyards in the south-west, the gorge, the ochre works in the north-east. */
const SOUTH: P2[] = [[-114, 230], [-114, 150], [-111, 84], [-107, 46], [-98, 22], [-82, 7], [-64, 4], [-44, 6.5], at(-27, -17), at(-14, -15.6), at(0, -14.6), at(14, -14.6), at(24, -12.6), [10.4, -36], [11, -46], [11, -56], [12.6, -66], [12, -78], [5, -97], [11, -120], [18, -150], [20, -230]];
const LOW: P2[] = [...SOUTH, ...turn(SOUTH)];
const inside = (l: P2[], x: number, z: number) => { let d = 1e9, inn = false; for (let i = 0, j = l.length - 1; i < l.length; j = i++) { const [ax, az] = l[j], [bx, bz] = l[i], dx = bx - ax, dz = bz - az, t = clamp01(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)); d = min(d, hypot(x - ax - dx * t, z - az - dz * t)); if (az > z !== bz > z && x < ((bx - ax) * (z - az)) / (bz - az) + ax) inn = !inn; } return inn ? d : -d; };
const rough = (x: number, z: number, s: number) => (0.8 * noise(x / 9, z / 9, s) + 0.5 * noise(x / 3.7, z / 3.7, s + 1)) * smoothstep(9, 16, abs(alongGorge(x, z)) + 0.5 * max(0, abs(acrossGorge(x, z)) - 20));
/** How far inside the table lands a spot lies, metres; negative outside. */ export const eHigh = grid((x, z) => max(inside(HIGH_W, x, z), inside(HIGH_E, x, z)) + rough(x, z, 801));
/** The same for the low ground. */ export const eLow = grid((x, z) => inside(LOW, x, z) + rough(x, z, 805));
/** Where the edges are bare cliffs (1) and where they are slopes one can walk or terraces with walls (0). */
export const cliff = grid((x, z) => { /* the gorge and the two cliffs that go north and south from it */ return smoothstep(52, 42, abs(x)) * smoothstep(100, 90, abs(z)); });

// ------------------------------------------------------------------ the stream: nearly dry in August
export const STREAM: P2[] = curve([[-30, 236], [-34, 160], [-32, 122], [-26, 96], [-31, 72], [-26, 48], [-19, 30], at(-13, 1), at(0, -0.5), at(13, -1), [19, -30], [26, -48], [31, -72], [26, -96], [32, -122], [34, -160], [30, -236]], 6), dStream = beside([STREAM], 40);
export const waterAt = (_x: number, z: number) => lerp(-0.75, -0.45, smoothstep(-150, 150, z));

/** Hills and small waves that lie on every storey. */
export const swell = (x: number, z: number) => { const c = cliff(x, z), out = abs(x); let y = 0;
  /* the hill of the castle, the hill of the mills */ y += 4 * smoothstep(25, 11, hypot(x + 54, z + 60)) + 3 * smoothstep(34, 13, hypot((x - 56) * 0.8, z - 58));
  /* the camps lie on a level strip; the hills behind them and in the north and south shut the valley */ y += 26 * smoothstep(176, 214, out) + 26 * smoothstep(120, 178, abs(z) + 5 * noise(x / 24, z / 24, 811)) * smoothstep(14, 44, dStream(x, z));
  return y + (0.5 * noise(x / 21, z / 21, 812) + 0.16 * noise(x / 6, z / 6, 813)) * smoothstep(6, 16, dStream(x, z)) * (1 - 0.8 * c); };
/** How high the ground is before anything stands on it. Behind the cliffs it climbs inside the rock, where nobody sees it. */
export const bare = (x: number, z: number) => {
  const c = cliff(x, z), l = eLow(x, z), h = eHigh(x, z), out = abs(x);
  /* from the low ground up to the middle step: terraces beside the camps' roads, a long slope towards the camps */ const w1 = lerp(lerp(9, 42, smoothstep(84, 112, out)), 3.4, c), a1 = lerp(0, 1.4, c); let y = lerp(Y.low, Y.mid, smoothstep(-a1, -a1 - w1, l));
  const w2 = lerp(lerp(11, 40, smoothstep(76, 112, out)), 3.4, c), a2 = lerp(0, 1.4, c); y = lerp(y, Y.top, smoothstep(a2, a2 + w2, h));
  return y + swell(x, z);
};
export { abs, hypot, max, min };
