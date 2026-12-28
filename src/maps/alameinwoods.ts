import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import type { Heightfield } from '../physics/Heightfield';
import type { Plant } from '../render/Jungle';
import { noise } from './Land';
import { BASES, BELTS, HOLLOWS, PITS, RAIL, WELL, alamein, ridge } from './alamein';
import { lane } from './alameindress';
import { POOL, QUARRY, fromQuarry, quarryTop } from './alameinclay';
import { seg } from './shapes';
/** What grows at El Alamein: thorn bushes and tufts of dry grass on the plain, thicker in the hollows where dew gathers; palms only in the stationmaster's garden, at the well behind the dunes and at the pool of the quarry. */
type Pick = readonly (readonly [string, number])[];
/** Plants with a place of their own: kind, x, z, size, turn. */
const LONE: readonly (readonly [string, number, number, number, number])[] = [
  // the garden of the stationmaster and the yard
  ['dateA', -107.6, -175.6, 0.95, 0.3], ['dateB', -101.6, -175.0, 1.0, 2.0], ['dateC', -108.4, -165.6, 1.0, 4.1], ['pom', -101.4, -166.4, 1.0, 1.0], ['pom', -105.8, -167.2, 0.9, 3.0], ['oleander', -98.4, -170.4, 1.0, 0.4], ['dateD', -88.4, -163.6, 0.86, 1.4], ['dateB', -26.0, -161.2, 0.95, 5.0], ['boug', -96.6, -177.0, 1.0, 0.6],
  // the well behind the dunes, west; a few palms in the east
  ['dateA', -186.4, -226.0, 0.9, 1.0], ['dateB', -191.0, -229.4, 1.0, 2.4], ['dateC', -182.6, -231.0, 1.0, 0.4], ['dateE', -194.8, -223.8, 0.95, 3.6], ['dateY', -188.0, -221.4, 1.0, 5.0], ['tamarisk', -179.0, -224.6, 1.1, 2.0], ['tamarisk', -197.4, -230.4, 1.0, 0.7],
  ['dateB', 152.4, -229.0, 0.95, 0.2], ['dateD', 158.0, -232.4, 0.9, 3.1], ['dateY', 149.2, -233.8, 1.0, 1.9], ['tamarisk', 160.6, -226.0, 1.1, 4.0],
];
export function plants(hf: Heightfield): Plant[] {
  const { land, things, mounds } = alamein(), r = new Rng(1023), out: Plant[] = [], tall: [number, number][] = [];
  const plant = (kind: string, x: number, z: number, scale: number, rot: number, y = hf.height(x, z), sink = 0.03) => { out.push({ kind, x, y: y - sink, z, scale, rot }); }, tree = (kind: string, x: number, z: number, s: number, rot: number, y?: number) => { tall.push([x, z]); plant(kind, x, z, s, rot, y, 0.06); };
  const one = (l: Pick) => { let s = 0; for (const [, w] of l) s += w; let q = r.next() * s; for (const [n, w] of l) if ((q -= w) <= 0) return n; return l[0][0]; };
  // things by squares of eight metres, so that nothing grows through them
  const by = new Map<number, [number, number][]>(), key = (x: number, z: number) => Math.floor((x + 500) / 8) * 256 + Math.floor((z + 500) / 8); for (const t of things.items) if (t.n !== 'rata' && t.n !== 'duckboard') { const k = key(t.x, t.z), l = by.get(k); if (l) l.push([t.x, t.z]); else by.set(k, [[t.x, t.z]]); }
  const near = (x: number, z: number, d: number) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const [u, v] of by.get(key(x + a * 8, z + b * 8)) ?? []) if ((u - x) ** 2 + (v - z) ** 2 < d * d) return true; return false; };
  const base = (x: number, z: number, d: number) => Object.values(BASES).some((b) => Math.hypot(b.x - x, b.z - z) < d), pit = (x: number, z: number) => Math.hypot(x - QUARRY.x, z - QUARRY.z) < 58 && quarryTop(x, z) > -90, halt = (x: number, z: number) => x > -90 && x < -36 && z < -166;
  for (const [k, x, z, s, a] of LONE) tree(k, x, z, s, a);
  // ---- the pool of the quarry: reeds in its edge, two palms and an oleander beside it
  { const F = QUARRY.floor; for (let i = 0; i < 46; i++) { const a = r.range(0, 6.283), d = POOL.r * r.range(0.86, 1.02), x = POOL.x + Math.cos(a) * d, z = POOL.z + Math.sin(a) * d; if (Math.sin(a * 2 + 1) < -0.1) continue; plant('reed', x, z, r.range(0.55, 0.9), r.range(0, 6), F - 0.12, 0.12); } for (const [k, u, v, s] of [['dateC', 1.2, -4.0, 0.95], ['dateE', 15.6, -5.0, 0.9], ['oleander', 13.8, -11.2, 0.9], ['dateZ', 3.6, -12.0, 0.9]] as const) { const [x, z] = fromQuarry(u, v); tree(k, x, z, s, r.range(0, 6), F); } }
  // ---- bushes: tamarisks in the hollows and along the railway, prickly bushes singly
  for (let k = 0; k < 900; k++) { const x = r.range(-400, 400), z = r.range(-300, 260); let low = 0; for (const [a, b, R] of HOLLOWS) low = Math.max(low, 1 - Math.hypot(x - a, z - b) / R); const p = low > 0.1 ? 0.24 : z < -192 ? 0.07 : 0.03; if (r.next() > p || lane(x, z) < 6 || near(x, z, 4) || base(x, z, 24) || pit(x, z) || halt(x, z) || Math.hypot(x, z - 4) < 16 || BELTS.some(({ p: l, w }) => seg(x, z, l)[0] < w / 2 + 1) || PITS.some((q) => Math.hypot(q[0] - x, q[1] - z) < q[3] + 3) || Math.abs(hf.height(x, z) - RAIL + 0.42) < 0.1 && z < -170 && z > -214 || hf.normal(x, z).y < 0.8 || tall.some(([a, b]) => (a - x) ** 2 + (b - z) ** 2 < 30)) continue; tree(one([['tamarisk', 1], ['scrub', 0.5], ['agave', 0.12]]), x, z, r.range(0.7, 1.1), r.range(0, 6.283)); }
  // ---- on every mound of sand the bush that holds it together, tufts in its lee
  for (const m of mounds) { const a = r.next(); if (near(m.x, m.z, 2.4)) continue; if (m.r > 2.7 && a < 0.45) tree('tamarisk', m.x, m.z, r.range(0.55, 0.85) * (m.r / 3.2), r.range(0, 6.283)); else plant(a < 0.8 ? 'scrub' : 'halfa', m.x, m.z, r.range(0.9, 1.3), r.range(0, 6.283), undefined, 0.08); for (let i = 0; i < 3; i++) { const b = r.range(-0.9, 2.2), d = m.r * r.range(0.4, 0.95); plant(r.next() < 0.6 ? 'scrubS' : 'halfaS', m.x + Math.cos(b) * d, m.z + Math.sin(b) * d, r.range(0.7, 1.1), r.range(0, 6.283)); } }
  // ---- the well with the wind pump
  for (const [k, x, z, s] of [['dateB', -7.5, 2.0, 0.95], ['dateD', -5.6, -4.8, 0.85], ['dateY', 6.8, -5.2, 1.0], ['tamarisk', 8.4, 3.6, 0.9], ['oleander', 5.4, 5.0, 0.8]] as const) tree(k, WELL.x + x, WELL.z + z, s, r.range(0, 6.283));
  // ---- thorns and dry grass: in patches, on the ground the lorries have not beaten
  const STEP = 2.7; for (let z = -292; z < 292; z += STEP) for (let x = -432; x < 432; x += STEP) {
    const X = x + r.next() * STEP, Z = z + r.next() * STEP, a = r.next(), s = land.surf[land.index(X, Z)]; if (a > 0.42 || s === 6 || s === 3 || s === 18 || (s === 9 && a > 0.05) || (s === 4 && a > 0.10)) continue; const n = noise(X / 21, Z / 21, 501) * 0.5 + 0.5, m = noise(X / 6, Z / 6, 502) * 0.5 + 0.5, far = Math.max(0, Math.abs(X) - 385, Math.abs(Z) - 240) > 0 ? 0.6 : 1, p = (s === 5 ? 0.34 : s === 16 ? 0.07 : 0.045 + 0.30 * smoothstep(0.52, 0.80, n)) * (0.4 + 1.1 * m) * (ridge(X, Z) > 2 ? 0.6 : 1) * far; if (a > p || pit(X, Z) || halt(X, Z) || base(X, Z, 17) || near(X, Z, 1.9) || (Z < -170 && Z > -216 && Math.abs(hf.height(X, Z) - RAIL + 0.42) < 0.12) || hf.height(X, Z) < 1.4) continue;
    plant(one([['halfa', s === 16 ? 1.3 : 0.4], ['halfaS', 0.8], ['scrub', s === 16 ? 0.05 : 0.45], ['scrubS', 0.95]]), X, Z, r.range(0.65, 1.15), r.range(0, 6.283));
  }
  return out;
}
