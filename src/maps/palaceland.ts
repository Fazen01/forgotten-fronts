import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { ISLAND, RUIN, WATER } from './palaceplan';
/** The land of the palace map as formulas: hills, pond, the mound of the ruin. */
/** Metres from the edge of the pond: negative in the water. */
export const pond = (x: number, z: number) => { let d = 1e9; for (let i = 0; i + 1 < WATER.length; i++) { const [a, b, r] = WATER[i], [c, e, s] = WATER[i + 1], dx = c - a, dz = e - b, t = clamp01(((x - a) * dx + (z - b) * dz) / (dx * dx + dz * dz)); d = Math.min(d, Math.hypot(x - a - dx * t, z - b - dz * t) - lerp(r, s, t)); } d += 1.5 * noise(x / 13, z / 13, 711) + 0.6 * noise(x / 5, z / 5, 712); return Math.max(d, ISLAND.r - Math.hypot(x - ISLAND.x, (z - ISLAND.z) * 1.25) + 0.7 * noise(x / 4, z / 4, 713)); };
/** The land as it lay before the gardeners came. */
export const wild = (x: number, z: number) => {
  const n = noise(x / 52, z / 52, 701) + 0.4 * noise(x / 19, z / 19, 702) + 0.12 * noise(x / 6, z / 6, 703), west = smoothstep(-40, -80, x); let h = 4.5 + n * lerp(0.45, 1.25, west);
  h += smoothstep(-150, -230, z) * (7 + 6 * noise(x / 70, z / 70, 704)) + smoothstep(-268, -315, x) * 7 + smoothstep(268, 315, x) * 6 - smoothstep(120, 230, z) * 2.4 * smoothstep(120, 40, Math.abs(x));
  /* swells in the park that break long views */ for (const [a, b, r, u] of [[-140, -84, 19, 3.4], [-92, -52, 14, 2.2], [-206, 34, 17, 3.0], [-148, 0, 14, 1.8], [-40, 112, 18, 2.6], [-182, 108, 20, 3.4], [96, -92, 18, 2.6], [176, 62, 18, 2.8], [60, 122, 17, 2.4], [158, -108, 18, 2.8]] as const) h += u * Math.exp(-(((x - a) ** 2 + (z - b) ** 2) / (r * r)));
  return h;
};
/** Height of the mound with the ruin, by distance from its middle. The side to the pond is steeper: there is the grotto. */
export const mound = (x: number, z: number, h: number) => { const d = Math.hypot(x - RUIN.x, z - RUIN.z), north = clamp01((RUIN.z - z) / Math.max(d, 1)), foot = 32 - 11 * north ** 2; if (d > foot + 4) return h; const t = clamp01((d - RUIN.r) / (foot - RUIN.r)), y = lerp(RUIN.y, h, t * t * (3 - 2 * t) * 0.55 + t * 0.45); return y + (0.8 * noise(x / 6, z / 6, 721)) * smoothstep(0, 0.2, t) * smoothstep(1, 0.7, t); };
