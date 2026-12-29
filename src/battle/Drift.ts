import { smoothstep, type V3 } from '../core/math';
/** How much driving snow lies between two points: the sum alone, without anything that belongs to the picture, so that the second core can do it as well. */
/** Size of the picture of the driving snow (Storm.flurry). */ export const W = 256, H = 512;
/** Thickness of the air in which a man is still just visible at this distance. */
export const thick = (sight: number) => 2.35 / sight;
/** How much of the snow in the air drives past in billows, in a quiet spell and in a gust; the rest is even haze. Both together are as thick as the sight says, so nobody sees further or less far than the bots. */
export const SHARE = [0.34, 0.56] as const;
/** So fast a gust comes over the land, metres a second: one sees it as a wall from the side the wind blows from. */ export const FAST = 15;
/** Billows: how thick the driving part of the snow is, along the wind (a), across it (c) and at a height above the eye (y). The same sum as in the shader. */
export function billow(d: Uint8Array, a: number, c: number, y = 0) { const at = (u: number, v: number) => { const x = Math.floor((u - Math.floor(u)) * W), z = Math.floor((v - Math.floor(v)) * H); return d[(z * W + x) * 4 + 3] / 255; }; return smoothstep(0.30, 0.74, 0.62 * at(a / 58 + y * 0.016, c / 74) + 0.38 * at(a / 21 + 0.31, c / 30 + y * 0.03)); }
/** The storm at one moment. */
export interface Gale { /** Metres one sees in a quiet spell and in a gust. */ calm: number; gust: number; /** Where the wind blows to. */ x: number; z: number; /** Seconds since the gust began and until it is over, and how hard it is. */ on: number; off: number; top: number; /** The even part of the snow. */ haze: number; /** How far the snow has blown. */ blown: number; /** The driving snow as numbers, and what it comes to on average. */ air: Uint8Array; mid: number }
/** How much snow drives between two points: 2.35 hides a man. The same sum as in the picture, so that bots look through the same gaps as the player. */
export function drift(w: Gale, a: V3, b: V3) {
  const { calm, gust, on, off, top } = w, dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z, d = Math.hypot(dx, dy, dz), n = d < 12 ? 2 : d < 40 ? 4 : 6; let s = 0;
  for (let i = 0; i < n; i++) { const f = (i + 0.5) / n, x = dx * f, z = dz * f, u = x * w.x + z * w.z, q = u / FAST, /* how hard the gust is there */ g = smoothstep(0, 4.2, on - q) * smoothstep(0, 7, off + q) * top, h = on - u / FAST - 2.4; s += ((1 - g) * thick(calm) * SHARE[0] + g * thick(gust) * SHARE[1]) * (billow(w.air, a.x * w.x + a.z * w.z - w.blown + u, -(a.x + x) * w.z + (a.z + z) * w.x, dy * f) / w.mid) * (1 + 0.9 * Math.exp(-h * h * 0.5) * top); }
  return w.haze * d + (s / n) * d;
}
