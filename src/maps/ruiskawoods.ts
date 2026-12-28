import { Rng } from '../core/Rng';
import { clamp01, smoothstep } from '../core/math';
import type { Heightfield } from '../physics/Heightfield';
import type { Species, Tree } from '../render/Forest';
import type { Plant } from '../render/Jungle';
import { noise } from './Land';
import { BASES, FLAGS, riverZ, ruiskoski } from './ruiskoski';
/** What grows on Ruiskoski. Where trees and bushes stand is decided in ruiskoski.ts; here each spot gets its own kind of forest: pine heath on the dry hills, dark spruce with blueberries under it, light birch and aspen, alder and willow by the water. */
/** Bushes that belong to the plants here; everything else that lies about (rocks, logs, stumps, dead trees) stays what it was. */
export const BUSHES = new Set(['shrub', 'willow', 'juniper']);
type Pick = readonly (readonly [string, number])[];
/** The first plants are the trees of the map, in the same order. */
export function plants(hf: Heightfield): Plant[] {
  const m = ruiskoski(), r = new Rng(4711), out: Plant[] = [], land = m.land, near = new Map<number, Tree[]>(), key = (x: number, z: number) => Math.floor((x + 400) / 9) * 256 + Math.floor((z + 400) / 9);
  for (const t of m.trees) { const k = key(t.x, t.z), l = near.get(k); if (l) l.push(t); else near.set(k, [t]); }
  /** Trees around a place, not further away than d (9 at most). */
  const round = (x: number, z: number, d: number) => { let n = 0; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const t of near.get(key(x + a * 9, z + b * 9)) ?? []) if ((t.x - x) ** 2 + (t.z - z) ** 2 < d * d) n++; return n; };
  const patch = (x: number, z: number, size: number, seed: number) => noise(x / size, z / size, seed) * 0.5 + 0.5, one = (l: Pick) => { let s = 0; for (const [, w] of l) s += Math.max(0, w); let q = r.next() * s; for (const [n, w] of l) if ((q -= Math.max(0, w)) <= 0) return n; return l[0][0]; };
  /** 1 = dry sandy hill, 0 = none of that. */ const heath = (x: number, z: number) => clamp01(smoothstep(0.50, 0.66, patch(x, z, 36, 61)) + smoothstep(8, 13, hf.height(x, z)) * 0.8), leafy = (x: number, z: number) => smoothstep(0.52, 0.66, patch(x, z, 27, 62)), wetness = (x: number, z: number) => smoothstep(24, 11, Math.abs(z - riverZ(x)));
  const sort: Record<Species, 'spruce' | 'pine' | 'birch' | 'alder' | 'small'> = { spruceA: 'spruce', spruceB: 'spruce', spruceC: 'small', pineA: 'pine', pineB: 'pine', birchA: 'birch', birchB: 'birch', alderA: 'alder', limeA: 'birch', tykkyA: 'spruce', tykkyB: 'spruce', tykkyC: 'small' };
  for (const t of m.trees) {
    const h = heath(t.x, t.z), b = leafy(t.x, t.z), n = round(t.x, t.z, 9) - 1, alone = 1 - smoothstep(1, 4, n), rim = 1 - smoothstep(3, 8, n); let s = sort[t.kind]; if (s === 'spruce' && r.next() < 0.75 * h) s = 'pine'; else if (s === 'pine' && r.next() < 0.62 * (1 - h) * (1 - b)) s = 'spruce'; else if ((s === 'pine' || s === 'spruce') && r.next() < 0.6 * b * (1 - h)) s = 'birch'; else if (s === 'birch' && n > 4 && r.next() < 0.6 * (1 - b)) s = h > 0.5 ? 'pine' : 'spruce';
    const kind = s === 'alder' ? one([['alder', 1], ['rowan', 0.3]]) : s === 'small' ? (h > 0.5 ? 'pineY' : one([['youngS', 1], ['pineY', 0.25], ['rowan', 0.12]])) : s === 'birch' ? one([['birchA', 1], ['birchB', 0.35 + 0.5 * rim], ['birchC', 0.25 + 1.6 * alone], ['aspen', 0.7 * b * (1 - alone)]]) : s === 'pine' ? one([['pineA', 1], ['pineB', 0.7 * (1 - rim)], ['pineC', 2.2 * alone + 0.15]]) : one([['spruceA', 1.1 * (1 - rim)], ['spruceB', 0.9 * (1 - alone)], ['spruceD', 0.25 + 1.4 * rim], ['spruceE', 0.2 + 0.9 * rim]]);
    out.push({ kind, x: t.x, y: t.y - 0.02, z: t.z, scale: 0.84 + ((t.scale - 0.78) / 0.42) * 0.32, rot: t.rot });
  }
  for (const s of m.things.stones) if (BUSHES.has(s.n)) out.push({ kind: s.n === 'shrub' ? (s.r > 4.6 ? 'raspberry' : 'shrub') : s.n, x: s.x, y: hf.height(s.x, s.z) - 0.04, z: s.z, scale: s.s * (s.n === 'shrub' ? 0.92 : 1), rot: s.r });
  // what covers the ground under the trees; the grass of the meadows is drawn elsewhere (Meadow.ts)
  const things = new Map<number, [number, number][]>(); for (const t of m.things.items) { const k = key(t.x, t.z), l = things.get(k); if (l) l.push([t.x, t.z]); else things.set(k, [[t.x, t.z]]); } const byThing = (x: number, z: number, d: number) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const [u, v] of things.get(key(x + a * 9, z + b * 9)) ?? []) if (Math.abs(u - x) < d && Math.abs(v - z) < d) return true; return false; };
  const STEP = 1.75; for (let z = -250; z < 250; z += STEP) for (let x = -254; x < 254; x += STEP) {
    const X = x + r.next() * STEP, Z = z + r.next() * STEP, g = r.next(), i = land.index(X, Z), f = land.surf[i]; if ((f !== 5 && f !== 7) || land.open[i] > 0.5 || land.wet[i] || g > 0.8) continue; const w = smoothstep(0.5, 6, round(X, Z, 9)); if (g > 0.8 * w * (0.25 + 0.95 * smoothstep(0.34, 0.62, patch(X, Z, 6.5, 71))) || byThing(X, Z, 2.4) || [...FLAGS, ...Object.values(BASES)].some((q) => Math.hypot(q.x - X, q.z - Z) < 12)) continue;
    const h = heath(X, Z), b = leafy(X, Z), light = w * (1 - w) * 4, wet = wetness(X, Z), a = patch(X, Z, 9, 72), c = patch(X, Z, 11, 73), k = one([['blueberry', 1.5 * (1 - h) * w], ['lingon', 0.35 * w + 0.9 * h * w], ['heather', 1.2 * h * smoothstep(0.4, 0.6, a)], ['fern', (0.15 + 0.7 * wet) * w + 0.5 * b * w], ['bracken', (0.5 * light + 0.5 * b * w) * smoothstep(0.5, 0.66, c) * 2.2 * (1 - h)], ['raspberry', 0.6 * light * smoothstep(0.55, 0.7, a)], ['hay', 0.5 * light + 0.12 * b], ['green', 0.35 * light + 0.5 * wet + 0.25 * b], ['flowers', 0.25 * light], ['fireweed', 0.5 * light * smoothstep(0.58, 0.72, c)], ['tiny', 0.12 * w * (1 - h)], ['twigs', 0.18 * w]]);
    out.push({ kind: k, x: X, y: hf.height(X, Z) - 0.03, z: Z, scale: r.range(0.75, 1.25), rot: r.range(0, 6.283) });
  }
  return out;
}
