import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { beside, curve, grid, type P2 } from './shapes';
/** Dockyard Island: where everything lies. Three dry docks are cut into the western shore of a rocky island, side by side, like the gaps of a comb: whoever goes south or north has to get past every one of them, over the gates, through the bottom, over the ship that stands in the middle one, or round the heads of the docks. x = east, z = south, y = up, metres; the sea lies at 0. The docks themselves are models (tools/blender/telakka.py) and use the same numbers. The drawn plan is in plans/telakka/plan.md. */
export const SIZE = 448, EDGE = [-128, -190, 172, 190] as const;
export type P3 = [x: number, y: number, z: number];
/** Height of the quays, floor of the docks. */
export const Y = { quay: 2.2, floor: -5.8, bed: -7 } as const;
/** The docks: middle line, half the width of the floor, half the width between the upper edges, inner end, end of the stair there. */
export const DOCKS = [{ z: -52, a: 8, top: 11.2, x1: 14, end: 26.6 }, { z: 0, a: 12, top: 15.2, x1: 30, end: 42.6 }, { z: 52, a: 8, top: 11.2, x1: 14, end: 26.6 }] as const;
export const WEST = -84, HEAD = 2.6;
/** The two culverts under the quays with the shafts of their pump houses: x0, x1, z0, z1. */
export const CULVERTS = [[-49, -40.4, -44, -12], [-1.6, 7, 12, 38.6]] as const;
export const SHAFTS = [[-44.4, -42.2, -33, -19.6], [0.2, 2.4, 23.8, 37.2]] as const;
const { abs, hypot, max, min } = Math;
/** Metres outside the hollow of a dock; negative inside. */
export const dock = (x: number, z: number, i: number) => { const d = DOCKS[i], dz = abs(z - d.z); return min(max(dz - d.top, x - d.x1), max(dz - HEAD - 0.5, x - d.end)); };
export const inDock = (x: number, z: number) => min(dock(x, z, 0), dock(x, z, 1), dock(x, z, 2));
/** Here the ground gives way under the models: docks, culverts, the wall towards the sea. */
export const hollow = (x: number, z: number) => abs(z) < 75.5 && x < 46 && (inDock(x, z) < 0.05 || x < WEST + 0.5 || CULVERTS.some(([a, b, c, d]) => x > a + 0.9 && x < b - 0.9 && z > c && z < d - 0.9));

// ------------------------------------------------------------------ the island
/** The shore, clockwise from the north corner of the quays. */
const COAST: P2[] = [[-84, -75], [-93, -82], [-103, -92], [-98, -101], [-88, -106], [-88, -112], [-100, -118], [-106, -130], [-96, -146], [-78, -156], [-62, -168], [-40, -184], [-10, -194], [26, -196], [62, -188], [92, -172], [120, -152], [142, -124], [150, -92], [153, -52], [157, -12], [156, 28], [149, 58], [135, 80], [116, 90], [101, 98], [97, 108], [103, 118], [120, 126], [128, 140], [112, 160], [82, 176], [46, 188], [10, 195], [-30, 193], [-58, 180], [-78, 162], [-98, 148], [-115, 128], [-117, 106], [-106, 90], [-92, 80], [-84, 75]];
/** Metres inland from the edge of the water; negative at sea. */
export const inland = grid((x, z) => { if (abs(z) < 75 && x < 0) return x - WEST; let d = 1e9, inn = false; for (let i = 0, j = COAST.length - 1; i < COAST.length; j = i++) { const [ax, az] = COAST[j], [bx, bz] = COAST[i], dx = bx - ax, dz = bz - az, t = clamp01(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)); d = min(d, hypot(x - ax - dx * t, z - az - dz * t)); if (az > z !== bz > z && x < ((bx - ax) * (z - az)) / (bz - az) + ax) inn = !inn; } const near = smoothstep(74, 82, abs(z)) + smoothstep(-60, -40, x); return (inn ? d : -d) + (1.7 * noise(x / 11, z / 11, 801) + 0.7 * noise(x / 4.3, z / 4.3, 802)) * clamp01(near); });
/** The backbone of the island: a ridge of granite along the east, highest above the works. */
const SPINE: P2[] = curve([[70, -130], [98, -106], [120, -80], [131, -40], [134, 4], [127, 42], [112, 64]], 8), dSpine = beside([SPINE], 40);
const spineY = (z: number) => lerp(lerp(13.6, 15.2, smoothstep(-90, -50, z)), 6.5, smoothstep(14, 66, z));
/** Bare rock that sticks out of the wood: x, z, radius, height, how much of it is a level top. */
const KNOLLS: [number, number, number, number, number][] = [[-88, 113, 27, 9.2, 0.5], [97, -106, 36, 13.4, 0.52], [-14, -122, 23, 7.8, 0.3], [18, 122, 23, 7.8, 0.3], [-40, 150, 17, 6.4, 0.3], [42, -152, 17, 6.6, 0.3], [30, -104, 11, 4.6, 0.3], [-30, 100, 11, 4.6, 0.3], [70, 60, 13, 5, 0.3], [-52, -84, 9, 3.8, 0.2]];
export const bare = (x: number, z: number) => {
  const e = inland(x, z); if (e < 0) return max(Y.bed, -0.25 + e * 0.32 - 0.02 * e * e * 0.1);
  let y = lerp(0.05, 2.6, smoothstep(0, 9, e)) + 1.5 * smoothstep(10, 60, e) * smoothstep(80, 110, abs(z)); y += 0.55 * noise(x / 21, z / 21, 803) + 0.2 * noise(x / 7, z / 7, 804);
  { const d = dSpine(x, z) + 2.4 * noise(x / 9, z / 9, 805), h = spineY(z); y = lerp(y, max(y, h), smoothstep(27, 9, d) * smoothstep(1, 11, e)); }
  for (const [a, b, r, h, k] of KNOLLS) { const d = hypot(x - a, z - b) + (2.2 * noise(x / 8, z / 8, 806) + 0.9 * noise(x / 3.5, z / 3.5, 807)) * (r / 25); if (d < r) y = lerp(y, max(y, h), smoothstep(r, r * k, d) * smoothstep(0, 7, e)); }
  return y;
};
export { abs, hypot, max, min };
