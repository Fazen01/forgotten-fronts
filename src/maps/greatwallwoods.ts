import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import type { Heightfield } from '../physics/Heightfield';
import type { Plant } from '../render/Jungle';
import { noise } from './Land';
import { BASES, FLAGS, FORT, HOUSES, LADDERS, NORTH, RAILS, ROADS, TOWER_AT, beyond, dWall, greatwall, grove, way } from './greatwall';
import { OUT, RUNS } from './rampart';
import { FIELDS, inField } from './greatwallfields';
import { seg, type P2 } from './shapes';
/** What grows on the Great Wall map: Chinese pines on the spurs, oaks lower down, cypresses by the graves, a willow and a pagoda tree in the villages, a row of poplars, an orchard with ripe peaches, sorghum higher than a man, creepers on the Wall. Everything stands on both sides in the same places, turned half round, so that nobody has the better cover. */
type Pick = readonly (readonly [string, number])[];
/** Trees with a place of their own: kind, x, z, size, turn. */
const LONE: readonly (readonly [string, number, number, number, number])[] = [
  ['locust', -98.6, -8.2, 1.0, 0.4], ['willow', -79.4, 5.4, 1.05, 1.2], ['willow', -122.5, 14.6, 0.95, 2.6], ['peach', -80.2, -9.4, 1.0, 0.6], ['peach', -124.4, -13.4, 0.9, 2.1], ['locust', -112.6, 34.4, 0.8, 1.7],
  // the family graves south of the terraces
  ['cypress', -38.5, 86.5, 1.05, 0], ['cypress', -33.5, 88.5, 0.9, 1], ['cypress', -28.6, 88.0, 1.0, 2], ['cypress', -40.5, 81.6, 0.85, 3], ['cypress', -25.4, 84.0, 0.95, 4],
  // old pines beside the Wall: everybody finds the way by them
  ['pineB', -27.5, -33.5, 0.95, 0.5], ['pineC', -52.6, -61.5, 1.1, 2.4], ['pineB', -45.5, -88.6, 1.0, 4.0], ['pineC', -88.6, -78.4, 1.0, 1.0], ['pineB', -27.2, 32.8, 0.9, 2.2], ['pineC', -23.6, -25.6, 0.9, 5.0], ['pineB', 5.4, -60.5, 1.05, 3.1],
  // round the camp
  ['oakA', -168, 2, 1.05, 0.3], ['oakB', -163, 27, 1.1, 2.0], ['pineA', -170, -16, 1.0, 1.0],
];
export function plants(hf: Heightfield): Plant[] {
  const { land, things } = greatwall(), r = new Rng(1137), out: Plant[] = [], tall = new Map<number, P2[]>(), key = (x: number, z: number) => Math.floor((x + 400) / 9) * 256 + Math.floor((z + 400) / 9), stuff = new Map<number, P2[]>();
  const put = (m: Map<number, P2[]>, x: number, z: number) => { const k = key(x, z), l = m.get(k); if (l) l.push([x, z]); else m.set(k, [[x, z]]); }, close = (m: Map<number, P2[]>, x: number, z: number, d: number) => { for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (const [u, v] of m.get(key(x + a * 9, z + b * 9)) ?? []) if ((u - x) ** 2 + (v - z) ** 2 < d * d) return true; return false; };
  for (const t of things.items) if (t.n !== 'rata') { put(stuff, t.x, t.z); put(stuff, -t.x, -t.z); } const one = (l: Pick) => { let s = 0; for (const [, w] of l) s += Math.max(0, w); let q = r.next() * s; for (const [n, w] of l) if ((q -= Math.max(0, w)) <= 0) return n; return l[0][0]; }, patch = (x: number, z: number, size: number, seed: number) => noise(x / size, z / size, seed) * 0.5 + 0.5;
  const plant = (kind: string, x: number, z: number, scale: number, rot: number, sink = 0.03, twin = true) => { for (const q of twin ? [1, -1] : [1]) out.push({ kind, x: x * q, y: hf.height(x * q, z * q) - sink, z: z * q, scale, rot: rot + (q < 0 ? Math.PI : 0) }); };
  const lines = [...ROADS, ...RAILS], free = (x: number, z: number, d: number) => !HOUSES.some(([, a, b, , s]) => Math.hypot(a - x, b - z) < s + d || Math.hypot(a + x, b + z) < s + d) && !FLAGS.some((f) => Math.hypot(f.x - x, f.z - z) < 8 + d) && !Object.values(BASES).some((b) => Math.hypot(b.x - x, b.z - z) < 15 + d) && !lines.some((l) => seg(x, z, l)[0] < 3.4 + d) && !things.stones.some((t) => Math.hypot(t.x - x, t.z - z) < 1.1 * t.s + d) && (Math.abs(x) > FORT.x + 4 || Math.abs(z) > FORT.z + 4) && Math.hypot(x - TOWER_AT.x, z - TOWER_AT.z) > 9 + d && Math.hypot(x + TOWER_AT.x, z + TOWER_AT.z) > 9 + d;
  const tree = (kind: string, x: number, z: number, scale: number, rot: number) => { put(tall, x, z); put(tall, -x, -z); plant(kind, x, z, scale, rot, 0.05); };
  for (const [k, x, z, s, a] of LONE) tree(k, x, z, s, a);
  /* poplars along the road to the camp, and the orchard */ for (let i = 0; i < 6; i++) tree('poplar', -141 + i * 6.2 + r.range(-0.4, 0.4), 18.6 - i * 0.75, r.range(0.85, 1.05), r.range(0, 6)); for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) if (r.next() < 0.86) tree('peach', -128 + i * 5.6 + r.range(-0.5, 0.5), 45 + j * 5.8 + r.range(-0.5, 0.5), r.range(0.85, 1.15), r.range(0, 6));
  // ---- groves: one half of the map is thought out, the other follows
  const STEP = 3.6; for (let z = -252; z < 252; z += STEP) for (let x = -252; x < 0; x += STEP) {
    const X = x + r.next() * STEP, Z = z + r.next() * STEP, g = grove(X, Z), a = r.next(); if (X > -1 || a > g * 1.15 || g < 0.30 || land.open[land.index(X, Z)] > 0.5 || land.open[land.index(-X, -Z)] > 0.5 || !free(X, Z, 1) || close(stuff, X, Z, 3) || inField(X, Z)) continue; const y = hf.height(X, Z), n = hf.normal(X, Z).y, s = land.surf[land.index(X, Z)]; if (s === 6 || s === 15 || n < 0.72) continue;
    const high = smoothstep(7, 17, y + 7 * noise(X / 30, Z / 30, 81)), rim = smoothstep(0.62, 0.36, g), k = one([['pineA', 1.0 * high * (1 - rim)], ['pineB', 0.35 * high + 0.2 * rim], ['pineC', 0.55 * high + 0.25 * rim], ['pineY', 0.30 * high + 0.35 * rim], ['oakA', 0.9 * (1 - high) * (1 - rim)], ['oakB', 0.7 * (1 - high)], ['oakY', 0.4 * (1 - high) + 0.4 * rim]]), low = k === 'pineY' || k === 'oakY'; if (close(tall, X, Z, low ? 2 : 3.4)) continue; tree(k, X, Z, r.range(0.8, 1.15), r.range(0, 6.283));
  }
  // ---- sorghum, in rows
  for (const [a, b, l, w, t] of FIELDS) for (let v = -w + 0.5; v < w; v += 1.05) for (let u = -l + 0.5; u < l; u += 0.95) { const U = u + r.range(-0.12, 0.12), V = v + r.range(-0.1, 0.1), x = a + U * Math.cos(t) + V * Math.sin(t), z = b - U * Math.sin(t) + V * Math.cos(t); if (land.surf[land.index(x, z)] === 6 && land.open[land.index(x, z)] > 0.5) continue; if (patch(x, z, 3.2, 91) < 0.20) continue; /* trampled spots */ plant('sorghum', x, z, r.range(0.86, 1.1), r.range(0, 6.283), 0.04); }
  // ---- bushes and grass
  const NEXT = 1.85; for (let z = -190; z < 190; z += NEXT) for (let x = -214; x < 0; x += NEXT) {
    const X = x + r.next() * NEXT, Z = z + r.next() * NEXT, i = land.index(X, Z), s = land.surf[i], a = r.next(), b = r.next(); if (X > 0 || s === 6 || s === 15 || s === 4 || land.open[i] > 0.5 || land.open[land.index(-X, -Z)] > 0.5 || !free(X, Z, -2.4) || close(stuff, X, Z, 1.6) || inField(X, Z) || dWall(X, Z) < 4.6) continue;
    const g = smoothstep(0.25, 0.5, grove(X, Z)), burnt = s === 10 ? 1 : 0, c = patch(X, Z, 8, 92), e = patch(X, Z, 11, 93), far = Math.abs(X) > 184 || Math.abs(Z) > 126 ? 0.4 : 1; if (a > (0.10 + 0.30 * g + 0.16 * burnt + 0.55 * smoothstep(0.52, 0.70, c)) * far) continue; const rim = g * (1 - g) * 4;
    const k = one([['vitex', 0.55 * smoothstep(0.50, 0.68, e) + 0.5 * rim], ['jujube', 0.30 * burnt + 0.15 * rim], ['hazel', 0.5 * g], ['silver', 0.75 * burnt * smoothstep(0.42, 0.6, c) + 0.10], ['hay', 0.7 * burnt + 0.35], ['green', 0.35 * (1 - burnt)], ['flowers', 0.30 * (1 - burnt) * smoothstep(0.45, 0.6, c)], ['wild', 0.22 * smoothstep(0.4, 0.6, c)], ['twigs', 0.10 * g]]); if ((k === 'vitex' || k === 'jujube' || k === 'hazel') && (close(tall, X, Z, 1.2) || !free(X, Z, 1))) continue; plant(k, X, Z, r.range(0.75, 1.2), b * 6.283);
  }
  // ---- creepers on the Wall, rooted at its foot and leaning with it
  const v = new Rng(77), lean = Math.atan(0.075) / 2; for (const [a, b] of RUNS) for (let s = a + 2; s < Math.min(b - 2, 150); s += v.range(2.2, 8.5)) for (const q of [1, -1] as const) { const n = noise(s / 11, q * 5, 95); if (n < -0.05 || LADDERS.some(([m, w]) => w === q && Math.abs(m - s) < 2.6)) continue; const m = beyond(s, 0), base = beyond(s, q * (OUT + 0.4)), foot = Math.min(hf.height(base.x, base.z), hf.height(-base.x, -base.z)), top = way(s) - 0.4 - foot; if (top < 1.6) continue; const kind = v.next() < 0.55 ? 'ivy' : 'ivyB', scale = Math.min(1.35, top / (kind === 'ivy' ? 3.7 : 2.5)) * v.range(0.72, 1), off = OUT + 0.075 * (way(s) - foot) + 0.015, p = beyond(s, q * off), nx = (p.x - m.x) / off, nz = (p.z - m.z) / off; for (const t of [1, -1]) { const yaw = Math.atan2(nx * t, nz * t), cy = Math.cos(yaw / 2), sy = Math.sin(yaw / 2), cx = Math.cos(-lean), sx = Math.sin(-lean); out.push({ kind, x: p.x * t, y: foot - 0.12, z: p.z * t, scale, rot: yaw, q: [cy * sx, sy * cx, -sy * sx, cy * cx] }); } }
  void NORTH; return out;
}
