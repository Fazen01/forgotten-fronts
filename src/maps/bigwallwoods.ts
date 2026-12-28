import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import type { Heightfield } from '../physics/Heightfield';
import type { Plant } from '../render/Jungle';
import { noise } from './Land';
import { BIG_FIELDS, BIG_HOUSES, BIG_PATHS, BIG_ROADS, bigwall, FLAGS, grove, inBigField, INCLINE, inPit, STUPAS, TERRACES, TRAM, WILD } from './bigwall';
import { MINE } from './bigwallclay';
import { beyond, dWall } from './greatwall';
import { plants as old } from './greatwallwoods';
import { seg, type P2 } from './shapes';
/** What grows on the big Great Wall map: in the old part the same plants in the same places, in the new valleys pines round the monastery, old cypresses among the graves, poplars on the road to the pit, and next to nothing where coal is dug. */
type Pick = readonly (readonly [string, number])[];
/** Trees with a place of their own: kind, x, z, size, turn. */
const LONE: readonly (readonly [string, number, number, number, number])[] = [
  // the courts of the monastery: two old pagoda trees, pines, cypresses along the stairs
  ['locust', -50.6, 154.0, 0.95, 0.4], ['pineC', -73.6, 154.0, 0.85, 1.7], ['cypress', -68.2, 138.6, 1.0, 0.2], ['cypress', -55.8, 138.6, 1.05, 1.2], ['cypress', -68.4, 142.2, 0.9, 2.2], ['cypress', -55.6, 142.4, 0.95, 3.2], ['pineC', -45.6, 191.6, 0.9, 2.4], ['locust', -77.6, 185.0, 0.85, 5.1], ['pineB', -52.8, 214.6, 0.8, 0.7], ['locust', -72.4, 125.0, 1.0, 1.1], ['willow', -40.4, 122.6, 1.0, 2.0],
  // among the graves
  ['cypress', -118.4, 155.8, 1.05, 0.3], ['cypress', -101.2, 163.0, 1.1, 1.3], ['cypress', -110.4, 176.2, 1.0, 2.3], ['cypress', -97.8, 191.8, 1.1, 3.3], ['cypress', -119.6, 188.8, 0.95, 4.3], ['cypress', -106.4, 198.6, 1.0, 5.3], ['pineC', -112.2, 165.4, 1.0, 0.9],
  // the inn
  ['locust', -110.6, 119.6, 1.05, 2.0], ['willow', -90.8, 111.4, 1.0, 0.6], ['peach', -125.4, 114.8, 1.0, 1.6],
  // the miners' houses
  ['willow', 106.4, -99.4, 1.05, 0.3], ['locust', 112.0, -132.6, 0.9, 2.7], ['peach', 129.6, -126.4, 1.0, 0.8], ['oakA', 90.4, -124.8, 1.0, 1.9],
  // pines beside the broken Wall
  ['pineC', -92.8, -144.6, 1.05, 0.7], ['pineB', -115.8, -139.0, 1.0, 2.9], ['pineC', 92.8, 144.6, 1.05, 3.8], ['pineB', 115.8, 139.0, 1.0, 6.0],
];
export function plants(hf: Heightfield): Plant[] {
  const { land, things } = bigwall(), r = new Rng(1139), out: Plant[] = old(hf).filter((p) => Math.abs(p.z) < 109 && !BIG_HOUSES.some(([, a, b, , s]) => Math.hypot(a - p.x, b - p.z) < s + 1.5) && !things.items.some((t) => Math.abs(t.z) > 90 && /^(qiang|menlou|kiinapenkki|ruukut)/.test(t.n) && Math.hypot(t.x - p.x, t.z - p.z) < 2.6) && !BIG_ROADS.concat(BIG_PATHS, [TRAM]).some((l) => seg(p.x, p.z, l)[0] < 2.6)), tall = new Map<number, P2[]>(), stuff = new Map<number, P2[]>(), key = (x: number, z: number) => Math.floor((x + 400) / 9) * 256 + Math.floor((z + 400) / 9);
  const put = (m: Map<number, P2[]>, x: number, z: number) => { const k = key(x, z), l = m.get(k); if (l) l.push([x, z]); else m.set(k, [[x, z]]); }, close = (m: Map<number, P2[]>, x: number, z: number, d: number) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const [u, v] of m.get(key(x + a * 9, z + b * 9)) ?? []) if ((u - x) ** 2 + (v - z) ** 2 < d * d) return true; return false; };
  for (const t of things.items) if (t.n !== 'kapearata' && t.n !== 'rata' && t.n !== 'kaivostuki') put(stuff, t.x, t.z); for (const p of out) if (/pine|oak|locust|willow|cypress|poplar|peach/.test(p.kind)) put(tall, p.x, p.z);
  const one = (l: Pick) => { let s = 0; for (const [, w] of l) s += Math.max(0, w); let q = r.next() * s; for (const [n, w] of l) if ((q -= Math.max(0, w)) <= 0) return n; return l[0][0]; }, patch = (x: number, z: number, size: number, seed: number) => noise(x / size, z / size, seed) * 0.5 + 0.5;
  const plant = (kind: string, x: number, z: number, scale: number, rot: number, sink = 0.03) => out.push({ kind, x, y: hf.height(x, z) - sink, z, scale, rot }), tree = (kind: string, x: number, z: number, scale: number, rot: number) => { put(tall, x, z); plant(kind, x, z, scale, rot, 0.05); };
  const ways = [...BIG_ROADS, ...BIG_PATHS, INCLINE, TRAM], tw = beyond(WILD.tower, 0), court = (x: number, z: number, d: number) => TERRACES.some((t) => x > t.x0 - d && x < t.x1 + d && z > t.z0 - d && z < t.z1 + d) || Math.abs(x + 62) < 5 + d && z > 134 && z < 146, free = (x: number, z: number, d: number) => !BIG_HOUSES.some(([, a, b, , s]) => Math.hypot(a - x, b - z) < Math.max(s, 5) + 1 + d) && !FLAGS.some((f) => Math.hypot(f.x - x, f.z - z) < 8 + d) && !things.stones.some((t) => Math.hypot(t.x - x, t.z - z) < 1.1 * t.s + d) && !court(x, z, 0.5 + d) && !ways.some((l) => seg(x, z, l)[0] < 1.7 + d) && Math.hypot(Math.abs(x) - Math.abs(tw.x), Math.abs(z) - Math.abs(tw.z)) > 8 + d && seg(x, z, MINE.spine)[0] > 17 + d && (z > 0 || x < -20 || inPit(x, z) > 32 + d);
  for (const [k, x, z, s, a] of LONE) tree(k, x, z, s, a);
  for (const [l, a, b] of [[BIG_ROADS[0], 5, 26], [BIG_ROADS[1], 6, 24]] as const) for (let i = a; i < b; i += 3) { const p = l[i], q = l[i + 1], L = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, side = a === 5 ? 1 : -1, x = p[0] + (-(q[1] - p[1]) / L) * 4.6 * side, z = p[1] + ((q[0] - p[0]) / L) * 4.6 * side; if (Math.abs(z) > 109 && !close(stuff, x, z, 3) && !ways.some((w) => seg(x, z, w)[0] < 2.4)) tree('poplar', x, z, r.range(0.85, 1.08), r.range(0, 6)); }
  // ---- groves
  const STEP = 3.6; for (let z = -256; z < 256; z += STEP) { if (Math.abs(z) < 107) continue; for (let x = -256; x < 256; x += STEP) {
    const X = x + r.next() * STEP, Z = z + r.next() * STEP, g = grove(X, Z), a = r.next(), b = r.next(), c = r.next(); if (Math.abs(Z) < 109 || a > g * 1.15 || g < 0.30 || land.open[land.index(X, Z)] > 0.5 || !free(X, Z, 1) || close(stuff, X, Z, 3) || inBigField(X, Z, 1) || (X > STUPAS.x0 - 2 && X < STUPAS.x1 + 2 && Z > STUPAS.z0 - 2 && Z < STUPAS.z1 + 2)) continue; const y = hf.height(X, Z), n = hf.normal(X, Z).y, s = land.surf[land.index(X, Z)]; if (s === 6 || s === 15 || s === 9 || n < 0.72) continue;
    const high = smoothstep(6, 16, y + 7 * noise(X / 30, Z / 30, 81) + (Z > 0 ? 5 : 0)), rim = smoothstep(0.62, 0.36, g), k = one([['pineA', 1.0 * high * (1 - rim)], ['pineB', 0.35 * high + 0.2 * rim], ['pineC', 0.55 * high + 0.25 * rim], ['pineY', 0.30 * high + 0.35 * rim], ['oakA', 0.9 * (1 - high) * (1 - rim)], ['oakB', 0.7 * (1 - high)], ['oakY', 0.4 * (1 - high) + 0.4 * rim]]), low = k === 'pineY' || k === 'oakY'; if (close(tall, X, Z, low ? 2 : 3.4)) continue; tree(k, X, Z, 0.8 + 0.35 * b, c * 6.283);
  } }
  // ---- sorghum, in rows
  for (const [a, b, l, w, t] of BIG_FIELDS) for (let v = -w + 0.5; v < w; v += 1.05) for (let u = -l + 0.5; u < l; u += 0.95) { const U = u + r.range(-0.12, 0.12), V = v + r.range(-0.1, 0.1), x = a + U * Math.cos(t) + V * Math.sin(t), z = b - U * Math.sin(t) + V * Math.cos(t), s = r.range(0.86, 1.1), q = r.range(0, 6.283); if (land.surf[land.index(x, z)] === 6 || ways.some((p) => seg(x, z, p)[0] < 1.5) || patch(x, z, 3.2, 91) < 0.20) continue; plant('sorghum', x, z, s, q, 0.04); }
  // ---- bushes and grass
  const NEXT = 1.85; for (let z = -236; z < 236; z += NEXT) { if (Math.abs(z) < 107) continue; for (let x = -200; x < 200; x += NEXT) {
    const X = x + r.next() * NEXT, Z = z + r.next() * NEXT, i = land.index(X, Z), s = land.surf[i], a = r.next(), b = r.next(), c0 = r.next(); if (Math.abs(Z) < 109 || s === 6 || s === 15 || s === 4 || s === 9 || land.open[i] > 0.5 || !free(X, Z, -0.9) || close(stuff, X, Z, 1.6) || inBigField(X, Z) || dWall(X, Z) < 4.6) continue;
    const g = smoothstep(0.25, 0.5, grove(X, Z)), burnt = s === 10 ? 1 : 0, c = patch(X, Z, 8, 92), e = patch(X, Z, 11, 93), far = Math.abs(X) > 180 || Math.abs(Z) > 228 ? 0.4 : 1; if (a > (0.10 + 0.30 * g + 0.16 * burnt + 0.55 * smoothstep(0.52, 0.70, c)) * far) continue; const rim = g * (1 - g) * 4;
    const k = one([['vitex', 0.55 * smoothstep(0.50, 0.68, e) + 0.5 * rim], ['jujube', 0.30 * burnt + 0.15 * rim], ['hazel', 0.5 * g], ['silver', 0.75 * burnt * smoothstep(0.42, 0.6, c) + 0.10], ['hay', 0.7 * burnt + 0.35], ['green', 0.35 * (1 - burnt)], ['flowers', 0.30 * (1 - burnt) * smoothstep(0.45, 0.6, c)], ['wild', 0.22 * smoothstep(0.4, 0.6, c)], ['twigs', 0.10 * g]]); if ((k === 'vitex' || k === 'jujube' || k === 'hazel') && (close(tall, X, Z, 1.2) || !free(X, Z, 1))) continue; plant(k, X, Z, 0.75 + 0.45 * c0, b * 6.283);
  } }
  return out;
}
