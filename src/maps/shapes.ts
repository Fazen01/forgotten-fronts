import { clamp01 } from '../core/math';
import { noise } from './Land';
/** Small tools for drawing a map with formulas. */
export type P2 = [number, number];
export const turned = (l: readonly P2[]): P2[] => l.map(([x, z]) => [-x, -z]);
/** Round curve through the points. */
export const curve = (p: P2[], k = 6): P2[] => { const o: P2[] = []; for (let i = 0; i + 1 < p.length; i++) { const a = p[Math.max(0, i - 1)], b = p[i], c = p[i + 1], d = p[Math.min(p.length - 1, i + 2)]; for (let j = 0; j < k; j++) { const t = j / k, f = (q: 0 | 1) => 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t * t * t); o.push([f(0), f(1)]); } } o.push(p[p.length - 1]); return o; };
/** Distance to a line, and how far along it. */
export const seg = (x: number, z: number, l: readonly P2[]) => { let b = 1e9, at = 0, s = 0; for (let i = 0; i + 1 < l.length; i++) { const [ax, az] = l[i], [bx, bz] = l[i + 1], dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz), t = clamp01(((x - ax) * dx + (z - az) * dz) / (L * L)), d = Math.hypot(x - ax - dx * t, z - az - dz * t); if (d < b) { b = d; at = s + t * L; } s += L; } return [b, at] as const; };
const R = 262, N = 2 * R + 1;
/** Works a shape out once per metre and then only looks it up. */
export const grid = (f: (x: number, z: number) => number) => { let g: Float32Array | null = null; return (x: number, z: number) => { if (!g) { g = new Float32Array(N * N); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) g[j * N + i] = f(i - R, j - R); } const a = Math.min(N - 1.001, Math.max(0, x + R)), b = Math.min(N - 1.001, Math.max(0, z + R)), i = a | 0, j = b | 0, u = a - i, v = b - j, k = j * N + i; return (g[k] * (1 - u) + g[k + 1] * u) * (1 - v) + (g[k + N] * (1 - u) + g[k + N + 1] * u) * v; }; };
/** Distance to lines once per metre, up to reach metres: only the ground beside them is looked at. */
export const beside = (lines: readonly (readonly P2[])[], reach: number) => { let q: ((x: number, z: number) => number) | null = null; return (x: number, z: number) => { if (!q) { const g = new Float32Array(N * N).fill(reach * reach); for (const l of lines) for (let k = 0; k + 1 < l.length; k++) { const [ax, az] = l[k], [bx, bz] = l[k + 1], dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz || 1e-9, x0 = Math.max(-R, Math.floor(Math.min(ax, bx) - reach)), x1 = Math.min(R, Math.ceil(Math.max(ax, bx) + reach)), z0 = Math.max(-R, Math.floor(Math.min(az, bz) - reach)), z1 = Math.min(R, Math.ceil(Math.max(az, bz) + reach)); for (let j = z0; j <= z1; j++) for (let i = x0, o = (j + R) * N + x0 + R; i <= x1; i++, o++) { const t = clamp01(((i - ax) * dx + (j - az) * dz) / L), ex = i - ax - dx * t, ez = j - az - dz * t, d = ex * ex + ez * ez; if (d < g[o]) g[o] = d; } } q = grid((a, b) => Math.sqrt(g[(b + R) * N + a + R])); } return q(x, z); }; };
/** Smooth noise that is the same when the map is turned half round. */
export const even = (x: number, z: number, size: number, seed: number) => 0.72 * (noise(x / size, z / size, seed) + noise(-x / size, -z / size, seed));
