import { Rng } from '../core/Rng';
import { clamp, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import { floorsOf, type Floors } from './floors';
import floors from './uzhok_floors.json';
import { Land, Things, noise, type Mark, type Pt } from './Land';
import { dress } from './uzhokdress';
import { ADIT, FOOT, FORDS, GALLERY as G, HOUSES, PATH, RAIL, RAIL_BACK, RAIL_LIP, RAIL_Y, RAVINE, RIVER, ROAD, ROAD_BACK, ROAD_LIP, ROAD_Y, RUNGS, SHORE_Y, SPUR, TUNNEL, VIADUCT, at, type Line } from './uzhokplan';
export * from './uzhokplan';
/** The pass of Uzhok: the ground and everything on it. Where shelves, ways and rock lie is decided in uzhokplan.ts. The Germans come from the west, the Red Army from the east. Made up after the railway over the Carpathians between Sianki and Volosianka, with its tunnels and viaducts, October 1944; no real place. */
export const SIZE = 640;
/** Floors that lie over the ground. Written by tests/uzhok_floors.test.ts. */ export const decks = floorsOf(floors as Floors);
/** Distance to a line of points, which piece of it, and how far along that piece. */
export const to = (pts: readonly (readonly number[])[], x: number, z: number) => { let d = 1e9, k = 0, f = 0; for (let q = 0; q + 1 < pts.length; q++) { const [a, b] = pts[q], [c, e] = pts[q + 1], l = (c - a) ** 2 + (e - b) ** 2, t = clamp(((x - a) * (c - a) + (z - b) * (e - b)) / l, 0, 1), g = Math.hypot(x - a - t * (c - a), z - b - t * (e - b)); if (g < d) { d = g; k = q; f = t; } } return { d, k, f }; };
/** A step in the mountain: height a above it (north of z0), height b below it (south of z1). High steps are walls of rock, low ones are slopes that one can walk. */
const step = (z: number, z0: number, z1: number, a: number, b: number) => { const dy = Math.abs(a - b), gap = (z1 - z0) / 2, w = Math.min(gap, Math.max(dy * 0.27, gap * (1 - smoothstep(4.5, 9, dy)))), m = (z0 + z1) / 2, t = clamp((z - m) / w, -1, 1); return lerp(a, b, 0.5 + 0.5 * t); };
/** The mountainside without anything that men have made. */
export function lie(x: number, z: number) {
  const j = 2.2 * noise(x / 9, z / 9, 71) + 1.1 * noise(x / 3.7, z / 3.7, 72), Z = z + j, yd = at(ROAD_Y, x), yr = at(RAIL_Y, x), ys = at(SHORE_Y, x), lip = at(ROAD_LIP, x), back = at(ROAD_BACK, x), rl = at(RAIL_LIP, x), rb = at(RAIL_BACK, x), ft = at(FOOT, x), soft = 0.22 * noise(x / 8, z / 8, 73) + 0.08 * noise(x / 2.8, z / 2.8, 74); let y: number;
  if (z < back + 4) { const up = Math.max(0, back - Z); y = yd + Math.min(up * 1.5, 11 + up * 0.72) + 3 * smoothstep(12, 40, up) * noise(x / 26, z / 26, 75); } else if (z < (lip + rb) / 2) y = step(Z, lip, rb, yd, yr); else if (z < (rb + rl) / 2) y = step(Z, lip, rb, yd, yr); else if (z < ft + 3) y = step(Z, rl, ft, yr, ys + 0.5); else y = step(Z, rl, ft, yr, ys + 0.5) - 0.9 * smoothstep(ft + 2, ft + 26, z);
  /* the other side of the river: a meadow, then the forest goes up again */ const over = z - southBank(x); if (over > -6) { const s = 1.4 + ys - 1.7 + 0.11 * Math.max(0, over) + Math.max(0, over - 26 - 5 * noise(x / 22, z / 22, 76)) * 0.62; y = lerp(y, s + 1.6 * smoothstep(34, 60, over) * noise(x / 24, z / 24, 77), smoothstep(-6, 4, over)); }
  return y + soft;
}
const RL: Line = RIVER.map(([x, z]) => [x, z] as const).sort((a, b) => a[0] - b[0]); export const southBank = (x: number) => at(RL, x) + 8;
export const RIVER_Y = 0.1; void G;
/** The middle of the river at every metre. */ let line: Mark[] = [];
export function flow(x: number, z: number): [number, number] { let d = 1e9, k = 0; for (let i = 1; i < line.length; i += 2) { const e = (line[i].x - x) ** 2 + (line[i].z - z) ** 2; if (e < d) { d = e; k = i; } } if (d > 200) return [0, 0]; const a = line[k - 1], b = line[k], l = Math.hypot(b.x - a.x, b.z - a.z) || 1; return [((b.x - a.x) / l) * 1.1, ((b.z - a.z) / l) * 1.1]; }
/** Inside the mountain, where the ground is cut open and closed again with a model? */ export const under = (x: number, z: number, pad = 0) => (x > TUNNEL.x0 - pad && x < TUNNEL.x1 + pad && Math.abs(z - TUNNEL.z) < 4.6 + pad) || (Math.abs(x - ADIT.x) < 2.6 + pad && z > ADIT.z0 - pad && z < ADIT.z1 - 1.5 + pad);
/** A shelf in a wall of rock from which no way leads on would be a trap: such places are drawn out evenly between what lies over and under them, until they are as steep as the wall. */
function even(land: Land) {
  const n = land.n, h = land.h, ok = new Uint8Array(n * n), seen = new Uint8Array(n * n), H = new Float32Array(h.length), X = (i: number) => (i % n) - SIZE / 2, Z = (i: number) => Math.floor(i / n) - SIZE / 2, mine = (i: number) => { const x = X(i), z = Z(i); return x > -206 && x < 206 && z > at(ROAD_BACK, x) + 1 && z < 60; };
  for (let turn = 0; turn < 5; turn++) {
    /* over the tunnels one walks on their lids */ land.each((x, z, i) => { H[i] = under(x, z, 0.4) && h[i] < SPUR.y ? SPUR.y : h[i]; }); ok.fill(0); seen.fill(0); land.each((_x, _z, i) => { if (mine(i)) ok[i] = Math.hypot(H[i + 1] - H[i - 1], H[i + n] - H[i - n]) / 2 < 1.12 ? 1 : 0; }); let bad = 0; const start: number[] = []; land.each((x, z, i) => { if (Math.abs(x + 160) < 3 && Math.abs(z - 6) < 6 && ok[i]) start.push(i); });
    const fill = (q: number[]) => { const all: number[] = []; for (const i of q) seen[i] = 1; while (q.length) { const i = q.pop()!; all.push(i); for (const j of [i - 1, i + 1, i - n, i + n]) if (ok[j] && !seen[j]) { seen[j] = 1; q.push(j); } } return all; }; fill(start);
    land.each((x, z, i) => { if (!ok[i] || seen[i] || under(x, z, 2)) return; const l = fill([i]); if (l.length > 400) return; const own = new Set(l), s = new Set<number>(); for (const j of l) for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) { const k = j + a + b * n; if (!under(X(k), Z(k), 1.6) && (own.has(k) || (!ok[k] && land.surf[k] !== 6 && land.surf[k] !== 4))) s.add(k); } bad += l.length; for (let r = 0; r < 30; r++) for (const j of s) h[j] = (h[j - 1] + h[j + 1] + h[j - n] + h[j + n]) / 4; }); if (!bad) break;
  }
}
export interface Pass { land: Land; things: Things; road: Mark[]; rail: [Mark[], Mark[]]; path: Mark[] }
let made: Pass | null = null;
export function uzhok(): Pass {
  if (made) return made; const land = new Land(SIZE, true); land.tide = new Float32Array(land.n * land.n).fill(DRY); land.each((x, z, i) => { land.h[i] = lie(x, z); });
  /* the side valley cuts through all shelves */ land.each((x, z, i) => { if (Math.abs(x - 9) > 60 || z < -100 || z > 60) return; const { d, k, f } = to(RAVINE, x, z), w = lerp(RAVINE[k][3], RAVINE[k + 1][3], f) + 1.4 * noise(x / 7, z / 7, 81), y = lerp(RAVINE[k][2], RAVINE[k + 1][2], f) + 0.3 * noise(x / 4, z / 4, 82); land.h[i] = Math.min(land.h[i], y + 0.05 * d + Math.max(0, d - w) * 1.45); });
  line = land.brook([...RIVER].reverse().map(([x, z]): Pt => [x, z, { w: 6.2, b: 5 }]), () => RIVER_Y, (x) => lerp(0.12, 0.42 + 0.5 * smoothstep(0.2, 0.7, noise(x / 17, 3, 83)), smoothstep(3, 9, Math.min(...FORDS.map((f) => Math.abs(x - f))))));
  const pts = (l: Line, y: Line, x0: number, x1: number): Pt[] => { const o: Pt[] = []; const xs = [x0, ...l.map((p) => p[0]).filter((x) => x > x0 + 5 && x < x1 - 5), x1]; for (const x of xs) o.push([x, at(l, x), { y: at(y, x), w: 2.6 }]); return o; };
  const rail: [Mark[], Mark[]] = [land.road(pts(RAIL, RAIL_Y, -240, VIADUCT.x0), { half: 2.5, soft: 2.2, grade: 0.09, surface: 6, steep: 0.6 }), land.road(pts(RAIL, RAIL_Y, VIADUCT.x1, 240), { half: 2.5, soft: 2.2, grade: 0.09, surface: 6, steep: 0.6 })];
  const road = land.road(pts(ROAD, ROAD_Y, -240, 240), { half: 3, soft: 2.4, grade: 0.26, surface: 6, steep: 0.6 }), path = land.road(PATH.map(([x, z]): Pt => [x, z, { w: 1.5, y: at(SHORE_Y, x) - 0.1 }]), { half: 1.4, soft: 3, grade: 0.2, surface: 6 }); for (const f of FORDS) for (const s of [-1, 1]) { const z = at(RL, f); land.road([[f + 2, s < 0 ? 36 : z + 20], [f, z + s * 5.6]], { half: 1.2, soft: 3, grade: 0.35, surface: 6 }); }
  /* the spur of rock that the railway goes through */ { const P = SPUR; land.each((x, z, i) => { if (Math.abs(x - P.x) > 40 || z < -62 || z > 24) return; const j = 1.1 * noise(x / 5, z / 5, 78) + 0.6 * noise(x / 2.4, z / 2.4, 79), s = Math.max(Math.abs(x - P.x) - (P.a - 2), z - (P.z + P.b - 1)) + j; if (z < at(ROAD_LIP, x) + 2) return; land.h[i] = Math.max(land.h[i], P.y - Math.max(0, s) * 2.1 + 0.25 * noise(x / 6, z / 6, 80)); }); }
  /* stones that came down lie behind the gallery, up to its roof */ land.each((x, z, i) => { const r = at(RAIL, x) - 4; if (z > r || z < r - 16 || x < G.x0 - 7 || x > G.x1 + 7) return; const e = Math.max(G.x0 - x, x - G.x1, 0) + 0.8 * noise(x / 3, z / 3, 86); land.h[i] = Math.max(land.h[i], 18.55 + (r - z) * 0.1 - Math.max(0, e) * 0.8); });
  for (const [, x, z, , r] of HOUSES) land.pad(x, z, r, 0, 0.45);
  for (const b of [[-189, 19.4], [-191, -3], [194, 20.4], [196, -2]]) land.pad(b[0], b[1], 4.4, 0, 0.4);
  /* ways up and down, cut into the rock */ for (const g of RUNGS) { const c = [Math.min(...g.pts.map((p) => p[0])), Math.max(...g.pts.map((p) => p[0])), Math.min(...g.pts.map((p) => p[1])), Math.max(...g.pts.map((p) => p[1]))]; land.each((x, z, i) => { if (x < c[0] - 9 || x > c[1] + 9 || z < c[2] - 9 || z > c[3] + 9) return; const { d, k, f } = to(g.pts, x, z), e = d - g.half, y = lerp(g.pts[k][2], g.pts[k + 1][2], f); if (e > 7) return; const o = Math.max(0, e); land.h[i] = clamp(land.h[i], y - o * 1.5, y + o * 1.7); if (e < 0.2 && land.surf[i] !== 4) land.surf[i] = 6; }); }
  /* the tunnels: cuts with straight sides, closed again by their models */ const T = TUNNEL; land.each((x, z, i) => { const main = Math.abs(z - T.z) < 3.2 && x > T.x0 - 6 && x < T.x1 + 6, side = Math.abs(x - ADIT.x) < 1.6 && z > ADIT.z0 - 2 && z < ADIT.z1 + 1.2; if ((main || side) && land.h[i] > T.y) { land.h[i] = T.y; land.surf[i] = 4; } });
  even(land);
  /* what the ground is made of */ land.each((x, z, i) => {
    if (land.paved(i) || land.surf[i] === 4 || land.wet[i]) return; const n = noise(x / 6, z / 6, 84), m = noise(x / 2.7, z / 2.7, 85), dx = land.height(x + 1, z) - land.height(x - 1, z), dz = land.height(x, z + 1) - land.height(x, z - 1), steep = Math.hypot(dx, dz) / 2, y = land.h[i]; let s: SurfaceId;
    const veg = noise(x / 9, z / 5, 88) + 0.55 * noise(x / 3.6, z / 2.6, 89) + 0.35 * smoothstep(1.6, 0.9, steep); if (steep > 0.95 || (steep > 0.72 && m > -0.2)) s = veg > 0.52 ? 10 : veg > 0.34 ? 7 : 4; else if (y < RIVER_Y + 0.55 + 0.25 * n) s = 9; else if (z < at(ROAD_BACK, x) - 4 || z > southBank(x) + 24) s = n > 0.35 ? 10 : 7; else s = n > 0.42 ? 14 : n < -0.5 ? 10 : 5; land.surf[i] = s; });
  const things = new Things(land, new Rng(61)); dress(things, land, { road, rail, path }); return (made = { land, things, road, rail, path });
}
