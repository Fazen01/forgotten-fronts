import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
/** The Railway Bank: a high railway bank runs lengthwise from camp to camp. North of it lie open fields, south of it a deep forest. tools/blender/penger.py uses the same numbers. x = east, z = south. */
export const { abs, hypot, max, min } = Math;
export const SIZE = 416, EDGE = [-166, -126, 166, 104] as const;
export const BASES = { us: { x: -146, z: 9, yaw: -Math.PI / 2 }, de: { x: 146, z: -9, yaw: Math.PI / 2 } } as const;
/** Height of the rails over the valley, half the width of the bank at its top, how far its sides reach out. */
export const TOP = 7, HALF = 4.6, RUN = 4.6;
/** The halt: the bank is wide here, to the north. */
export const YARD = { x0: -23.5, x1: 23.5, z0: -20, z1: HALF } as const;
/** Ways through the bank. */
export const HOLES = { creepW: -84, arch: -44, halt: 0, gap: 44, creepE: 84 } as const;
/** Where the bank was blown up: floor from x to x, how far the rubble reaches on both sides. */
export const GAP = { x0: 40.5, x1: 48.5, run: 12.5 } as const;
/** Paths up the side of the bank: x where they start, x at the top, side (-1 = north). */
export const CLIMBS: readonly (readonly [number, number, number])[] = [[-52, -69, -1], [58, 75, -1], [-75, -58, 1], [79, 62, 1]];
/** The road up to the halt from the fields. */ export const RAMP = { x: 19, half: 2.3, z0: -20, z1: -56 } as const;
/** The steps on the south side. */ export const STEPS = { x: 10.125, z: HALF } as const;
/** Holes in the ground for what is built into the bank: x0, x1, z0, z1 (all corners in between are lowered). */
const CUT: readonly (readonly [number, number, number, number])[] = [[-3, 3, -26, 11], [3, 14, -6, -3], [-9, -3, -16, -9], [-19, -9, -14, -11], [HOLES.arch - 3, HOLES.arch + 3, -10, 10], [HOLES.creepW - 2, HOLES.creepW + 2, -10, 10], [HOLES.creepE - 2, HOLES.creepE + 2, -10, 10]];
export const cut = (x: number, z: number) => CUT.some(([a, b, c, d]) => x >= a && x <= b && z >= c && z <= d);
export type P2 = [number, number];
/** How much of the valley there is: 1 on its floor, 0 on the two ridges where the camps lie. */
const valley = (x: number, z: number) => smoothstep(126, 94, abs(x) + 3.5 * noise(x / 26, z / 26, 861));
/** The land without the bank. */
export const bare = (x: number, z: number) => {
  const v = valley(x, z), n = 0.5 * noise(x / 23, z / 23, 862) + 0.16 * noise(x / 7, z / 7, 863); let y = z < 0 ? 0.25 : -0.25;
  y += 7.2 * smoothstep(-74, -108, z) * smoothstep(50, 14, abs(x - 4)) + 3.4 * smoothstep(-92, -124, z) * smoothstep(20, 60, abs(x - 4)); /* the rise with the chapel */
  y += 7.5 * smoothstep(80, 108, z + 0.10 * x) * (0.75 + 0.35 * noise(x / 30, 3.3, 864)); /* the wooded ridge in the south */
  y += 1.5 * smoothstep(20, 40, z) * noise(x / 15, z / 15, 865); y = lerp(TOP + 0.5 * smoothstep(20, 90, abs(z)) * noise(x / 22, z / 22, 866), y, v); return y + n * smoothstep(6, 16, abs(z));
};
/** Height of the bank at a spot, or a very low number beside it. */
export const bank = (x: number, z: number) => {
  let y = -99; const side = (d: number) => TOP - max(0, d) * (TOP / RUN);
  /* the long bank and the wide place of the halt */ { let d = abs(z) - HALF; if (z < 0) d = min(d, max(abs(x) - YARD.x1, YARD.z0 - z, 0)); y = side(d); }
  /* the breach */ if (x > GAP.x0 - GAP.run - 1 && x < GAP.x1 + GAP.run + 1) { const d = max(GAP.x0 - x, x - GAP.x1, 0), w = 0.5 * noise(x / 3, z / 3, 867); y = min(y, -0.7 + max(0, d + w) * ((TOP + 0.7) / GAP.run)); }
  /* the road up to the halt */ if (z < YARD.z0 + 1 && z > RAMP.z1 - 2) { const t = clamp01((YARD.z0 - z) / (YARD.z0 - RAMP.z1)), d = abs(x - RAMP.x) - RAMP.half; y = max(y, lerp(TOP, 0.2, t) - max(0, d) * 0.9); }
  /* the paths up its sides */ for (const [a, b, sg] of CLIMBS) { const t = (x - a) / (b - a); if (t < -0.05 || t > 1.12) continue; const h = lerp(0, TOP, clamp01(t)), mid = HALF + RUN * (1 - h / TOP) + 0.7, d = abs(z * sg - mid); if (d < 1.15) y = h; else if (z * sg > mid) y = max(y, h - (d - 1.15) * 1.5); }
  return y;
};
