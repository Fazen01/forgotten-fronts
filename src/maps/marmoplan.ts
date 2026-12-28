import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { beside, curve, grid, type P2 } from './shapes';
/** The Marble Mountain: where everything lies. One mountain stands in the middle; it is fought for inside (a hall cut out of the marble) and on top (the open quarry above it), and the armies meet over it, through it and round it at both ends. x = east, z = south, y = up, metres. The drawn plan is in plans/marmo/plan.md. */
export const SIZE = 448, EDGE = [-206, -148, 206, 131] as const;
export type P3 = [x: number, y: number, z: number];
/** Levels cut into the mountain: the yard in front of it and the floor of the hall, the two benches, the quarry on top. */
export const Y = { yard: 3, low: 10, high: 17, top: 25 } as const;
const { abs, hypot, max, min, sqrt } = Math;

// ------------------------------------------------------------------ the stream in the south
export const STREAM: P2[] = curve([[236, 58], [204, 62], [170, 68], [124, 80], [76, 91], [34, 92], [8, 89], [-26, 93], [-62, 92], [-92, 77], [-120, 62], [-152, 60], [-190, 70], [-236, 76]], 6), dStream = beside([STREAM], 70);
/** Height of the water. */ export const waterAt = (x: number) => lerp(-1.7, 2.4, smoothstep(-200, 200, x));
const streamZ = grid((x) => { let i = 1; while (i < STREAM.length - 1 && STREAM[i][0] > x) i++; const a = STREAM[i - 1], b = STREAM[i]; return lerp(a[1], b[1], clamp01((x - a[0]) / (b[0] - a[0] || 1))); });
export const southOf = (x: number, z: number) => z > streamZ(x, 0);
/** Railway for the blocks: out of the tunnel, over the viaduct, to the loading place on the other side. */
export const RAIL = { x0: 4.5, z0: 63, x1: 10, z1: 119, y: 8 } as const;

// ------------------------------------------------------------------ the mountain
const FOOT: P2[] = [[-66, -58], [-42, -70], [-4, -69], [32, -62], [49, -40], [52, -8], [50, 24], [40, 46], [18, 60], [-20, 60], [-48, 56], [-66, 50]];
/** How far inside the foot of the mountain a spot lies; negative outside. */
export const foot = grid((x, z) => { let d = 1e9, inn = false; for (let i = 0, j = FOOT.length - 1; i < FOOT.length; j = i++) { const [ax, az] = FOOT[j], [bx, bz] = FOOT[i], dx = bx - ax, dz = bz - az, t = clamp01(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)); d = min(d, hypot(x - ax - dx * t, z - az - dz * t)); if (az > z !== bz > z && x < ((bx - ax) * (z - az)) / (bz - az) + ax) inn = !inn; } return (inn ? d : -d) + 2.0 * noise(x / 10, z / 10, 701) + 0.9 * noise(x / 4.1, z / 4.1, 702); });

/** The ground before anything was built: a flat valley in the west, a higher one in the east, a saddle in the north, a ravine in the south. */
export const bare = (x: number, z: number) => {
  let y = lerp(2.2, 7.4, smoothstep(-62, 80, x));
  { const n = smoothstep(-44, -92, z), s = smoothstep(20, 124, abs(x - 4)); y = lerp(y, lerp(14, x < 4 ? 4.6 : 8.6, s), n); /* scree under the northern crags, up to the mouth of the cutting */ y = lerp(y, 20, smoothstep(-96, -70, z) * smoothstep(-40, -62, z) * smoothstep(64, 30, abs(x + 12))); }
  /* the olive terraces in the east climb to the foot of the rock */ { const top = lerp(13.3, 9.2, smoothstep(-16, 2, z)); y = lerp(y, max(y, top), smoothstep(88, 55, x) * smoothstep(0, 24, x) * smoothstep(56, 30, z) * smoothstep(-88, -58, z)); }
  /* a ledge along the southern foot, at the height of the railway */ { const l = lerp(3, RAIL.y, smoothstep(-58, -14, x)); y = lerp(y, l, smoothstep(26, 50, z) * smoothstep(-86, -58, x)); }
  const d = dStream(x, z), w = waterAt(x), rag = 2.2 * noise(x / 13, z / 13, 703);
  if (southOf(x, z)) { y = lerp(5.4, 8.4, smoothstep(-110, 0, x)) + 3.2 * smoothstep(116, 132, z) + 30 * smoothstep(134, 214, z); y = lerp(w + 0.7, y, smoothstep(4.5, 23, d + rag)); } else y = lerp(w + 0.7, y, smoothstep(4.5, lerp(16, 24, smoothstep(-70, -20, x)), d + rag));
  y += 34 * smoothstep(-130, -216, z) + 26 * smoothstep(198, 232, abs(x)) * smoothstep(8, 30, d); y += (0.55 * noise(x / 19, z / 19, 704) + 0.18 * noise(x / 6, z / 6, 705)) * smoothstep(5, 14, d); return y;
};
export { abs, hypot, max, min, sqrt };
