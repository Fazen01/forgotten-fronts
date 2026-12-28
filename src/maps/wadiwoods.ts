import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import { DRY, type Heightfield } from '../physics/Heightfield';
import type { Plant } from '../render/Jungle';
import { noise } from './Land';
import { BASES, FLAGS, GARDENS, JESSOUR, LOTS, OASIS, PATHS, POOLS, ROADS, WADI, green, wadi } from './wadi';
import { FORUM, HILL, KSAR, MOUTHS, PITS, PLAIN, TOWER, hillTop, pits } from './wadiclay';
import { beside, seg, type P2 } from './shapes';
/** What grows in the desert: a wood of date palms round the water, reeds and oleander on the banks, pomegranates in the gardens, bougainvillea on the white houses, old olive trees behind the dry walls, hedges of prickly pear along the tracks, thorns and halfa grass on the plain. Green stands only where water is: one sees from afar where the wadi runs. */
type Pick = readonly (readonly [string, number])[];
/** Plants with a place of their own: kind, x, z, size, turn. */
const LONE: readonly (readonly [string, number, number, number, number])[] = [
  // three palms by the well of the pit houses, two before the British camp: everybody finds the way by them
  ['dateA', -61.5, 27, 0.92, 0.3], ['dateB', -58.2, 29.6, 1.0, 2.0], ['dateC', -64.2, 30.4, 1.0, 4.1], ['dateB', -133, 21, 1.0, 1.1], ['dateE', -129.5, 24, 1.0, 5.2],
  // the Roman town and the Italian camp
  ['dateD', 57.5, 14.5, 0.86, 1.0], ['dateB', 60.6, 17.2, 0.95, 3.4], ['dateA', 107, 13.5, 0.9, 2.2], ['dateC', 110.4, 11.2, 1.0, 0.2], ['oliveA', 128, 8.5, 1.1, 0.9], ['oliveB', 133.5, 11, 1.0, 2.9],
  // at the foot of the ksar
  ['oliveA', -27, 11, 1.05, 1.0], ['oliveB', -33, -9, 1.1, 2.0], ['dateE', 24.5, 31.5, 1.0, 0.8],
  // the tomb and the shore
  ['dateD', -6.2, 85.4, 0.9, 0.6], ['dateA', -5.4, 76.2, 0.88, 2.4], ['dateE', -12.6, 87.6, 1.0, 3.9],
  // the village
  ['dateA', 14.6, 63.6, 0.9, 1.7], ['dateC', 29.6, 39.4, 1.0, 0.4], ['oliveA', 11.5, 53.4, 0.95, 2.0], ['boug', 20.6, 40.6, 1.0, 0.9], ['boug', 13.2, 38.2, 0.9, 2.9],
  // bougainvillea up the white walls: it looks away from the wall
  ['bougW', 26.05, 42.16, 0.9, Math.PI], ['bougW', 18.76, 60.1, 1.05, -Math.PI / 2], ['bougW', 24.7, 55.76, 0.92, Math.PI], ['bougW', 20.6, 31.6, 0.8, -0.13], ['bougW', 8.3, 39.86, 1.1, Math.PI], ['bougW', -0.34, 54.2, 1.25, -Math.PI / 2], ['bougW', -6.86, 82.0, 0.85, Math.PI / 2],
];
/** Hedges of prickly pear: from, to. They hide a man and stop him, but no bullet. */
const HEDGES: readonly (readonly [number, number, number, number])[] = [[-126, 34, -111, 40], [-104, 40.5, -92, 42], [-70, 37, -60, 33], [-116, -14, -122, -30], [30, 24, 38, 18], [60, 20, 71, 23.5], [100, 24.5, 112, 18.5], [126, -8, 118, -20], [38, 60, 40, 72], [-52, 58, -44, 63], [-26, 34, -21, 42], [70, -46, 82, -48], [88, 40, 97, 32]];
export function plants(hf: Heightfield): Plant[] {
  const { land, things } = wadi(), r = new Rng(406), out: Plant[] = [], tall = new Map<number, P2[]>(), key = (x: number, z: number) => Math.floor((x + 400) / 9) * 256 + Math.floor((z + 400) / 9), toWadi = beside([WADI], 24);
  const note = (x: number, z: number) => { const k = key(x, z), l = tall.get(k); if (l) l.push([x, z]); else tall.set(k, [[x, z]]); }, close = (x: number, z: number, d: number) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const [u, v] of tall.get(key(x + a * 9, z + b * 9)) ?? []) if ((u - x) ** 2 + (v - z) ** 2 < d * d) return true; return false; };
  const one = (l: Pick) => { let s = 0; for (const [, w] of l) s += Math.max(0, w); let q = r.next() * s; for (const [n, w] of l) if ((q -= Math.max(0, w)) <= 0) return n; return l[0][0]; }, tideAt = (x: number, z: number) => land.tide?.[land.index(x, z)] ?? DRY, deep = (x: number, z: number) => { const t = tideAt(x, z); return t <= DRY ? -9 : t - hf.height(x, z); };
  const plant = (kind: string, x: number, z: number, scale: number, rot: number, sink = 0.03) => { out.push({ kind, x, y: hf.height(x, z) - sink, z, scale, rot }); }, tree = (kind: string, x: number, z: number, scale: number, rot: number) => { note(x, z); plant(kind, x, z, scale, rot, 0.06); };
  const lines = [...ROADS, ...PATHS], inGarden = (x: number, z: number, d = 0) => GARDENS.some(([a, b, w, l]) => Math.abs(x - a) < w + d && Math.abs(z - b) < l + d), hill = (x: number, z: number) => Math.hypot((x - HILL.x) / 39, (z - HILL.z) / 34) < 1, ksar = (x: number, z: number, d = 0) => Math.abs(x) < 19 + d && Math.abs(z) < 14 + d, forum = (x: number, z: number, d = 0) => x > FORUM.x0 - d && x < FORUM.x1 + d && z > FORUM.z0 - d && z < FORUM.z1 + d;
  const free = (x: number, z: number, d: number) => !LOTS.some(([, a, b, , q]) => Math.hypot(a - x, b - z) < q + d) && !FLAGS.some((f) => Math.hypot(f.x - x, f.z - z) < 4.5 + d) && !Object.values(BASES).some((b) => Math.hypot(b.x - x, b.z - z) < 15 + d) && !lines.some((l) => seg(x, z, l)[0] < 1.7 + d) && !hill(x, z) && !ksar(x, z, 3 + d) && !forum(x, z, 1 + d) && Math.hypot(x - TOWER.x, z - TOWER.z - 3) > 18.5 + d && !things.items.some((t) => Math.hypot(t.x - x, t.z - z) < 1.6 + d);
  for (const [k, x, z, s, a] of LONE) tree(k, x, z, s, a);
  // ---- the palms: closest round the water, thinner towards the rim, and up the wadi as far as the ponds reach
  const STEP = 4.3; for (let z = -20; z < 112; z += STEP) for (let x = -78; x < 60; x += STEP) {
    const X = x + r.next() * STEP, Z = z + r.next() * STEP, a = r.next(), g = green(X, Z), d = toWadi(X, Z), up = smoothstep(-14, 34, Z) * (Z < 62 ? smoothstep(10.5, 6, d) : smoothstep(8, 5, d) * 0.5) * (d > 4 ? 1 : 0), p = Math.max(smoothstep(0.12, 0.8, g) * 0.62, up * 0.72); if (a > p || deep(X, Z) > 0.03 || !free(X, Z, 0.4) || inGarden(X, Z, 0.2) || hf.normal(X, Z).y < 0.70 || close(X, Z, 3.3)) continue;
    const k = one([['dateA', 1], ['dateB', 0.9], ['dateC', 0.55], ['dateD', 0.55 * g], ['dateE', 0.6], ['dateY', 0.55]]); tree(k, X, Z, r.range(0.82, 1.1), r.range(0, 6.283)); if (k !== 'dateY' && r.next() < 0.4) plant('fronds', X + r.range(-1.4, 1.4), Z + r.range(-1.4, 1.4), r.range(0.8, 1.1), r.range(0, 6));
  }
  // ---- the shores: reeds in the shallow water, oleander and young palms above it
  for (let z = 14; z < 100; z += 1.15) for (let x = -56; x < 12; x += 1.15) { const X = x + r.next(), Z = z + r.next(), d = deep(X, Z), n = noise(X / 5, Z / 5, 311) * 0.5 + 0.5; if (tideAt(X, Z) <= DRY || lines.some((l) => seg(X, Z, l)[0] < 1.6) || LOTS.some(([, a, b, , q]) => Math.hypot(a - X, b - Z) < q + 0.4)) continue; if (d > -0.16 && d < 0.26 && n > 0.52 && r.next() < 0.7) plant('reed', X, Z, r.range(0.7, 1.05), r.range(0, 6.283), 0.1); else if (d < -0.12 && n > 0.40 && r.next() < 0.13 && !close(X, Z, 2.2) && free(X, Z, 0)) tree(one([['oleander', 1], ['dateZ', 0.7], ['tamarisk', 0.35]]), X, Z, r.range(0.8, 1.1), r.range(0, 6.283)); }
  // ---- gardens: rows of green, pomegranates at the corners
  for (const [a, b, w, l] of GARDENS) { for (let u = -w + 0.5; u < w; u += 0.72) for (let v = -l + 0.5; v < l; v += 0.62) if (Math.abs(((u + w) % 2.9) - 0.4) > 0.3) plant('crop', a + u + r.range(-0.1, 0.1), b + v + r.range(-0.1, 0.1), r.range(0.65, 1.0), r.range(0, 6.283)); for (const [u, v] of [[-1, -1], [1, 1], [-1, 1]]) tree(r.next() < 0.7 ? 'pom' : 'dateC', a + u * (w - 1), b + v * (l - 1), r.range(0.85, 1.1), r.range(0, 6)); }
  // ---- olive trees behind the dry walls
  for (const [x, z, a, L] of JESSOUR) { const c = Math.cos(a), s = Math.sin(a); for (let u = -L / 2 + 3; u < L / 2 - 1; u += 6.2) { const v = 4.6 * Math.sign(z) + r.range(-0.8, 0.8), X = x + (u + r.range(-0.8, 0.8)) * c + v * s, Z = z - u * s + v * c; if (free(X, Z, 0)) tree(r.next() < 0.6 ? 'oliveA' : 'oliveB', X, Z, r.range(0.85, 1.12), r.range(0, 6.283)); } }
  // ---- hedges of prickly pear
  for (const [x0, z0, x1, z1] of HEDGES) { const L = Math.hypot(x1 - x0, z1 - z0); for (let u = 0; u <= L; u += 1.25) { if (noise(u / 3, x0, 321) < -0.42) continue; const X = x0 + ((x1 - x0) * u) / L + r.range(-0.35, 0.35), Z = z0 + ((z1 - z0) * u) / L + r.range(-0.35, 0.35); if (lines.some((l) => seg(X, Z, l)[0] < 2.2)) continue; tree(one([['cactusA', 1], ['cactusB', 0.8]]), X, Z, r.range(0.85, 1.15), r.range(0, 6.283)); if (r.next() < 0.35) plant('cactusC', X + r.range(-1.4, 1.4), Z + r.range(-1.4, 1.4), r.range(0.8, 1.2), r.range(0, 6)); } }
  // ---- what the plain has: tamarisks in the low places, thorns, halfa grass, now and then an agave
  for (let z = -112; z < 112; z += 7) for (let x = -172; x < 172; x += 7) { const X = x + r.next() * 7, Z = z + r.next() * 7, y = hf.height(X, Z), d = toWadi(X, Z), p = d > 4.5 && d < 11 ? 0.35 * smoothstep(-110, -30, Z) : y < PLAIN + 0.3 ? 0.10 : 0.018; if (green(X, Z) > 0.3 || r.next() > p || !free(X, Z, 1) || close(X, Z, 3) || hf.normal(X, Z).y < 0.72) continue; tree(one([['tamarisk', 1], ['cactusB', d < 11 ? 0 : 0.4], ['agave', 0.4], ['oliveB', d < 11 ? 0.2 : 0.1]]), X, Z, r.range(0.75, 1.15), r.range(0, 6.283)); }
  const NEXT = 2.3; for (let z = -124; z < 124; z += NEXT) for (let x = -190; x < 190; x += NEXT) {
    const X = x + r.next() * NEXT, Z = z + r.next() * NEXT, s = land.surf[land.index(X, Z)], a = r.next(), g = green(X, Z), n = noise(X / 13, Z / 13, 331) * 0.5 + 0.5; if (s === 6 || s === 12 || s === 3 || deep(X, Z) > 0 || inGarden(X, Z, 0.3) || hill(X, Z) || ksar(X, Z, 2) || forum(X, Z, 0) || lines.some((l) => seg(X, Z, l)[0] < 1.3) || LOTS.some(([, u, v, , q]) => Math.hypot(u - X, v - Z) < q - 0.6)) continue; const rock = s === 4, sand = s === 16;
    if (g > 0.35) { if (a < 0.62) plant(one([['green', 1], ['flowers', 0.35], ['crop', 0.3], ['halfaS', 0.3]]), X, Z, r.range(0.7, 1.2), r.range(0, 6.283)); continue; }
    if (a > (rock ? 0.07 : sand ? 0.045 : 0.10 + 0.34 * smoothstep(0.48, 0.75, n))) continue; plant(one([['halfa', sand ? 1 : 0.55], ['halfaS', 0.8], ['scrub', sand ? 0.1 : 0.65], ['scrubS', 0.75], ['agave', 0.02]]), X, Z, r.range(0.7, 1.2), r.range(0, 6.283));
  }
  // ---- the hill of the pit houses: bare on top, thorns and grass on its flanks, prickly pear along the rim of the yards
  { const solid = (x: number, z: number) => { for (const [a, b] of [[0, 0], [0.7, 0], [-0.7, 0], [0, 0.7], [0, -0.7]]) if (pits.f(x + a, hillTop(x + a, z + b) - 0.35, z + b) > 0) return false; return true; }, u = (x: number) => x - HILL.x, v = (z: number) => z - HILL.z, yard = (x: number, z: number) => Math.min(...PITS.map((p) => Math.hypot(u(x) - p.x, v(z) - p.z) - p.r)), mouth = (x: number, z: number) => MOUTHS.some((m) => { const a = (u(x) - m.x) * m.c + (v(z) - m.z) * m.s, b = (u(x) - m.x) * m.s - (v(z) - m.z) * m.c; return Math.abs(b) < 2.7 && a < 5.5 && a > -7; }), on = (kind: string, x: number, z: number, s: number) => { out.push({ kind, x, y: hillTop(x, z) - 0.05, z, scale: s, rot: r.range(0, 6.283) }); };
    for (let z = HILL.z - 32; z < HILL.z + 32; z += 1.9) for (let x = HILL.x - 36; x < HILL.x + 36; x += 1.9) { const X = x + r.next() * 1.9, Z = z + r.next() * 1.9, t = hillTop(X, Z), a = r.next(); if (t < PLAIN + 0.9 || yard(X, Z) < 1.6 || mouth(X, Z) || !solid(X, Z)) continue; const flank = smoothstep(HILL.top - 0.3, HILL.top - 2.4, t), n = noise(X / 8, Z / 8, 341) * 0.5 + 0.5; if (a < (0.04 + 0.32 * flank) * smoothstep(0.22, 0.60, n)) on(one([['halfa', 0.5], ['halfaS', 0.9], ['scrub', 0.5 * flank], ['scrubS', 0.9], ['agave', 0.1 * flank]]), X, Z, r.range(0.7, 1.15)); }
    for (const [a, b] of [[-24.5, 8.5], [-23.6, 10.1], [-22.2, 11.2], [-20.9, 12.4], [21.5, 1.6], [22.4, 3.0], [22.0, 4.6], [-3.5, -17.6], [-1.9, -18.3], [-0.2, -18.0], [23.4, -17.0], [2.2, 21.0], [3.8, 21.6], [-27.6, -9.6], [-28.4, -11.0]]) { const X = HILL.x + a, Z = HILL.z + b; if (!solid(X, Z) || yard(X, Z) < 1.4 || mouth(X, Z)) continue; note(X, Z); on(one([['cactusA', 1], ['cactusB', 0.9], ['cactusC', 0.4]]), X, Z, r.range(0.8, 1.1)); } }
  void OASIS; void POOLS; void KSAR; return out;
}
