import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { block, floors, vault, type Clay } from './clay';
import { Y, bare, foot, type P3 } from './marmoplan';
/** The mountain itself, cut out by formulas: grey rock outside, white marble where the saws have been. Benches, the hall with its pillars, the light shaft with the stair in its walls, two tunnels, the quarry on top. tests/marmobake.test.ts turns it into triangles. */
const { min, max, abs, hypot, floor, sqrt } = Math;

// ------------------------------------------------------------------ ways that are cut into the rock or heaped up against it
export interface Way { p: P3[]; half: number; /** Height where the vault begins; none = open to the sky. */ spring?: number; /** Rough rock instead of sawn stone. */ rough?: number; /** A parapet along its free side, so high. */ wall?: number; /** Built up: solid from here on. */ from?: number | ((x: number) => number) }
/** The straight slide on which blocks were let down on ropes, from the edge of the top quarry over both benches to the yard. */
export const LIZZA: P3[] = [[-31, 25, -6.5], [-41.9, 17, 10], [-44.1, 17, 13.4], [-53.5, 10, 27.6], [-55.7, 10, 30.9], [-65, 3, 45.1]];
export const CUTS: Way[] = [
  /* the slide enters the top quarry through a notch */ { p: LIZZA.slice(0, 3), half: 2.7 },
  /* the cart road from the pass */ { p: [[-17, 20, -74], [-21, 22.6, -60], [-22, 25, -44]], half: 2.7, rough: 0.5 },
  /* the mule steps from the village */ { p: [[56, 13.1, -22], [47, 14.6, -22.5], [31, 21.4, -19], [16, 25, -18]], half: 1.8, rough: 0.8 },
  /* the way down the southern spine */ { p: [[-11, 25, 3], [-16, 21.6, 19], [-24, 15.4, 38], [-23, 9.8, 54], [-19, 7.4, 64]], half: 2.4, rough: 0.9 },
  /* the cleft: a narrow gully from the wood below the pass to the back of the top quarry */ { p: [[12, 25, -40], [19, 24.2, -48], [27, 19.6, -58], [27.5, 17.8, -65]], half: 1.7, rough: 1 },
  /* the ledge from the pass to the upper bench */ { p: [[-43, 17, -47], [-45, 17.4, -57], [-46, 19.4, -68]], half: 1.6, rough: 0.7 },
  /* down from the lower bench to the southern slope */ { p: [[-55, 10, 40], [-54, 8.2, 47], [-51, 3.6, 59]], half: 1.9, rough: 0.6 },
];
export const TUNNELS: Way[] = [
  /* the railway: out of the hall to the viaduct */ { p: [[-8, 3, 18], [-3.4, 4.2, 31], [1, 6.2, 46], [4, 7.95, 59], [5, 8, 67]], half: 2.25, spring: 2.3, rough: 0.35 },
  /* the old drift: narrow, with a chamber in the middle, out to the olive terraces */ { p: [[-5, 3, 12], [6, 3.4, 15], [15, 4.6, 9.5], [23, 5.4, 8.5], [36, 7.4, 12], [54, 9.2, 10]], half: 1.35, spring: 1.5, rough: 0.5 },
  /* the side gallery: up from the southern wall of the hall to the lower bench */ { p: [[-39, 3, 19], [-39, 3.5, 25], [-39.6, 8.6, 37], [-42, 10, 41], [-52, 10, 41]], half: 1.3, spring: 1.6, rough: 0.35 },
  /* the door from the lower bench to the balcony */ { p: [[-43, 10, -12.5], [-51, 10, -12.5]], half: 1.2, spring: 1.5 },
];
export const RAMPS: Way[] = [
  { p: LIZZA, half: 2.6, from: (x) => (x > -47.6 ? 15 : -9) }, /* the ramp for lorries, from the yard to the lower bench */ { p: [[-63.3, 3, -9], [-63.3, 10, -27.5], [-62.4, 10, -31], [-55, 10, -32]], half: 2.7 },
  /* steps along the walls: lower bench to upper bench, upper bench to the top */ { p: [[-49.6, 10, -17], [-49.6, 17, -31.5], [-46.4, 17, -33]], half: 1.6 }, { p: [[-39.6, 17, -45], [-39.6, 25, -28.5], [-36.4, 25, -27]], half: 1.6 },
  /* the stair in the light shaft: three flights round its walls to the balcony */ { p: [[-14.8, 25, -3.4], [-12.8, 25, -3.4], [-4.6, 20, -3.4], [-3.4, 20, -3.4]], half: 1.4, from: 17.3, wall: 0.95 }, { p: [[-3.4, 20, -3.4], [-3.4, 20, -4.6], [-3.4, 15, -11.4], [-3.4, 15, -12.6]], half: 1.4, wall: 0.95 }, { p: [[-3.4, 15, -12.6], [-4.8, 15, -12.6], [-13.6, 10, -12.6], [-17, 10, -12.6]], half: 1.4, wall: 0.95 },
  /* and from the balcony to the floor of the hall */ { p: [[-17.4, 10, -9.6], [-19.2, 10, -9.6], [-33, 3, -9.6]], half: 1.4 },
];
/** The hall: walls, height of its ceiling in front and behind, its pillars (x, z, half sizes). */
export const HALL = { x0: -46, x1: -2, z0: -14, z1: 22, front: 14.2, back: 17.3, step: -36 } as const, PILLARS = [[-37.5, 4, 2.6, 2.6], [-13, 9.5, 2.5, 2.5], [-27, 18.5, 2.4, 3.6]] as const;
/** The light shaft. */ export const WELL = { x0: -14.4, x1: -2, z0: -14, z1: -2 } as const;
/** The old chamber in the drift. */ export const CELL = { x0: 13, x1: 25, z0: 3.5, z1: 13.5, y: 4.9, high: 4.2 } as const;
export const CROWN = { x0: -38, x1: 18, z0: -46, z1: 6 } as const;
/** Distance to a way in the plan and the height of its floor there. */
const boxes = new Map<Way, readonly [number, number, number, number]>();
const out: [number, number] = [0, 0];
const along = (w: Way, x: number, z: number): boolean => {
  let b = boxes.get(w); if (!b) { b = [min(...w.p.map((q) => q[0])) - w.half - 2, min(...w.p.map((q) => q[2])) - w.half - 2, max(...w.p.map((q) => q[0])) + w.half + 2, max(...w.p.map((q) => q[2])) + w.half + 2]; boxes.set(w, b); } if (x < b[0] || z < b[1] || x > b[2] || z > b[3]) return false;
  let best = 1e9, y = 0; for (let i = 0; i + 1 < w.p.length; i++) { const [ax, ay, az] = w.p[i], [bx, by, bz] = w.p[i + 1], dx = bx - ax, dz = bz - az, t = clamp01(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)), d = hypot(x - ax - dx * t, z - az - dz * t); if (d < best) { best = d; y = ay + (by - ay) * t; } } out[0] = best; out[1] = y; return true;
};
const FAR = 2;
const open = (w: Way, x: number, y: number, z: number, rag: number) => (along(w, x, z) ? max(out[0] - w.half - rag * (w.rough ?? 0) - (w.rough ? 0.10 * max(0, y - out[1]) : 0), (out[1] - y) * 0.85) : FAR);
const bore = (w: Way, x: number, y: number, z: number, rag: number) => (along(w, x, z) ? max(vault(out[0], y - out[1], w.half, w.spring!) - rag * (w.rough ?? 0) * 0.6, (out[1] - y) * 0.9) : FAR);
const heap = (w: Way, x: number, y: number, z: number) => (along(w, x, z) ? max(out[0] - w.half, (y - out[1]) * 0.85, w.from === undefined ? -9 : (typeof w.from === 'number' ? w.from : w.from(x)) - y) : FAR);
const box = (x: number, y: number, z: number, x0: number, x1: number, y0: number, y1: number, z0: number, z1: number) => block(x - (x0 + x1) / 2, y - (y0 + y1) / 2, z - (z0 + z1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2);

/** Parapets of marble: along the stair in the shaft, round the rim of the shaft (low, one can shoot down over it), along the balcony with a gap at the head of the steps, beside the upper half of the steps. Nobody falls by accident, and there is something to kneel behind. */
const T = 0.45, STAIR = RAMPS.filter((w) => w.wall), walls = (x: number, y: number, z: number) => {
  const W = WELL; /* the edge of the lower bench above the ramp for lorries */ if (x > -62 && x < -58 && z > -29 && z < -3) return y < Y.low - 1 ? FAR : box(x, y, z, -60.5, -60.5 + T, Y.low - 0.4, Y.low + 0.95, -26.4, -6); if (x < HALL.x0 - 1 || x > W.x1 + 1.5 || z < HALL.z0 - 1 || z > W.z1 + 1.5 || y < Y.yard) return FAR; let c = FAR;
  if (x > W.x0 - 0.2 && x < W.x1 && z > W.z0 && z < W.z1) { let on = FAR, side = FAR, floor_ = 0; for (const w of STAIR) if (along(w, x, z)) { on = min(on, out[0] - w.half); if (out[0] - w.half > 0 && out[0] - w.half < side) { side = out[0] - w.half; floor_ = out[1]; } } if (on > 0 && side < 2) c = max(side - T, -on, y - floor_ - 0.95, floor_ - 1.6 - y); }
  c = min(c, max(block(x - (W.x0 + W.x1) / 2, y - (Y.top + 0.05), z - (W.z0 + W.z1) / 2, (W.x1 - W.x0) / 2 + T, 0.5, (W.z1 - W.z0) / 2 + T), -block(x - (W.x0 + W.x1) / 2, 0, z - (W.z0 + W.z1) / 2, (W.x1 - W.x0) / 2, 9, (W.z1 - W.z0) / 2), -(max(abs(z + 3.4) - 1.6, x - W.x0 - 0.3))));
  c = min(c, box(x, y, z, HALL.x0 - 0.2, -20.4, Y.low - 0.3, Y.low + 0.95, -11 - T, -11)); if (x < -17 && x > -27) c = min(c, max(box(x, y, z, -27, -15.8, Y.yard, 99, -8.2, -8.2 + T), y - (min(Y.low, 3 + ((x + 33) * 7) / 13.8) + 0.95))); return c;
};

// ------------------------------------------------------------------ the natural rock
const LO: P3 = [-66.5, 0.5, -78], HI: P3 = [57.5, 38, 67];
const peak = (x: number, z: number) => 31 + 2.6 * noise(x / 15, z / 15, 711) + 3 * smoothstep(-30, -56, z) + 1.5 * smoothstep(8, 34, x) - 7.6 * smoothstep(2, 15, z) - 10 * smoothstep(17, 56, z);
const natural = (x: number, z: number) => { const e = foot(x, z), g = bare(x, z); return lerp(g - 1.2, max(g + 2, peak(x, z)), 0.6 * smoothstep(-0.6, 3.4, e) + 0.4 * smoothstep(2.5, 21, e)) + (0.7 * noise(x / 4.6, z / 4.6, 712) + 0.3 * noise(x / 1.9, z / 1.9, 713)) * smoothstep(1, 5, e); };
const C = 0.5, NX = Math.round((HI[0] - LO[0]) / C) + 3, NZ = Math.round((HI[2] - LO[2]) / C) + 3; let H: Float32Array | null = null, K: Float32Array;
const relief = () => { H = new Float32Array(NX * NZ); K = new Float32Array(NX * NZ); for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) H[j * NX + i] = natural(LO[0] + (i - 1) * C, LO[2] + (j - 1) * C); for (let j = 0; j < NZ; j++) for (let i = 0; i < NX; i++) { let g = 0; for (let b = -2; b <= 2; b++) for (let a = -2; a <= 2; a++) { const p = min(NX - 2, max(1, i + a)), q = min(NZ - 2, max(1, j + b)), o = q * NX + p; g = max(g, hypot(H[o + 1] - H[o - 1], H[o + NX] - H[o - NX]) / (2 * C)); } K[j * NX + i] = 1 / sqrt(1 + g * g); } };
/** Top of the rock as it was before the quarrymen came, and how steep it is there. */
const look = (a: Float32Array, x: number, z: number) => { const u = min(NX - 1.001, max(0, (x - LO[0]) / C + 1)), v = min(NZ - 1.001, max(0, (z - LO[2]) / C + 1)), i = u | 0, j = v | 0, p = u - i, q = v - j, o = j * NX + i; return (a[o] * (1 - p) + a[o + 1] * p) * (1 - q) + (a[o + NX] * (1 - p) + a[o + NX + 1] * p) * q; };
export const rockTop = (x: number, z: number) => { if (!H) relief(); return look(H!, x, z); };

