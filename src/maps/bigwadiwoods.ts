import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import type { Heightfield } from '../physics/Heightfield';
import type { Plant } from '../render/Jungle';
import { AQUEDUCT, BIG_PATHS, BIG_ROADS, CACTUS, FLAGS, FURROW, GATES, PALMERY, SABATS, TOWN, WADI, bigwadi, inTown, palms, salt } from './bigwadi';
import { Things, noise } from './Land';
import { beside, seg, type P2 } from './shapes';
import { plants as oldPlants } from './wadiwoods';
/** What grows in the new parts of the big desert map: gardens under date palms east of the river, fields between hedges of prickly pear in the west, a few palms and bougainvillea in the town. On the salt grows nothing. */
type Pick = readonly (readonly [string, number])[];
const face = Things.face, N = Math.PI / 2;
/** Plants with a place of their own: kind, x, z, size, turn. */
const LONE: readonly (readonly [string, number, number, number, number])[] = [
  // the square before the inn, the gates, the yards
  ['dateA', -11.4, 141.4, 0.95, 0.4], ['dateC', 14.6, 146.0, 1.0, 2.2], ['dateB', 4.6, 149.8, 0.9, 4.0], ['dateE', -45.4, 157.0, 0.95, 1.0], ['dateB', 50.8, 131.4, 1.0, 3.0], ['dateA', 47.2, 136.0, 0.9, 5.1], ['dateD', 34.6, 158.6, 0.9, 0.8], ['oliveA', -13.6, 202.0, 0.9, 1.6], ['pom', 3.6, 200.4, 1.0, 0.3], ['pom', -45.6, 192.6, 1.0, 2.0], ['dateC', 25.0, 202.8, 0.95, 3.3], ['pom', -31.6, 157.2, 0.9, 1.1], ['oliveB', -21.4, 203.2, 0.9, 4.4],
  // before the walls: everybody finds the gates by them
  ['dateA', -2.6, 112.4, 1.0, 0.7], ['dateB', 12.4, 111.0, 1.05, 2.9], ['dateC', 15.2, 113.6, 0.95, 5.0], ['dateB', -60.6, 157.4, 1.0, 1.4], ['dateE', -62.4, 170.4, 1.05, 3.8], ['dateA', 63.0, 136.6, 0.95, 0.2], ['dateA', -24.0, 219.6, 1.0, 2.0], ['dateC', 28.4, 220.6, 0.95, 4.6],
  // the farms
  ['oliveA', -98.6, 129.4, 1.05, 0.4], ['oliveB', -113.4, 146.6, 1.1, 3.0], ['dateB', -117.0, 131.0, 1.0, 1.0], ['oliveA', -122.6, 188.4, 1.0, 2.2], ['dateD', -126.0, 203.8, 0.95, 4.0], ['oliveB', 133.8, 184.8, 1.0, 1.2], ['dateA', 121.0, 189.8, 1.0, 5.6],
  // the ends of the salt pan
  ['tamarisk', -90, -140, 1.0, 0.3], ['tamarisk', 96, -178, 1.1, 2.0], ['tamarisk', -100, -200, 0.9, 4.0], ['tamarisk', 74, -126, 1.0, 1.0], ['dateB', -96.4, -134.4, 1.0, 2.6], ['dateE', -99.6, -131.2, 0.9, 0.6],
];
/** Bougainvillea up a white wall: which house, how far along its front (or side), size. */
const CLIMB: readonly (readonly [string, number, number, number, number, number])[] = [['x', -38.0, 137.86, 0, 1, 1.0], ['x', 10.4, 137.93, 0, 1, 1.0], ['x', 24.0, 137.05, 0, 1, 1.1], ['x', 41.6, 137.86, 0, 1, 0.9], ['x', -12.4, 160.4, -1, 0, 1.2], ['x', 6.9, 156.4, 0, -1, 1.15], ['x', 12.5, 172.2, 1, 0, 1.1], ['x', -1.2, 187.5, 0, -1, 1.0], ['x', -41.1, 179.0, -1, 0, 1.0], ['x', 16.7, 190.8, -1, 0, 1.0], ['x', -31.6, 144.85, 0, -1, 0.9], ['x', 38.8, 148.85, 0, -1, 0.9]];
export function plants(hf: Heightfield): Plant[] {
  const { land, things } = bigwadi(), r = new Rng(407), out: Plant[] = oldPlants(hf).filter((p) => Math.abs(p.z) < 105), tall = new Map<number, P2[]>(), key = (x: number, z: number) => Math.floor((x + 400) / 9) * 256 + Math.floor((z + 400) / 9);
  const note = (x: number, z: number) => { const k = key(x, z), l = tall.get(k); if (l) l.push([x, z]); else tall.set(k, [[x, z]]); }, close = (x: number, z: number, d: number) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const [u, v] of tall.get(key(x + a * 9, z + b * 9)) ?? []) if ((u - x) ** 2 + (v - z) ** 2 < d * d) return true; return false; };
  const one = (l: Pick) => { let s = 0; for (const [, w] of l) s += Math.max(0, w); let q = r.next() * s; for (const [n, w] of l) if ((q -= Math.max(0, w)) <= 0) return n; return l[0][0]; };
  const plant = (kind: string, x: number, z: number, scale: number, rot: number, sink = 0.03) => { out.push({ kind, x, y: hf.height(x, z) - sink, z, scale, rot }); }, tree = (kind: string, x: number, z: number, scale: number, rot: number) => { note(x, z); plant(kind, x, z, scale, rot, 0.06); };
  const dLine = beside([...BIG_ROADS, ...BIG_PATHS], 6), dWadi = beside([WADI], 20), dFurrow = beside([FURROW], 8), items = things.items.filter((t) => Math.abs(t.z) > 100), big = /^(funduq|gigant|hammam|bab|riad|menzel|dar|souk|kortteli|katettu|ghorfa)/;
  const free = (x: number, z: number, d: number) => !TOWN.some(([, a, b, , , q]) => Math.hypot(a - x, b - z) < q + d) && !SABATS.some(([a, b]) => Math.hypot(a - x, b - z) < 4 + d) && !FLAGS.some((f) => Math.hypot(f.x - x, f.z - z) < 4.5 + d) && !GATES.some(([a, b]) => Math.hypot(a - x, b - z) < 9 + d) && dLine(x, z) > 1.7 + d && dFurrow(x, z) > 5 && !items.some((t) => Math.hypot(t.x - x, t.z - z) < (big.test(t.n) ? 6 : 1.6) + d);
  for (const [k, x, z, s, a] of LONE) tree(k, x, z, s, a); for (const [, x, z, a, b, s] of CLIMB) plant('bougW', x + a * 0.02, z + b * 0.02, s, face(a, b)); void N;
  // ---- the gardens under the palms: palms in loose rows, green between them, pomegranates in the corners; the palms stand on beyond the walls towards the river
  for (const [a, b, w, l] of PALMERY) {
    for (let u = -w + 1.6; u < w; u += 5.2) for (let v = -l + 1.6; v < l; v += 5.0) { const X = a + u + r.range(-0.9, 0.9), Z = b + v + r.range(-0.9, 0.9); if (dWadi(X, Z) < 6 || !free(X, Z, -0.4) || close(X, Z, 3.4)) continue; tree(one([['dateA', 1], ['dateB', 0.9], ['dateC', 0.6], ['dateD', 0.5], ['dateE', 0.5]]), X, Z, r.range(0.85, 1.1), r.range(0, 6.283)); if (r.next() < 0.3) plant('fronds', X + r.range(-1.4, 1.4), Z + r.range(-1.4, 1.4), r.range(0.8, 1.1), r.range(0, 6)); }
    for (let u = -w + 0.6; u < w; u += 0.86) for (let v = -l + 0.6; v < l; v += 0.74) if (Math.abs(((u + w) % 2.9) - 0.4) > 0.34 && !close(a + u, b + v, 0.8) && noise((a + u) / 6, (b + v) / 6, 421) > -0.35) plant('crop', a + u + r.range(-0.1, 0.1), b + v + r.range(-0.1, 0.1), r.range(0.65, 1.0), r.range(0, 6.283));
    for (const [u, v] of [[-1, 1], [1, -1]]) { const X = a + u * (w - 1), Z = b + v * (l - 1); if (!close(X, Z, 2.4) && free(X, Z, 0)) tree(r.next() < 0.7 ? 'pom' : 'oliveA', X, Z, r.range(0.85, 1.1), r.range(0, 6)); }
  }
  for (let z = 112; z < 222; z += 4.6) for (let x = 54; x < 166; x += 4.6) { const X = x + r.next() * 4.6, Z = z + r.next() * 4.6, g = palms(X, Z), d = dWadi(X, Z); if (r.next() > smoothstep(0.35, 0.9, g) * 0.42 || d < 5 || !free(X, Z, 0.5) || PALMERY.some(([a, b, w, l]) => Math.abs(X - a) < w + 1.4 && Math.abs(Z - b) < l + 1.4) || hf.normal(X, Z).y < 0.72 || close(X, Z, 3.4)) continue; tree(one([['dateA', 1], ['dateB', 1], ['dateC', 0.6], ['dateE', 0.6], ['dateY', 0.8]]), X, Z, r.range(0.85, 1.1), r.range(0, 6.283)); }
  // ---- on the banks of the river: oleander, tamarisks, young palms; here and there in the bed itself
  for (let z = 108; z < 230; z += 1.7) for (let x = 38; x < 108; x += 1.7) { const X = x + r.next() * 1.7, Z = z + r.next() * 1.7, d = dWadi(X, Z), a = r.next(); if (d > 10.5 || d < 2.2 || a > (d < 4 ? 0.035 : 0.15) || close(X, Z, 2.0) || !free(X, Z, 0.2) || inTown(X, Z)) continue; tree(one([['oleander', 1], ['tamarisk', 0.6], ['dateZ', 0.5], ['dateY', 0.2]]), X, Z, r.range(0.75, 1.1), r.range(0, 6.283)); }
  // ---- hedges of prickly pear, higher than a man
  for (const l of CACTUS) for (let i = 0; i + 1 < l.length; i++) { const [x0, z0] = l[i], [x1, z1] = l[i + 1], L = Math.hypot(x1 - x0, z1 - z0); for (let u = 0; u <= L; u += 1.25) { if (noise(u / 3, x0 + z0, 422) < -0.40) continue; const X = x0 + ((x1 - x0) * u) / L + r.range(-0.4, 0.4), Z = z0 + ((z1 - z0) * u) / L + r.range(-0.4, 0.4); if (dLine(X, Z) < 2.4 || !free(X, Z, 0)) continue; tree(one([['cactusA', 1], ['cactusB', 0.8]]), X, Z, r.range(0.9, 1.2), r.range(0, 6.283)); if (r.next() < 0.35) plant('cactusC', X + r.range(-1.4, 1.4), Z + r.range(-1.4, 1.4), r.range(0.8, 1.2), r.range(0, 6)); } }
  /* what is grown between them: thin barley in the fields, single olive trees */ for (let z = 124; z < 212; z += 9) for (let x = -166; x < -70; x += 9) { const X = x + r.next() * 9, Z = z + r.next() * 9; if (r.next() > 0.34 || !free(X, Z, 1) || close(X, Z, 4) || hf.normal(X, Z).y < 0.8) continue; tree(one([['oliveA', 1.4], ['oliveB', 1.4], ['agave', 0.4], ['cactusB', 0.6]]), X, Z, r.range(0.85, 1.15), r.range(0, 6.283)); }
  // ---- the plain and the shores of the salt
  const [A, B] = AQUEDUCT; for (const s0 of [-1, 1]) for (let z = 106; z < 236; z += 2.3) for (let x = -190; x < 190; x += 2.3) {
    const X = x + r.next() * 2.3, Z = s0 * (z + r.next() * 2.3), s = land.surf[land.index(X, Z)], a = r.next(); if (s === 6 || s === 12 || s === 3 || s === 9 || s === 18 || inTown(X, Z) || salt(X, Z) > 0.05 || dLine(X, Z) < 1.3 || TOWN.some(([, u, v, , , q]) => Math.hypot(u - X, v - Z) < q - 0.6)) continue; const n = noise(X / 13, Z / 13, 331) * 0.5 + 0.5, rock = s === 4, sand = s === 16, g = s0 > 0 ? palms(X, Z) : 0; if (PALMERY.some(([u, v, w, l]) => Math.abs(X - u) < w + 0.3 && Math.abs(Z - v) < l + 0.3)) continue;
    if (g > 0.45) { if (a < 0.42) plant(one([['green', 1], ['flowers', 0.3], ['halfaS', 0.5]]), X, Z, r.range(0.7, 1.2), r.range(0, 6.283)); continue; }
    const field = s0 > 0 && X < -66 && X > -170 && Z > 122 && Z < 214 ? 0.16 * smoothstep(0.45, 0.7, n) : 0; if (a > (rock ? 0.07 : sand ? 0.045 : 0.10 + 0.34 * smoothstep(0.48, 0.75, n)) + field) continue; plant(one([['halfa', sand ? 1 : 0.55], ['halfaS', 0.8 + field * 6], ['scrub', sand ? 0.1 : 0.65], ['scrubS', 0.75], ['agave', 0.02]]), X, Z, r.range(0.7, 1.2), r.range(0, 6.283));
  }
  for (const s0 of [-1, 1]) for (let z = 108; z < 226; z += 7) for (let x = -172; x < 172; x += 7) { const X = x + r.next() * 7, Z = s0 * (z + r.next() * 7), e = s0 < 0 ? salt(X, Z) : 0; if (e > 0 || r.next() > 0.035 || !free(X, Z, 1.2) || inTown(X, Z) || close(X, Z, 3) || hf.normal(X, Z).y < 0.72 || seg(X, Z, [A, B])[0] < 4) continue; tree(one([['tamarisk', 1], ['cactusB', s0 > 0 ? 0.6 : 0.2], ['agave', 0.4], ['oliveB', s0 > 0 ? 0.3 : 0]]), X, Z, r.range(0.75, 1.15), r.range(0, 6.283)); }
  return out;
}
