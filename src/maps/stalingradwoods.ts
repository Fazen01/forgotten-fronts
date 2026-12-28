import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import type { Heightfield } from '../physics/Heightfield';
import type { Plant } from '../render/Jungle';
import { noise } from './Land';
import { BASES, BIG, FLAGS, RAMPS, YARD, bank, inHall, overFlue, stalingrad } from './stalingrad';
import { seg } from './shapes';
/** What still stands of trees and bushes round the steel works after two months of battle, late in October: gardens with splintered fruit trees and brambles, dead straw in the open, brown scrub on the river bank. Between the halls hardly anything grows. */
const LONE: readonly (readonly [string, number, number, number, number])[] = [
  /* the little square between the workers' houses */ ['snagB', -127, 33, 0.95, 0.4], ['snagA', -154, 28, 0.9, 2.2], ['snagB', -133, 40, 0.8, 4], ['shard', -151, 39, 1, 1], ['snagA', -168, 50, 0.95, 5],
  /* before the power house */ ['snagA', 72, -82, 0.9, 1.1], ['snagB', 112, -88, 0.95, 3], ['shard', 82, -78, 1, 0.3],
];
export function plants(hf: Heightfield): Plant[] {
  const { land, things } = stalingrad(), r = new Rng(1010), out: Plant[] = [], cells = new Map<number, [number, number, number][]>(), key = (x: number, z: number) => Math.floor((x + 400) / 12) * 256 + Math.floor((z + 400) / 12), add = (x: number, z: number, d: number) => { const k = key(x, z), l = cells.get(k); if (l) l.push([x, z, d]); else cells.set(k, [[x, z, d]]); };
  const clear = (x: number, z: number, d: number) => { for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) for (const [u, v, w] of cells.get(key(x + a * 12, z + b * 12)) ?? []) if (Math.abs(u - x) < w + d && Math.abs(v - z) < w + d) return false; return true; }; for (const t of things.items) add(t.x, t.z, BIG[t.n] ?? (/^(duckboard|trenchpost)/.test(t.n) ? 0.4 : /^trench/.test(t.n) ? 1.1 : 1.9));
  const one = (l: readonly (readonly [string, number])[]) => { let s = 0; for (const [, w] of l) s += Math.max(0, w); let q = r.next() * s; for (const [n, w] of l) if ((q -= Math.max(0, w)) <= 0) return n; return l[0][0]; }, plant = (kind: string, x: number, z: number, scale: number, rot: number, sink = 0.04) => out.push({ kind, x, y: hf.height(x, z) - sink, z, scale, rot }), ways = RAMPS.map(({ p, half }) => ({ l: p.map(([x, z]) => [x, z] as [number, number]), half }));
  const free = (x: number, z: number, d: number) => !inHall(x, z, 1 + d) && !overFlue(x, z, 0.4 + d) && !(x > -84 && x < -40 && z > YARD.z0 - 3 && z < YARD.z1 + 3) && !(Math.abs(x - 65) < 27 && Math.abs(z - 48) < 16) && !ways.some((w) => seg(x, z, w.l)[0] < w.half + 0.6 + d) && !FLAGS.some((f) => Math.hypot(f.x - x, f.z - z) < 5 + d) && !Object.values(BASES).some((b) => Math.hypot(b.x - x, b.z - z) < 15 + d) && clear(x, z, d), tree = (k: string, x: number, z: number, s: number, a: number) => { add(x, z, 1.4); plant(k, x, z, s, a, 0.08); };
  for (const [k, x, z, s, a] of LONE) tree(k, x, z, s, a);
  /** 1 in the gardens in the south and round the burnt cabins in the north, 0 between the halls. */ const garden = (x: number, z: number) => Math.max(smoothstep(114, 126, z), smoothstep(-92, -104, z) * smoothstep(58, 48, x) * smoothstep(-132, -120, x) * 0.8, smoothstep(-206, -232, x));
  const S = 7.4; for (let z = -300; z < 300; z += S) for (let x = -306; x < bank(z) - 3; x += S) { const X = x + r.next() * S, Z = z + r.next() * S, a = r.next(), g = garden(X, Z), far = X < -232 || Math.abs(Z + 4) > 174, n = hf.normal(X, Z).y; if (a > g * (far ? 0.55 : 0.34) + (X < -112 ? 0.06 : 0) || n < 0.88 || land.open[land.index(X, Z)] > 0.5 || !free(X, Z, 1.3)) continue; const s = land.surf[land.index(X, Z)]; if (s === 4 || s === 7 || s === 15) continue; tree(one([['snagA', 0.9], ['snagB', 1], ['shard', 0.8], ['snagC', far ? 0.7 : 0.12]]), X, Z, r.range(0.75, 1.05), r.range(0, 6.283)); }
  const N = 2.1; for (let z = -230; z < 230; z += N) for (let x = -290; x < 152; x += N) {
    const X = x + r.next() * N, Z = z + r.next() * N, i = land.index(X, Z), s = land.surf[i], a = r.next(), b = r.next(), d = X - bank(Z), y = land.h[i]; if (s === 4 || s === 9 || s === 15 || y < 1.6) continue; const slope = d > -2 && y < 14.8, g = garden(X, Z), c = noise(X / 9, Z / 9, 92) * 0.5 + 0.5, e = noise(X / 5, Z / 5, 93) * 0.5 + 0.5, bare = s === 6 || s === 7 || s === 3;
    const want = slope ? 0.26 * smoothstep(0.4, 0.62, c) : s === 7 ? 0.05 * smoothstep(0.55, 0.7, e) : s === 6 ? 0.05 * smoothstep(0.5, 0.7, e) : s === 3 ? 0.16 * smoothstep(0.42, 0.6, c) : (0.10 + 0.34 * g) * smoothstep(0.34, 0.6, c) + 0.05; if (a > want * (X < -232 || Math.abs(Z + 4) > 174 ? 0.4 : 1) || !free(X, Z, -0.8)) continue;
    const k = one([['straw', 1], ['strawB', bare ? 0.35 : 0.6], ['bramble', (g + (slope ? 0.8 : 0)) * 0.55 * smoothstep(0.5, 0.7, e)], ['twigs', 0.25 * g], ['beechS', (g * 0.07 + (slope || s === 3 ? 0.12 : 0)) * smoothstep(0.45, 0.65, e)], ['hedge', g * 0.012], ['juniper', 0]]); if (/hedge|beechS|bramble/.test(k) && !free(X, Z, 0.6)) continue; plant(k, X, Z, r.range(0.75, 1.15), b * 6.283);
  } return out;
}