/** What the saws have taken away, less than 0 inside. */
const sawn = (x: number, y: number, z: number) => {
  let c = FAR; const B = HALL;
  /* in front of the mountain everything is gone */ c = min(c, x + 60.9);
  if (x < -37) { /* lower bench on both sides of the mouth, and the forecourt between them */ c = min(c, box(x, y, z, -70, -48, Y.low, 90, -54, -4.5), box(x, y, z, -70, -48, Y.low, 90, 13, 46.5), box(x, y, z, -70, -48, Y.yard, 90, -4.6, 13.1), box(x, y, z, -70, -38, Y.high, 90, -50, 40), box(x, y, z, -70, -44.4, Y.high, 90, -54.6, -49)); }
  c = min(c, box(x, y, z, CROWN.x0 - 0.2, CROWN.x1, Y.top, 90, CROWN.z0, CROWN.z1)); for (const i of [0]) c = min(c, open(CUTS[i], x, y, z, 0)); return max(c, -9 * 0 - 9, B.x0 - 999);
};
/** The hall and the shaft. */
const cave = (x: number, y: number, z: number) => {
  const B = HALL, W = WELL; if (x > B.x1 + 3 || z < B.z0 - 3 || z > B.z1 + 3) return FAR; let c = min(box(x, y, z, B.x0, B.step + 0.1, Y.yard, B.front, B.z0, B.z1), box(x, y, z, B.step, B.x1, Y.yard, B.back, B.z0, B.z1)); c = min(c, box(x, y, z, -52, B.x0 + 1, Y.yard, 13.4, -4.6, 13.1), box(x, y, z, W.x0, W.x1, Y.yard, 90, W.z0, W.z1));
  for (const [px, pz, a, b] of PILLARS) c = max(c, -(max(abs(x - px) - a, abs(z - pz) - b))); /* the balcony along the northern wall */ return max(c, -box(x, y, z, B.x0 - 1, -15.8, -5, Y.low, B.z0 - 1, -11));
};
const rockCut = (x: number, y: number, z: number, rag: number) => { let c = FAR; for (let i = 1; i < CUTS.length; i++) c = min(c, open(CUTS[i], x, y, z, rag)); for (const t of TUNNELS) c = min(c, bore(t, x, y, z, rag)); const q = CELL; if (x > q.x0 - 3 && x < q.x1 + 3 && z > 0 && z < 17) c = min(c, max(box(x, y, z, q.x0, q.x1, q.y, q.y + q.high, q.z0, q.z1) - 0.3 * rag, -(hypot(x - 19.4, z - 11.2) - 1.15 - 0.1 * max(0, y - q.y - 2.4)))); return c; };
const f = (x: number, y: number, z: number) => {
  if (!H) relief(); const t = look(H!, x, z), k = look(K, x, z), top = (y - t) * k; if (top > 3 && x > -60 && !(x < -30 && y < 27)) return min(top, FAR);
  const near = abs(top) < 1.4, rag = noise(x / 1.7 + y * 0.35, z / 1.7 - y * 0.3, 721) * 0.5 + noise(x / 0.7, z / 0.7 + y / 0.9, 722) * 0.2; let d = top; if (near) d += (0.28 * noise(y / 1.5 + 0.15 * x, (x + z) / 7, 723) + 0.35 * rag) * 0.8 * (1 - k * 0.5);
  const s = min(sawn(x, y, z), cave(x, y, z)); d = max(d, -s, -rockCut(x, y, z, rag)); for (const w of RAMPS) d = min(d, heap(w, x, y, z)); return min(d, walls(x, y, z));
};
/** Rough grey stone or sawn white marble. */
const mat = (x: number, y: number, z: number, _nx: number, ny: number, _nz: number) => {
  const a = abs(min(sawn(x, y, z), cave(x, y, z))), b = abs(rockCut(x, y, z, 0)); let r = FAR; for (const w of RAMPS) r = min(r, abs(heap(w, x, y, z))); r = min(r, abs(walls(x, y, z)));
  if (min(a, r) < 0.14) return ny > 0.6 ? 'marblefloor' : 'marblecut'; if (b < 0.5) return ny > 0.6 ? 'marblefloor' : 'marblerough'; return ny > 0.75 ? 'karsttop' : 'karst';
};
/** Lamps on the ceilings of the tunnels and at the back of the hall, where no daylight comes: x, y (the rock they hang on), z. */
export const LAMPS: readonly P3[] = [
  /* the railway */ [-6.4, 7.95, 23], [-1.6, 9.3, 36], [2.2, 11.1, 50], /* the drift and its chamber */ [1.4, 6.15, 13.7], [16.6, 9.1, 7], [22.4, 9.0, 10.6], [31, 9.35, 10.4], [43, 10.8, 11.2], /* the side gallery */ [-39.2, 8.0, 28.6], [-40.4, 12.15, 39.4],
];
export const mountain: Clay = { key: 'marmo', lo: LO, hi: HI, step: 0.25, tris: 90000, dark: [0.52, 0.4], lazy: true, lamps: LAMPS.map(([x, y, z]) => [x, y - 0.35, z] as const), f, mat };
export const CLAYS: Clay[] = [mountain];
/** So deep the ground lies under the mountain; h = as high as it lay before. */
export const under = (x: number, z: number, h: number) => { const e = min(foot(x, z), x + 61.4); return e < 0.7 ? h : min(h, lerp(h, 0.9, smoothstep(0.7, 2.6, e))); };
/** How much steps and shots ring here: most in the hall, a little less in the tunnels, not at all under the sky. */
export const ringing = (x: number, y: number, z: number) => { const B = HALL, W = WELL; if (x > B.x0 && x < B.x1 && z > B.z0 && z < B.z1 && y < B.back) return x > W.x0 && z < W.z1 && y > 12 ? 0.5 : 0.9; if (x > CELL.x0 && x < CELL.x1 && z > CELL.z0 && z < CELL.z1 && y > CELL.y - 1 && y < CELL.y + CELL.high) return 0.8; if (rockTop(x, z) < y + 2.5) return 0; for (const t of TUNNELS) if (along(t, x, z) && out[0] < t.half + 0.4 && y > out[1] - 1 && y < out[1] + t.spring! + t.half + 0.5) return 0.8; return 0; };
const kept = new Map<string, number[]>(); void floor;
export const marmoFloors = (x: number, z: number): readonly number[] => { if (x < LO[0] || x > HI[0] || z < LO[2] || z > HI[2] || foot(x, z) < -0.8) return []; const k = `${x},${z}`; let l = kept.get(k); if (!l) kept.set(k, (l = floors(mountain, x, z))); return l; };
