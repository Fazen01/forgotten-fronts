import { clamp01, lerp, smoothstep } from '../core/math';
import { bigwood } from './bigwood';
import { CHAPEL, DAM, DOORS, FENCES, RUINS, SPAN, damAt, inRuin, lakeFace, onDam, valleyFace, type Ruin } from './bigwoodplan';
import { block, floors, smin, vault, type Clay } from './clay';
import { noise } from './Land';
/** The sculpted places of the big Hürtgen map: the dam with its gallery, its stairs and the tunnel of the stream, and the walls of the drowned village. tests/bigwoodbake.test.ts turns them into triangles. */
const { min, max, abs, hypot, floor } = Math;

// ------------------------------------------------------------------ the dam
/** The gallery: its middle line across the dam, half its width, height of its straight walls. */ export const HALL = { v: -0.65, half: 1.05, spring: 1.3, end: DOORS.lake + 0.9 } as const;
/** The two stairs from the gallery down to the stream: across the dam, half width, where along the dam they begin and end, height of the landing beside the water. */
export const STAIR = { v: -3.0, half: 0.8, top: 13.4, foot: 2.9, low: 0.95, spring: 1.5 } as const;
/** The tunnel of the stream, half its width and the height of its walls. */ export const FLUME = { half: 1.9, spring: 1.9 } as const;
/** The two little towers over the valves stand on the lake side. */ export const VALVES = { u: 16, v: 4.3, half: 1.95 } as const;
/** Height of the bed of the stream in the tunnel. */ const sill = (v: number) => lerp(-0.05, DAM.high - 0.05, smoothstep(-7.4, 2.6, v)) - 0.4;
/** Steps: how high one stands at this place of the stair. */
const treads = (u: number) => { const L = STAIR.top - STAIR.foot, H = DAM.hall - STAIR.low, y = clamp01((abs(u) - STAIR.foot) / L) * H, r = 0.27, k = floor(y / r), t = y / r - k; return STAIR.low + min(H, (k + smoothstep(0.4, 1, t)) * r); };
const slab = (a: number, b: number, y0: number, y: number) => max(a, b, y0 - y);
/** What is hollow in it: less than 0 inside. */
const inside = (u: number, y: number, v: number) => {
  const U = abs(u); let d = slab(vault(v - HALL.v, y - DAM.hall, HALL.half, HALL.spring), U - HALL.end, DAM.hall, y);
  /* doors: down to the lower ledge in front, out to the old shore behind */ d = min(d, slab(vault(U - DOORS.valley, y - DAM.hall, 0.9, 1.3), v + 0.6, DAM.hall, y), slab(vault(U - DOORS.lake, y - DAM.hall, 0.9, 1.3), -0.6 - v, DAM.hall, y));
  /* the flights of stairs, and the short passage from the gallery to their head */ if (U < 17) { const f = treads(u), s = vault(v - STAIR.v, y - f, STAIR.half, STAIR.spring); d = min(d, slab(s, max(U - STAIR.top - 1.7, 1.2 - U), f, y), slab(vault(U - STAIR.top - 0.85, y - DAM.hall, 0.85, 1.4), max(STAIR.v - v - 0.4, v - HALL.v), DAM.hall, y)); }
  /* the tunnel: open below, where the stream has its own bed */ return min(d, vault(u, y - sill(v), FLUME.half, FLUME.spring));
};
/** Frames of dressed stone round every opening. */
const frames = (u: number, y: number, v: number) => { const U = abs(u), a = vault(u, y - sill(v), FLUME.half, FLUME.spring), b = max(vault(U - DOORS.valley, y - DAM.hall, 0.9, 1.3), DAM.hall - 0.3 - y), c = max(vault(U - DOORS.lake, y - DAM.hall, 0.9, 1.3), DAM.hall - 0.3 - y); return min(max(a - 0.62, valleyFace(y) - 0.24 - v, v), max(b - 0.42, valleyFace(y) - 0.2 - v, v), max(a - 0.62, v - lakeFace(y) - 0.24, -v), max(c - 0.42, v - lakeFace(y) - 0.2, -v)); };
/** Shells have bitten pieces out of the parapets: where along the dam, how wide; negative v = towards the valley. */
const BITES = [[-41, -1, 1.7], [-23, 1, 1.4], [-7, -1, 2.3], [9, 1, 1.6], [27, -1, 1.5], [38, 1, 2.2], [52, -1, 1.2], [-55, 1, 1.3]] as const;
const bitten = (u: number, q: number) => { let d = 9; for (const [a, s, w] of BITES) if (s === q) d = min(d, abs(u - a) - w); return d; };
const body = (u: number, y: number, v: number) => {
  const T = DAM.crest, n = 0.05 * noise(u / 1.3, y / 0.9 + v, 811), U = abs(u); let d = max(valleyFace(y) - v, v - lakeFace(y)) * 0.96;
  /* a row of blind arches under the crest, on the side everybody sees */ { const a = abs((((u + 2) % 4) + 4) % 4 - 2), q = y < 13.4 ? a - 1.4 : hypot(a, y - 13.4) - 1.4; d = max(d, -max(q, 10.2 - y, v - valleyFace(y) - 0.42)); }
  d = max(d + n, y - T); /* the ledge the parapets stand on */ d = min(d, block(0, y - T + 0.3, v, 9, 0.3, 3.0, 0.06));
  /* and the parapets */ for (const q of [-1, 1] as const) { if (q > 0 && abs(U - VALVES.u) < 1.05) continue; const e = bitten(u, q) + 0.5 * noise(u / 0.7, q * 5, 812), top = T + 0.98 - (e < 0.6 ? 0.75 * smoothstep(0.6, -0.4, e) + 0.12 * noise(u / 0.4, q, 813) : 0); d = min(d, block(0, y - (T + top) / 2 + 0.1, v - q * 2.68, 9, (top - T) / 2 + 0.1, 0.27, 0.07)); }
  /* the shafts of the valves */ { const a = abs(U - VALVES.u), b = v - VALVES.v, o = max(a - VALVES.half, abs(b) - VALVES.half, (a + abs(b)) * 0.74 - VALVES.half * 1.24); d = min(d, max(o + n, y - T), max(o - 0.14, abs(y - T + 0.25) - 0.25)); }
  /* pillars at both ends of the road */ d = min(d, block(U - DAM.half + 1.2, y - T - 0.7, abs(v) - 2.7, 0.42, 0.8, 0.42, 0.05), block(U - DAM.half + 1.2, y - T - 1.55, abs(v) - 2.7, 0.52, 0.09, 0.52, 0.03)); return max(d, U - DAM.half - 1);
};
/** Lamps hang under the vault: place and height. */
let hung: (readonly [number, number, number])[] | null = null;
export const damLamps = () => (hung ??= [...[-42, -33, -24.5, -14.5, -5, 5, 14.5, 24.5, 33, 42].map((u) => { const [x, z] = damAt(u, HALL.v); return [x, DAM.hall + HALL.spring + HALL.half - 0.06, z] as const; }), ...[-11.6, -6.2, 6.2, 11.6].map((u) => { const [x, z] = damAt(u, STAIR.v); return [x, treads(u) + STAIR.spring + STAIR.half - 0.2, z] as const; }), ...[-2.2].map((v) => { const [x, z] = damAt(0, v); return [x, sill(v) + FLUME.spring + FLUME.half - 0.06, z] as const; })]);
const box = (() => { let x0 = 1e9, z0 = 1e9, x1 = -1e9, z1 = -1e9; for (let u = -DAM.half - 1; u <= DAM.half + 1; u++) for (const v of [-9.4, 7]) { const [x, z] = damAt(u, v); x0 = min(x0, x); x1 = max(x1, x); z0 = min(z0, z); z1 = max(z1, z); } return [x0, z0, x1, z1]; })();
const dam: Clay = {
  key: 'dam', lo: [box[0], -2.2, box[1]], hi: [box[2], 18.6, box[3]], step: 0.2, tris: 34000, dark: [1.5, 0.2],
  f: (x, y, z) => { const [u, v] = onDam(x, z); if (v < -11 || v > 8.5) return 2; const h = inside(u, y, v), w = min(body(u, y, v), max(frames(u, y, v), abs(u) - DAM.half)); return max(w, -h - 0.04 * noise(x / 0.9, y / 0.8 + z / 1.1, 814)); },
  hollow: (x, z) => { const [u, v] = onDam(x, z); return abs(u) < 49 && v > -8 && v < 5; }, get lamps() { return damLamps().map(([x, y, z]) => [x, y - 0.22, z] as const); },
  mat: (x, y, z, _nx, ny) => { const [u, v] = onDam(x, z), h = inside(u, y, v); if (h < 0.35 && v > valleyFace(y) + 0.3 && v < lakeFace(y) - 0.3) return ny > 0.6 ? 'damfloor' : 'damwall'; if (ny > 0.8 && y > DAM.crest - 0.2 && y < DAM.crest + 0.12) return 'damroad'; return v > 1.6 && y < 14.1 + 0.4 * noise(x / 5, z / 5, 815) && ny < 0.75 ? 'damwet' : 'damstone'; },
};
/** So deep the ground lies at the dam, seen from above; h = as high as it lay before. */
export const damLow = (x: number, z: number, h: number) => {
  const [u, v] = onDam(x, z), U = abs(u); if (U > DAM.half) return 1e9; if (U < 3.3 && v > -8.4 && v < 4.4) return sill(v) + 0.05 * noise(x, z, 816);
  if (v < valleyFace(h) + 1.45 || v > lakeFace(h) - 1.45) return 1e9; return U < 15 ? min(h, 0.05) : U < DOORS.lake + 3 ? min(h, DAM.hall - 3) : h - 1.4;
};

