import { clamp01 } from '../core/math';
/** Shapes of clay and rock as formulas: a function that says for every point how far it is from the surface, negative inside. Rooms, stairs and caves are simply cut out of a block. tools/clay turns such a shape into triangles; the game itself asks the formula where one can stand. */
export type Sdf = (x: number, y: number, z: number) => number;
export interface Clay {
  key: string; /** The box that is looked at. Where the shape runs out of it, it is left open: that must be under the ground. */ lo: readonly [number, number, number]; hi: readonly [number, number, number]; /** Size of the raster in metres: details smaller than this get lost. */ step: number; /** About how many triangles it may have. */ tris: number; f: Sdf; /** Very big: far from every surface the formula is only asked now and then. It must never claim to be farther from the surface than it is. */ lazy?: boolean;
  /** What it is made of here. */ /** Eyes get used to the dark: how much lighter a hall under the ground is shown than it is (1 = as it is), and the least light anywhere. */ dark?: readonly [number, number]; /** How far it is to where it is painted or plastered, metres; less than 0 = painted. */ paint?(x: number, y: number, z: number): number; mat(x: number, y: number, z: number, nx: number, ny: number, nz: number): string;
  /** Lamps that hang in it: their light is worked out once, on everything that has no paint. */ lamps?: readonly (readonly [number, number, number])[];
  /** Is there a hollow above or below this spot of the ground, less than about a metre away? Then the ground itself must lie deeper. */ hollow?(x: number, z: number): boolean;
}
/** Union and cut with a rounded seam k metres wide. */
export const smin = (a: number, b: number, k: number) => { const h = clamp01(0.5 + (0.5 * (b - a)) / k); return b + (a - b) * h - k * h * (1 - h); };
export const smax = (a: number, b: number, k: number) => -smin(-a, -b, k);
/** Block: middle, half sizes, rounded edge. */
export const block = (x: number, y: number, z: number, hx: number, hy: number, hz: number, r = 0) => { const a = Math.abs(x) - hx + r, b = Math.abs(y) - hy + r, c = Math.abs(z) - hz + r, m = Math.max(a, b, c); return (m > 0 ? Math.hypot(Math.max(a, 0), Math.max(b, 0), Math.max(c, 0)) : m) - r; };
/** Cross-section of a vaulted passage: s to the side, y above its floor, half width, height where the vault begins. The floor is left open. */
export const vault = (s: number, y: number, half: number, spring: number) => (y < spring ? Math.abs(s) - half : Math.hypot(s, y - spring) - half);
/** Straight vaulted hollow from a to b (x, z), floor at y0. */
export interface Hollow { ax: number; az: number; bx: number; bz: number; half: number; spring: number; y: number }
export const hollow = (h: Hollow, x: number, y: number, z: number) => { const dx = h.bx - h.ax, dz = h.bz - h.az, L = Math.hypot(dx, dz), u = ((x - h.ax) * dx + (z - h.az) * dz) / L, s = ((x - h.ax) * dz - (z - h.az) * dx) / L, a = vault(s, y - h.y, h.half, h.spring), b = Math.abs(u - L / 2) - L / 2, m = Math.max(a, b); return Math.max(m > 0 ? Math.hypot(Math.max(a, 0), Math.max(b, 0)) : m, h.y - y); };
/** Heights where one can stand at a spot, from the top down: solid below, at least 1.7 m of air above. */
export function floors(c: Clay, x: number, z: number, room = 1.7): number[] {
  if (x < c.lo[0] || x > c.hi[0] || z < c.lo[2] || z > c.hi[2]) return []; const o: number[] = []; let y = c.hi[1], air = 9, d = c.f(x, y, z);
  while (y > c.lo[1]) { const s = Math.max(0.12, Math.abs(d) * 0.7), n = Math.max(c.lo[1], y - s), e = c.f(x, n, z); if (d > 0 && e <= 0) { let a = n, b = y; for (let i = 0; i < 7; i++) { const m = (a + b) / 2; if (c.f(x, m, z) > 0) b = m; else a = m; } air += y - b; if (air >= room) o.push(b); air = 0; } else if (e > 0) air = d > 0 ? air + (y - n) : 0; y = n; d = e; }
  return o;
}
/** Is this point inside the clay? */
export const within = (list: readonly Clay[], x: number, y: number, z: number) => list.some((c) => x > c.lo[0] && x < c.hi[0] && z > c.lo[2] && z < c.hi[2] && y > c.lo[1] && y < c.hi[1] && c.f(x, y, z) < 0);
