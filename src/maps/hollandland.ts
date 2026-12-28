import { lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import type { Block } from '../render/Hidden';
import { ARCH, BED, CROWN, DITCHES, DYKE, FORE, HALF, HARBOUR, LOCK, MILL, MOAT, NORTH, PIT, STAIRS, TOWN, TOWNS, WHARF, YARD, crest, lots, shore } from './hollandplan';
import { seg } from './shapes';
/** The shape of the Dutch river country. Hardly anything here was made by nature: a dyke, a town on its mound, ditches drawn with a ruler. */
const Z = new Float32Array(1321); { let i = 0; for (let k = 0; k < Z.length; k++) { const x = -330 + k / 2; while (i + 2 < DYKE.length && DYKE[i + 1][0] < x) i++; const [a, b] = DYKE[i], [c, d] = DYKE[i + 1]; Z[k] = b + ((d - b) * (x - a)) / (c - a); } }
/** Middle of the dyke at this x. */
export const mid = (x: number) => { const u = Math.max(0, Math.min(1319.999, (x + 330) * 2)), i = u | 0; return Z[i] + (Z[i + 1] - Z[i]) * (u - i); };
/** Distance to the middle of the dyke: negative towards the town, positive towards the river. */
export const dyke = (x: number, z: number) => (z - mid(x)) / Math.hypot(1, (mid(x + 2) - mid(x - 2)) / 4);
/** The mound the mill stands on is a part of the dyke. */
const mound = (x: number, z: number) => Math.hypot(x - Math.max(-176, Math.min(MILL.x + 4, x)), z - MILL.z - 1);
export const moat = (x: number, z: number) => Math.hypot(x - MOAT.x, Math.max(0, z - MOAT.end));
/** Height of the ground before roads are laid and water is let in. */
export const wild = (x: number, z: number) => {
  const n = noise(x / 23, z / 23, 1201), f = noise(x / 7, z / 7, 1202), d = dyke(x, z), t = Math.max(TOWNS[0] - x, (x - TOWNS[2]) / 2.4, TOWNS[1] - z); let h = 0.14 * n + 0.05 * f;
  h = lerp(h, -0.86 + 0.3 * n, smoothstep(-141, -160, z)); h = lerp(h, TOWN, smoothstep(6, 0, t));
  if (d > 0) { h = FORE + 0.16 * n + 0.05 * f; const q = Math.max(100 - x, x - 212, z - 108); h = Math.max(h, YARD - 0.32 * Math.max(0, q)); if (z > 106) h = lerp(h, WHARF, smoothstep(103, 112, z) * smoothstep(8, 2, Math.max(116 - x, x - 156))); }
  const up = CROWN - 0.42 * Math.max(0, Math.min(Math.abs(d) - crest(x), mound(x, z) - 9.6)), k = 0.5, b = Math.max(0, k - Math.abs(up - h)); h = Math.max(h, up) + (b * b) / (4 * k);
  /* the river, a second dyke on its far side, and the low country behind that */
  const s = shore(x) - z; if (s < 9) { h = s > 0 ? Math.min(h, lerp(-0.55, h, smoothstep(0, 9, s))) : -0.55 - Math.min(3.6, -0.21 * s) * smoothstep(0, 4, -s) - 0.1 * f; const far = z - 268 - 9 * Math.sin(x / 90); if (far > 0) h = lerp(h, 1.1 + 0.3 * n, smoothstep(0, 16, far)); if (far > 16) h = Math.max(h, 5.4 - 0.4 * Math.max(0, Math.abs(far - 34) - 3)); }
  return h;
};
const ditch = (x: number, z: number) => { let b = 9; for (const l of DITCHES) b = Math.min(b, seg(x, z, l)[0]); return b; };
/** Lets the water in: canal, harbour, lock, moat, ditches, the clay pit. way = distance to the nearest road: there the ditches run through a pipe. */
export const dig = (x: number, z: number, h: number, way: number) => {
  const a = Math.abs(x), f = 0.05 * noise(x / 5, z / 5, 1203), bed = BED + f;
  { const m = moat(x, z), bridge = MOAT.bridges.some((q) => Math.abs(z - q) < 2.2); if (m < 9) h = Math.min(h, m < MOAT.half ? lerp(-1.5, -0.45, smoothstep(2, MOAT.half, m)) + f : lerp(-0.45, Math.max(h, -0.45), bridge ? smoothstep(MOAT.half, 4.9, m) : smoothstep(MOAT.half, 6.6, m))); }
  if (z < NORTH - 1) { const b = a - 5; if (b < 5) h = Math.min(h, b < 0 ? lerp(bed, -0.45, smoothstep(-2.4, 0, b)) : lerp(-0.45, Math.max(h, -0.45), smoothstep(0, 4.4, b))); }
  else if (z <= LOCK - 19) { if (a <= HALF || (a <= HALF + 1 && STAIRS.some(([s, q]) => Math.sign(x) === s && Math.abs(z - q) <= 3))) h = bed; if (x > HALF && x <= HARBOUR.x1 && z >= HARBOUR.z0 && z <= HARBOUR.z1) h = bed; }
  else if (z <= LOCK + 20) { if (a <= 3) h = bed; } else { const b = a - 3.2 - 0.5 * Math.max(0, z - LOCK - 20); if (b < 6) h = Math.min(h, b < 0 ? Math.min(bed, h) : lerp(-0.6, Math.max(h, -0.6), smoothstep(0, 5, b))); }
  if (a > 12) { const m = ditch(x, z); if (m < 3) h = Math.min(h, lerp(-1.05 + f, Math.max(h, -1.05), 1 - smoothstep(2.9, 0.8, m) * smoothstep(1.4, 3, way))); }
  { const r = Math.hypot(x - PIT.x, (z - PIT.z) * 1.12) + 1.6 * noise(x / 8, z / 8, 1204); if (r < PIT.r) { const y = lerp(-1.75, 1.7, smoothstep(5, PIT.r, r)); h = Math.min(h, Math.floor(y / 0.8) * 0.8 + 0.8 * smoothstep(0.35, 0.9, (y / 0.8) % 1 < 0 ? ((y / 0.8) % 1) + 1 : (y / 0.8) % 1)); } }
  return h;
};
/** The heads of both bridges over the canal lie higher than the quays. */
export const ramp = (x: number, z: number) => { const a = Math.abs(x); return a < 7 || a > 15 ? 0 : 0.55 * smoothstep(13.6, 7.4, a) * Math.max(smoothstep(5.2, 3.1, Math.abs(z)), smoothstep(5.4, 3.3, Math.abs(z - ARCH))); };
/** The country beyond the map: flat as a table, the river in its bend, belts of trees far away. */
export const far = (x: number, z: number) => {
  const r = Math.hypot(x, z), bend = z - 119 - 0.00026 * x * x * (x < 0 ? 0.9 : 0.5), river = smoothstep(-10, 6, bend) * smoothstep(168, 150, bend), flood = smoothstep(-140, -170, z) * smoothstep(-760, -620, z) * smoothstep(900, 640, Math.abs(x)) * (noise(x / 80, z / 60, 1211) > -0.45 ? 1 : 0), belt = smoothstep(0.24, 0.42, noise(x / 130, z / 55, 1212)) * smoothstep(420, 620, r);
  return lerp(1.1 + 9.5 * belt + 11 * smoothstep(1300, 2300, r) * (0.4 + 0.6 * Math.abs(noise(x / 210, z / 210, 1213))), -1.4, Math.max(river, flood * (1 - belt)));
};
/** How high the side walls of the closed houses reach above their floor. */
const EAVES: Record<string, number> = { hl_talo_a: 9.4, hl_talo_b: 10.1, hl_talo_c: 6.65, hl_talo_d: 10.4, hl_talo_e: 3.0, hl_talo_f: 11.3, hl_talo_g: 2.9 };
/** What hides the things behind it: closed houses wall to wall taken as one block, once for every height they reach together, and the dyke in overlapping pieces, except at the lock. */
export const screens = (): Block[] => {
  const out: Block[] = [], rows: (typeof lots)[] = []; for (const h of lots) { const r = rows[rows.length - 1], p = r?.[r.length - 1]; if (!EAVES[h.n]) { rows.push([]); continue; } const c = Math.cos(h.yaw), s = Math.sin(h.yaw), u = p ? Math.abs((h.x - p.x) * c - (h.z - p.z) * s) - h.hw - p.hw : 9; if (p && p.yaw === h.yaw && u < 0.1 && Math.abs((h.x - p.x) * s + (h.z - p.z) * c) < 3) r.push(h); else rows.push([h]); }
  for (const r of rows) for (const top of new Set(r.map((h) => EAVES[h.n]))) { let run: typeof lots = []; const end = () => { if (run.length) { const h = run[0], c = Math.cos(h.yaw), s = Math.sin(h.yaw), A = run.map((q) => q.x * c - q.z * s), F = run.map((q) => q.x * s + q.z * c), a0 = Math.min(...run.map((q, i) => A[i] - q.hw)) + 0.15, a1 = Math.max(...run.map((q, i) => A[i] + q.hw)) - 0.15, f0 = Math.max(...run.map((q, i) => F[i] - q.hd)) + 0.45, f1 = Math.min(...run.map((q, i) => F[i] + q.hd)) - 0.45, a = (a0 + a1) / 2, f = (f0 + f1) / 2; out.push({ x: a * c + f * s, z: f * c - a * s, hx: (a1 - a0) / 2, hz: (f1 - f0) / 2, cos: c, sin: s, top: Math.min(...run.map((q) => (q.x > -112 && q.x < 62 ? TOWN : 0))) + top - 0.15 }); } run = []; }; for (const h of r) if (EAVES[h.n] >= top) run.push(h); else end(); end(); }
  for (let x = -300; x <= 300; x += 9) { if (Math.abs(x) < 24) continue; const l = Math.hypot(6, mid(x + 6) - mid(x - 6)), y = Math.atan2(mid(x - 6) - mid(x + 6), 12), c = Math.cos(y), s = Math.sin(y); out.push({ x, z: mid(x), hx: l + 1, hz: 1, cos: c, sin: s, top: CROWN - 0.25 }); } return out;
};
