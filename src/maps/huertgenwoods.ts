import { Rng } from '../core/Rng';
import { clamp01, smoothstep } from '../core/math';
import type { Heightfield } from '../physics/Heightfield';
import type { Plant } from '../render/Jungle';
import { BASES, FLAGS, HEDGES, HOLES, HOUSES, dBreak, dKall, dPath, dStreet, dTrail, huertgen, spruce, west, wood } from './huertgen';
import { noise } from './Land';
/** What grows in the Hürtgen Forest, and what the shells have left of it. One half is planted and turned round, so that both sides have the same cover; how tall things are and which way they look differs. */
/** Where shells have burst in the crowns again and again: x, z, radius. */
const TORN_W: [number, number, number][] = [[-21, -30, 13], [-46, 20, 15], [-58, -48, 13], [-73, -4, 12], [-17, 30, 10], [-14, -84, 9], [-66, 56, 12]];
const TORN = [...TORN_W, ...TORN_W.map(([x, z, r]): [number, number, number] => [-x, -z, r])];
/** 0 = whole forest, 1 = nothing but torn trunks. */
export const torn = (x: number, z: number) => { let t = 0; for (const [cx, cz, r] of TORN) { const d = Math.hypot(x - cx, z - cz); if (d < r * 1.5) t = Math.max(t, smoothstep(r * 1.25, r * 0.55, d + 2.5 * noise(x / 5, z / 5, 51))); } return t; };
/** Lays a plant on the slope; one that is long and round lies across it, so that it does not look as if it would roll away. */
export function lay(hf: Heightfield, p: Plant, e: number, across = false) {
  const gx = hf.height(p.x + e, p.z) - hf.height(p.x - e, p.z), gz = hf.height(p.x, p.z + e) - hf.height(p.x, p.z - e); if (across && Math.hypot(gx, gz) > 0.3 * e) p.rot = Math.atan2(-gx, -gz) + (p.rot - Math.PI) * 0.12 + (p.rot > Math.PI ? Math.PI : 0) - Math.PI / 2 + Math.PI / 2;
  const u = -gx, v = -gz, l = Math.hypot(u, 2 * e, v), w = Math.sqrt((1 + (2 * e) / l) / 2), qx = v / l / (2 * w), qz = -u / l / (2 * w), c = Math.cos(p.rot / 2), s = Math.sin(p.rot / 2); p.q = [qx * c - qz * s, w * s, qx * s + qz * c, w * c];
}
type Pick = readonly (readonly [string, number])[];
export function plants(hf: Heightfield): Plant[] {
  const r = new Rng(77), out: Plant[] = [], cell = new Map<number, [number, number, number][]>(), key = (x: number, z: number) => Math.floor(x / 10) * 1000 + Math.floor(z / 10), post = (t: [number, number, number]) => { const k = key(t[0], t[1]), l = cell.get(k); if (l) l.push(t); else cell.set(k, [t]); };
  for (const h of HOUSES) post([h[1], h[2], h[5] - 0.6]); for (const t of huertgen().things.items) if (!HOUSES.some((h) => h[0] === t.n)) post([t.x, t.z, t.n === 'unterstand' ? 4.4 : t.n.startsWith('obst') ? 1.6 : t.n === 'band' || t.n.startsWith('s_') ? 1.4 : t.n === 'kallbruecke' ? 11 : t.n === 'stollen' || t.n === 'regelbau' ? 9 : 2.4]); for (const t of huertgen().things.items) if (t.n === 'windwurf') for (let k = 0; k < 4; k++) post([t.x + Math.cos(t.yaw) * k * 2.2, t.z - Math.sin(t.yaw) * k * 2.2, 1.5]); for (const [x, z, q] of HOLES) post([x, z, q * 0.8]);
  const free = (x: number, z: number, room: number) => { for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) for (const [cx, cz, q] of cell.get(key(x + a * 10, z + b * 10)) ?? []) if (Math.hypot(cx - x, cz - z) < q + room) return false; return true; };
  const way = (x: number, z: number) => Math.min(dTrail(x, z) - 2.6, dPath(x, z) - 1.8, dStreet(x, z) - 3.4), clear = (x: number, z: number) => FLAGS.every((f) => Math.hypot(f.x - x, f.z - z) > 8) && Object.values(BASES).every((f) => Math.hypot(f.x - x, f.z - z) > 15), patch = (x: number, z: number, size: number, seed: number) => noise(x / size, z / size, seed) * 0.5 + 0.5;
  const each = (step: number, w: number, h: number, f: (x: number, z: number) => void) => { for (let z = -h; z < h; z += step) for (let x = -w; x < w; x += step) { const a = x + r.next() * step, b = z + r.next() * step; if (west(a, b) > 0) f(a, b); } };
  const one = (l: Pick) => { let s = 0; for (const [, w] of l) s += Math.max(0, w); let q = r.next() * s; for (const [n, w] of l) if ((q -= Math.max(0, w)) <= 0) return n; return l[0][0]; };
  /** Puts a plant on both sides. The second one may be another kind of the same sort. */
  const put = (kind: string | (() => string), x: number, z: number, room: number, s0: number, s1: number, sink = 0.05, flat = 0, across = false) => { for (const q of [1, -1]) { const X = x * q, Z = z * q, p: Plant = { kind: typeof kind === 'string' ? kind : kind(), x: X, y: 0, z: Z, scale: r.range(s0, s1), rot: r.range(0, 6.283) }; p.y = hf.height(X, Z) - sink * p.scale; if (room === 0.4) p.y -= 0.42 * Math.min(0.7, Math.hypot(hf.height(X + 0.8, Z) - hf.height(X - 0.8, Z), hf.height(X, Z + 0.8) - hf.height(X, Z - 0.8)) / 1.6); /* on a slope a trunk stands deeper, so that no root ends in the air */ if (flat) lay(hf, p, flat * p.scale, across); out.push(p); if (room) post([X, Z, room]); } };
  // the hedges of the villages, four metres a piece
  for (const [ax, az, bx, bz] of HEDGES) { const l = Math.hypot(bx - ax, bz - az), n = Math.max(1, Math.round(l / 4)), k = l / n / 4, rot = Math.atan2(-(bz - az), bx - ax); for (let i = 0; i < n; i++) { const t = (i + 0.5) / n, x = ax + (bx - ax) * t, z = az + (bz - az) * t, e = 1.7, ux = (bx - ax) / l, uz = (bz - az) / l, tilt = Math.atan2(hf.height(x + ux * e, z + uz * e) - hf.height(x - ux * e, z - uz * e), 2 * e), a = rot + (r.chance(0.5) ? Math.PI : 0), s = (a === rot ? 1 : -1) * tilt * 0.5, cy = Math.cos(a / 2), sy = Math.sin(a / 2); out.push({ kind: r.chance(0.5) ? 'hedge' : 'hedgeB', x, y: hf.height(x, z) - 0.05, z, scale: k * r.range(1, 1.05), rot: a, q: [sy * Math.sin(s), sy * Math.cos(s), cy * Math.sin(s), cy * Math.cos(s)] }); for (const d of [-1.4, 0, 1.4]) post([x + ux * d, z + uz * d, 0.9]); } }
  // the trees
  each(4.1, 200, 200, (x, z) => {
    const w = wood(x, z); if (r.next() > w * 0.9 || !free(x, z, 1.15) || way(x, z) < 0.1 || !clear(x, z)) return; const t = torn(x, z), e = 1 - smoothstep(0.5, 0.95, w), needle = r.next() < spruce(x, z);
    if (r.next() < t * 0.8) return put(() => one(needle ? [['snagA', 0.7], ['snagC', 1], ['mast', 1.3], ['shard', 0.8]] : [['snagB', 1.6], ['snagA', 0.4], ['shard', 0.8], ['mast', 0.4]]), x, z, 0.4, 0.82, 1.15);
    put(needle ? () => one([['spruceA', 1], ['spruceB', 0.9], ['spruceC', 0.8 * (1 - e)], ['spruceD', 0.25 + 2 * e]]) : () => one([['beechA', 1], ['beechB', 0.7 + e], ['beechC', 0.6], ['birch', 0.12 + 1.6 * e], ['pine', 0.10 + 0.3 * e]]), x, z, 0.4, 0.84, 1.14, 0.1);
  });
  // young ones in groups: spruces under the spruces, thin beeches that keep their copper leaves under the others
  each(5.6, 190, 140, (x, z) => { const w = wood(x, z), e = w * (1 - w) * 4, k = smoothstep(0.46, 0.62, patch(x, z, 11, 41)); if (r.next() > 0.75 * k * w + 0.4 * e || !free(x, z, 1.2) || way(x, z) < 0.6 || !clear(x, z)) return; const s = r.next() < spruce(x, z) + 0.15, big = s ? () => one([['young', 1], ['youngB', 0.8]]) : 'beechY'; put(big, x, z, 1, 0.75, 1.25); for (let n = r.next() < 0.3 ? 3 : 2; n--; ) { const a = r.range(0, 6.28), d = r.range(1.4, 2.3), X = x + Math.cos(a) * d, Z = z + Math.sin(a) * d; if (free(X, Z, 0.4) && way(X, Z) > 0.6) put(s ? () => one([['young', 1], ['tiny', 1.2]]) : () => one([['beechY', 1], ['beechS', 1.2]]), X, Z, 0.6, 0.7, 1.15); } });
  // fallen trunks: old ones under moss, fresh ones where the shells fell
  each(11.5, 185, 125, (x, z) => { const w = wood(x, z), t = torn(x, z); if ((w < 0.4 && t < 0.3) || r.next() > 0.75 || !free(x, z, 2.6) || way(x, z) < 1.8 || !clear(x, z)) return; if (t > 0.3) put(() => one([['logB', 1], ['logC', 1]]), x, z, 2.6, 0.85, 1.15, 0.03, 3, true); else if (r.chance(0.14)) put('plate', x, z, 2.6, 0.8, 1.1, 0.12, 1.2, true); else put('log', x, z, 2.4, 0.85, 1.2, 0.06, 2.8, true); });
  each(9, 175, 110, (x, z) => { if (r.next() < 0.35 * smoothstep(5, 1, dBreak(x, z)) + 0.12 * wood(x, z) && free(x, z, 0.8) && way(x, z) > 0.8 && dKall(x, z) > 10 && clear(x, z)) put('stump', x, z, 0.4, 0.85, 1.4, 0.06); });
  // knee to hip high: thick where light falls in, hardly anything under old trees
  each(1.7, 180, 118, (x, z) => {
    const d = dKall(x, z); if (d < 5.2) return; const w = wood(x, z), s = spruce(x, z), t = torn(x, z), light = Math.max(t * 0.9, w * (1 - w) * 4, smoothstep(9, 4, dBreak(x, z)) * 0.9 * smoothstep(8, 14, d)), gap = patch(x, z, 7, 61), wet = smoothstep(13, 6, d), field = 1 - smoothstep(0.02, 0.3, w + light);
    if (r.next() > (0.05 + 0.50 * light + 0.45 * wet + 0.13 * w - 0.05 * field) * (0.2 + 1.1 * smoothstep(0.36, 0.60, gap)) || !free(x, z, 0.35) || way(x, z) < 0.35 || !clear(x, z)) return; const a = patch(x, z, 9, 62), b = patch(x, z, 10, 63), shade = w * (1 - light);
    put(() => one([['bracken', light * (0.5 + 2.4 * smoothstep(0.45, 0.65, a)) + 0.4 * shade * smoothstep(0.5, 0.7, a)], ['brackenB', 0.35 * light + 0.3 * shade], ['bramble', light * (0.2 + 2 * smoothstep(0.52, 0.7, b))], ['strawB', 0.5 * light + 0.5 * wet + 1.5 * field], ['beechS', (1 - s) * (0.7 * shade + 0.5 * light)], ['tiny', s * (0.4 * shade + 0.3 * light)], ['fern', 0.25 * shade + 1.5 * wet], ['berry', 1.0 * shade * smoothstep(0.42, 0.6, b)], ['fireweed', 0.35 * light * smoothstep(0.55, 0.75, a)]]), x, z, 0.25, 0.75, 1.25, 0.04);
  });
  // what lies and sprouts on the floor
  each(1.25, 172, 112, (x, z) => {
    const d = dKall(x, z); if (d < 4.8) return; const w = wood(x, z), s = spruce(x, z), t = torn(x, z), wet = smoothstep(12, 6, d), brk = smoothstep(7, 3, dBreak(x, z)); if (r.next() > (0.20 * w + 0.28 * t + 0.30 * wet + 0.38 * brk) * (0.35 + 1.1 * smoothstep(0.35, 0.65, patch(x, z, 5, 71))) || !free(x, z, 0.1) || way(x, z) < -0.5) return; const c = patch(x, z, 6, 72), rest = clamp01(1 - wet - brk);
    put(() => one([['twigs', 0.8 * w + 0.6 * t], ['boughs', 0.35 * s * w + 1.6 * t], ['straw', 1.3 * brk + 0.4 * t + 0.4 * wet], ['green', 1.1 * wet + 0.35 * brk], ['berry', 1.2 * rest * w * smoothstep(0.5, 0.65, c)], ['fern', 0.2 * rest * w + 0.4 * wet], ['brackenB', 0.25 * rest * w]]), x, z, 0, 0.75, 1.3, 0.015, 0.4);
  });
  return out;
}