// ------------------------------------------------------------------ the drowned village
const ground = (x: number, z: number) => { const { land } = bigwood(); return land.height(x, z); };
/** A wall that goes round a rectangle: how far from its middle, and how far along it. */
const round = (p: number, q: number, a: number, b: number) => { const d = max(abs(p) - a, abs(q) - b), s = abs(p) - a > abs(q) - b ? (p > 0 ? q : 2 * (a + b) - q) : q > 0 ? a + b - p : 3 * (a + b) + p; return [abs(d), s] as const; };
const gap = (s: number, half: number, y: number, y0: number, y1: number, arch = 0) => max(arch && y > y1 - half ? hypot(s, y - y1 + half) - half : abs(s) - half, y0 - y, arch ? -9 : y - y1);
const HOUSE = new Map(RUINS.map((r) => [r, { y: 0, known: false }]));
const low = (r: Ruin) => { const k = HOUSE.get(r)!; if (!k.known) { k.known = true; k.y = ground(r.x, r.z); } return k.y; };
const house = (r: Ruin, x: number, y: number, z: number) => {
  const [p, q] = inRuin(r, x, z); if (abs(p) > r.a + 2.4 || abs(q) > r.b + 2.4) return 2; const g = low(r), Y = y - g, [d, s] = round(p, q, r.a, r.b), long = r.a > r.b, gable = long ? max(0, 1 - abs(q) / r.b) * smoothstep(r.a - 1, r.a - 0.2, abs(p)) * (p * (r.seed % 2 ? 1 : -1) > 0 ? 1 : 0.15) : max(0, 1 - abs(p) / r.a) * smoothstep(r.b - 1, r.b - 0.2, abs(q)) * (q * (r.seed % 2 ? 1 : -1) > 0 ? 1 : 0.15);
  const worn = clamp01(0.5 + 0.9 * noise(s / 3.1, r.seed * 7, 821)), top = r.h * lerp(1, 0.32, smoothstep(0.35, 0.9, worn)) + gable * 2.1 + 0.16 * noise(s / 0.5, r.seed, 822); let w = max(d - 0.26 - 0.03 * noise(s / 0.8, y / 0.6, 823), (Y - top) * 0.75);
  /* doors, and two windows on each long side */ let hole = 9; for (const [side, at] of r.doors) { const t = side % 2 ? q : p, o = side === 0 ? q - r.b : side === 1 ? p - r.a : side === 2 ? -q - r.b : -p - r.a; if (abs(o) < 0.8) hole = min(hole, gap(t - at, 0.68, Y, -0.6, 2.05)); } const L = long ? p : q, over = long ? abs(q) - r.b : abs(p) - r.a; if (abs(over) < 0.8) for (const k of [-0.62, 0.62]) hole = min(hole, gap(L - k * (long ? r.a : r.b) - 0.25 * (r.seed % 3 - 1), 0.46, Y, 0.92, 2.0));
  w = max(w, -hole); /* the stump of its chimney */ { const e = r.seed % 2 ? 1 : -1, [cx, cz] = long ? [e * (r.a - 0.55), 0.35 * r.b * ((r.seed % 3) - 1)] : [0.35 * r.a * ((r.seed % 3) - 1), e * (r.b - 0.55)]; w = min(w, max(max(abs(p - cx) - 0.5, abs(q - cz) - 0.5), Y - r.h - 1.5 - 0.3 * noise(p * 2, q * 2, 824))); }
  /* what fell from the walls lies along their foot */ { const k = noise(s / 1.9, r.seed * 3, 825); if (k > 0.05 && hole > 0.7) w = smin(w, (Y - 0.75 * k * (1.5 - d) - 0.1 * noise(p / 0.5, q / 0.5, 826) + 0.35) * 0.7, 0.2); } return max(w, -1.2 - Y);
};
const church = (x: number, y: number, z: number) => {
  const c = CHAPEL, [p, q] = inRuin(c, x, z); if (p < c.tower - 5 || p > c.a + 6 || abs(q) > c.b + 2.6) return 2; const Y = y - chapelFloor(), [d, s] = round(p, q, c.a, c.b), worn = clamp01(0.5 + 0.9 * noise(s / 4.3, 5, 831)); let hole = 9, w = max(d - 0.4, (Y - lerp(4.6, 1.7, smoothstep(0.5, 0.95, worn)) - 0.2 * noise(s / 0.6, 1, 832)) * 0.75);
  /* pointed windows, buttresses between them */ if (abs(abs(q) - c.b) < 1.4) { for (const k of [-4.6, 0, 4.6]) { const a = abs(p - k); hole = min(hole, max(a - 0.62 + 0.45 * max(0, Y - 2.7), 1.25 - Y, Y - 4.1)); } for (const k of [-7.1, -2.3, 2.3, 7.1]) w = min(w, max(abs(p - k) - 0.36, abs(q) - c.b - 1.15 + 0.32 * max(0, Y - 1.2), -abs(q) + c.b - 0.2, Y - 3.3 + 0.6 * worn)); }
  /* the choir has a round end with an opening, the south wall a door */ if (p > c.a - 0.8) hole = min(hole, gap(q, 0.9, Y, -0.6, 2.9, 1)); if (q < 0 && abs(q + c.b) < 1) hole = min(hole, gap(p - 2.3 + 4.6, 0.7, Y, -0.6, 2.1, 1)); w = max(w, -hole);
  /* the tower: four thick walls, open above, a doorway through it into the nave */ { const P = p - c.tower, [e, t] = round(P, q, c.half - 0.45, c.half - 0.45), top = c.high - 3.4 * smoothstep(0.35, 0.8, clamp01(0.5 + 0.8 * noise(t / 3.4, 3, 833))) + 0.25 * noise(t / 0.6, 2, 834); let o = max(e - 0.48, (Y - top) * 0.8); const way = gap(q, 0.95, Y, -0.6, 2.7, 1); o = max(o, -way, -gap(P, 0.55, Y, 5.6, 7.9, 1), -gap(q, 0.55, Y, 5.6, 7.9, 1), -gap(P, 0.24, Y, 3, 4.2)); o = min(o, max(e - 0.62, abs(Y - 4.9) - 0.14)); if (P > 0 && P < c.half + 1) w = max(w, -way); w = min(max(w, max(abs(P), abs(q)) < c.half + 0.6 ? c.half - 0.5 - max(abs(P), abs(q)) : -9), o); }
  return max(w, -1.2 - Y);
};
let floorY = 0; const chapelFloor = () => (floorY ||= ground(CHAPEL.x, CHAPEL.z));
/** The old bridge: a low hump over one arch. */ const deckY = (p: number) => { const e = [-1, 1].map((q) => { const c = Math.cos(SPAN.t), s = Math.sin(SPAN.t), l = q * SPAN.long; return bank(SPAN.x + l * c, SPAN.z - l * s); }), t = clamp01((p / SPAN.long + 1) / 2); return lerp(e[0], e[1], t) + (4.62 - (e[0] + e[1]) / 2) * smoothstep(0, 1, 1 - abs(2 * t - 1)); }, bankY = new Map<string, number>(), bank = (x: number, z: number) => { const k = x + ',' + z; let y = bankY.get(k); if (y === undefined) bankY.set(k, (y = ground(x, z) + 0.05)); return y; };
const bridge = (x: number, y: number, z: number) => {
  const [p, q] = inRuin(SPAN, x, z); if (abs(p) > SPAN.long + 2 || abs(q) > 3) return 2; const t = deckY(p), n = 0.04 * noise(x / 0.6, z / 0.6 + y, 841); let d = max(abs(q) - SPAN.half + n, (y - t) * 0.9, abs(p) - SPAN.long); /* parapets, half gone */ { const w = 0.62 * clamp01(0.9 + 1.4 * noise(p / 2.1, q > 0 ? 3 : 8, 842)); if (w > 0.08) d = min(d, max(abs(abs(q) - SPAN.half + 0.18) - 0.2, y - t - w, t - 0.4 - y, abs(p) - SPAN.long + 0.5)); }
  return max(d, -max(hypot(p, max(0, y - 2.45) * 1.55) - 2.75, -9), 1 - y);
};
const fences = (x: number, y: number, z: number, g: number) => { let d = 2; for (const l of FENCES) for (let i = 1; i < l.length; i++) { const [ax, az] = l[i - 1], dx = l[i][0] - ax, dz = l[i][1] - az, L = hypot(dx, dz), t = clamp01(((x - ax) * dx + (z - az) * dz) / (L * L)), e = hypot(x - ax - dx * t, z - az - dz * t); if (e > 2) continue; const h = 1.0 * clamp01(1.05 + 1.5 * noise(x / 3.3, z / 3.3, 851)) + 0.08 * noise(x / 0.4, z / 0.4, 852); d = min(d, max(e - 0.27 - 0.04 * noise(x / 0.7, z / 0.7 + y, 853), y - g - h, g - 0.8 - y)); } return d; };
let gx = NaN, gz = NaN, gy = 0; const groundAt = (x: number, z: number) => { if (x !== gx || z !== gz) { gx = x; gz = z; gy = ground(x, z); } return gy; };
const drowned: Clay = {
  key: 'drowned', lo: [-42, 1.2, 153.5], hi: [33, 14.4, 216], step: 0.2, tris: 34000, dark: [0.8, 0.12],
  f: (x, y, z) => { const g = groundAt(x, z); if (y < g - 1) return 0.5; let d = min(church(x, y, z), bridge(x, y, z)); if (y < g + 6.5) for (const r of RUINS) d = min(d, house(r, x, y, z)); if (y < g + 1.6) d = min(d, fences(x, y, z, g)); return d; },
  paint: (x, y, z) => { const g = ground(x, z), h = y - g; return (h - 0.85 - 0.5 * noise(x / 2.3, z / 2.3, 861) - 0.3 * noise(x / 0.8, y / 0.7 + z / 0.8, 862)) * 0.5; },
  mat: (_x, _y, _z, _nx, ny) => (ny > 0.62 ? 'drownedtop' : 'drownedwall'),
};
export const CLAYS: Clay[] = [dam, drowned];
const kept = new Map<string, number[]>();
/** Floors of the dam and of the old bridge. */
export const woodFloors = (x: number, z: number): readonly number[] => { if (z < 118 || z > 218) return []; const k = `${x},${z}`; let l = kept.get(k); if (!l) { l = floors(dam, x, z); const [p, q] = inRuin(SPAN, x, z); if (abs(p) < SPAN.long && abs(q) < SPAN.half - 0.35) l = [...l, deckY(p)]; kept.set(k, l); } return l; };
