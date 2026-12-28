import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { block, hollow, smax, smin, vault, type Clay, type Hollow } from './clay';
/** The four places of the desert map that are cut out of clay and rock: the houses dug into the hill, the ksar, the old watchtower and the Roman cistern. All numbers in metres. */
const { hypot, abs, max, min, sin, cos, atan2, floor, sqrt, PI } = Math;
export const PLAIN = 6;

// ------------------------------------------------------------------ The Pit Houses: a bare hill with round courtyards sunk into it, as in Matmata
export const HILL = { x: -88, z: 0, rx: 31, rz: 28, top: 13.1, floor: 6.05 } as const;
/** Courtyards: x, z from the middle of the hill, radius. The first is the big one with the flag and the stair. */
export const PITS = [{ x: 0, z: 1, r: 5.9 }, { x: -13, z: -8.5, r: 4.7 }, { x: 13.5, z: -9, r: 4.7 }, { x: 12, z: 11.5, r: 4.5 }] as const;
const way = (ax: number, az: number, bx: number, bz: number, half = 0.98, spring = 1.42): Hollow => ({ ax, az, bx, bz, half, spring, y: HILL.floor });
/** Dark passages: three from the foot of the hill, three between the courtyards; then narrower ones that lead on from the rooms, so that hardly any room is a dead end. */
export const GALLERIES: readonly Hollow[] = [way(-34, -5.4, -13, -8.5), way(34, -7.6, 13.5, -9), way(13.4, 32, 12, 11.5), way(-13, -8.5, 0, 1), way(13.5, -9, 0, 1), way(12, 11.5, 0, 1), way(-13, -8.5, -0.2, -8.1, 0.82, 1.36), way(-0.2, -8.1, 13.5, -9, 0.82, 1.36), way(-12.7, 0.4, -10.4, 4.4, 0.8, 1.36), way(17.8, -1.3, 13.0, 9.4, 0.82, 1.36)];
/** A room off a courtyard: which one, the direction it lies in (degrees, 0 = east, 90 = south), how long and wide. */
export const ROOMS = [[0, 96, 5, 1.75], [0, -92, 4.9, 1.75], [0, 162, 5, 1.7], [1, -88, 4.4, 1.65], [1, 88, 4.3, 1.5], [2, -80, 4.2, 1.6], [2, 60, 3.6, 1.4], [3, 165, 3.8, 1.5]] as const;
const DOORS: Hollow[] = [], CELLS: Hollow[] = []; for (const [p, a, L, w] of ROOMS) { const { x, z, r } = PITS[p], c = cos((a * PI) / 180), s = sin((a * PI) / 180); DOORS.push(way(x + c * (r - 1), z + s * (r - 1), x + c * (r + 1.4), z + s * (r + 1.4), 0.68, 1.42)); CELLS.push(way(x + c * (r + 0.95), z + s * (r + 0.95), x + c * (r + 0.95 + L), z + s * (r + 0.95 + L), w, 1.3)); }
/** The stair in the wall of the big courtyard: from this angle round to that one, up to the top of the hill. */
export const STEPS = { a0: -23, a1: 86, r0: 5.6, r1: 7.05 } as const;
/** Little store rooms high up in the walls, reached by a rope only: courtyard, direction, how high. */
const LOFTS = [[0, 121, 3.5], [0, -172, 3.75], [0, -118, 3.45], [0, -62, 3.7], [1, -44, 3.4], [1, 62, 3.6], [1, 134, 3.35], [1, -138, 3.65], [2, -30, 3.5], [2, 108, 3.6], [2, -140, 3.4], [3, 128, 3.5], [3, -100, 3.6], [3, 206, 3.35]] as const;
/** Benches of clay along the walls: courtyard, from this direction to that one. */
const BENCHES = [[1, -72, -18], [2, 84, 122], [3, 104, 142]] as const;
/** On the southern side of the last courtyard the wall has come down: a ramp of earth leads up over it and out onto the slope. */
export const BREACH = { p: 3, deg: 21, from: 2.6, to: 15.5, high: 1.35 } as const;
const HERMIT = { x: -15.5, z: 10.5 } as const; /** The tomb of a holy man on top of the hill: a white dome one sees from both camps. */ export const TOMB = { x: HILL.x + HERMIT.x, z: HILL.z + HERMIT.z, y: 13.0 } as const;
export const hillTop = (x: number, z: number) => { const u = x - HILL.x, v = z - HILL.z, a = atan2(v / HILL.rz, u / HILL.rx), s = ((abs(u) / HILL.rx) ** 2.6 + (abs(v) / HILL.rz) ** 2.6) ** (1 / 2.6) * (1 + 0.05 * sin(a * 3 + 1) + 0.035 * noise(x / 9, z / 9, 301)), y = PLAIN - 0.9 + (HILL.top - PLAIN + 0.9) * (1 - smoothstep(0.6, 1.04, s)) + 0.22 * noise(x / 6, z / 6, 302) + 0.1 * noise(x / 2.2, z / 2.2, 303), d = hypot(u - HERMIT.x, v - HERMIT.z); return d < 6 ? lerp(TOMB.y, y, smoothstep(3.6, 6, d)) : y; };
const climb = (deg: number) => { const L = ((STEPS.a1 - STEPS.a0) * PI * 6.3) / 180, u = ((deg - STEPS.a0) * PI * 6.3) / 180, up = (HILL.top - HILL.floor) / L, rise = 0.27, y = clamp01(u / L) * L * up, k = floor(y / rise), t = y / rise - k; return HILL.floor + lerp(y, (k + smoothstep(0.35, 1, t)) * rise, 0.6); };
/** Difference of two directions in degrees, -180 to 180. */ const turn = (a: number, b: number) => ((((a - b + 180) % 360) + 360) % 360) - 180;
/** How far a spot is from the wall of a courtyard, seen from above; less than 0 = inside. They were dug by hand and are not quite round. */
const rim = (i: number, u: number, v: number) => { const p = PITS[i], r = hypot(u - p.x, v - p.z), a = atan2(v - p.z, u - p.x), still = i ? 1 : smoothstep(-40, -60, turn((a * 180) / PI, 32)) + smoothstep(68, 88, turn((a * 180) / PI, 32)) /* where the stair is the wall stays as it was worked out */; return r - p.r * (1 + still * (0.030 * sin(2 * a + i * 1.7) + 0.022 * sin(3 * a + i * 2.3) + 0.012 * sin(5 * a + i))); };
/** Whitewashed fronts where the three passages leave the hill, so that one sees from the camp where the way in is: middle, and the direction that leads in. */
export const MOUTHS = GALLERIES.slice(0, 3).map((g) => { const L = hypot(g.bx - g.ax, g.bz - g.az), c = (g.bx - g.ax) / L, s = (g.bz - g.az) / L; let u = 0; while (u < L && hillTop(HILL.x + g.ax + c * u, HILL.z + g.az + s * u) < HILL.floor + 0.8) u += 0.1; return { x: g.ax + c * u, z: g.az + s * u, c, s }; });
/** Before each of them a yard is cut into the slope: how deep and how wide to each side. */ const FORE = { deep: 5.5, wide: 5.1 } as const;
const along = (m: (typeof MOUTHS)[number], u: number, v: number): [number, number] => [(u - m.x) * m.c + (v - m.z) * m.s, (u - m.x) * m.s - (v - m.z) * m.c];
const fore = (m: (typeof MOUTHS)[number], u: number, v: number) => { const [a, b] = along(m, u, v); return a > -9 ? ((max(0, a) / FORE.deep) ** 2.6 + (abs(b) / (FORE.wide + 0.35 * max(0, -a))) ** 2.6) ** (1 / 2.6) * 5.2 - 5.2 : 9; };
/** Rooms in these fronts, beside the way in: which front, which side. */
const SIDES_ = [[0, 1], [0, -1], [1, -1], [2, 1], [2, -1]] as const, HUTS = SIDES_.map(([i, k]) => { const m = MOUTHS[i], at = (a: number, b: number): [number, number] => [m.x + m.c * a + m.s * b, m.z + m.s * a - m.c * b], [ax, az] = at(4.0, 3.05 * k), [bx, bz] = at(6.1, 3.75 * k), [cx, cz] = at(5.7, 3.62 * k), [dx, dz] = at(9.0, 4.75 * k); return { door: way(ax, az, bx, bz, 0.66, 1.38), cell: way(cx, cz, dx, dz, 1.45, 1.22), eye: at(5.0, 1.75 * k), m }; });
/** For what stands in them: the door and the far end of every such room, in world measures, and which way it leads. */
export const FRONT_ROOMS = HUTS.map(({ cell: g }) => { const L = hypot(g.bx - g.ax, g.bz - g.az); return { x: HILL.x + g.ax, z: HILL.z + g.az, c: (g.bx - g.ax) / L, s: (g.bz - g.az) / L, L, w: g.half }; });
/** Along the ramp of the fallen wall, and beside it; and how high the earth lies there over the floor of the yard. */
const slide = (u: number, v: number): [number, number] => { const p = PITS[BREACH.p], a = (BREACH.deg * PI) / 180, x = u - p.x, z = v - p.z; return [x * cos(a) + z * sin(a), -x * sin(a) + z * cos(a)]; };
const heapY = (r: number, s: number, u: number, v: number) => BREACH.high * smoothstep(BREACH.from, 6.6, r) * (1 - smoothstep(9.5, 14.5, r)) + 0.10 * noise(u / 0.9, v / 0.9, 307) * smoothstep(3, 5, r) + 0.12 * max(0, abs(s) - 0.9);
const inBreach = (u: number, y: number, v: number) => { const [r, s] = slide(u, v); if (r < 1 || r > BREACH.to + 2 || abs(s) > 6) return 9; const Y = y - HILL.floor, w = 1.55 + 0.30 * max(0, Y - 0.6) + 0.45 * noise(r / 1.7, Y / 1.5, 308) + 0.05 * max(0, r - 8) + 0.9 * smoothstep(10, 14, r); return max(abs(s) - w, (heapY(r, s, u, v) - Y) * 0.85, r - BREACH.to, 1.5 - r); };
/** A shaft that lets light into a room. */ const LIGHTS = [[CELLS[1], 0.72], [CELLS[0], 0.6], [CELLS[3], 0.55]].map(([g, t]) => { const h = g as Hollow, q = t as number; return [lerp(h.ax, h.bx, q), lerp(h.az, h.bz, q)] as const; });
const bench = (u: number, y: number, v: number) => { let d = 9; const C = column(u, v); for (const [i, a, b] of BENCHES) { const p = PITS[i], w = (C.turns[i] * 180) / PI, e = C.rims[i]; if (e < -1.4 || e > 0.6) continue; d = min(d, block(e + 0.02, y - HILL.floor - 0.09, (turn(w, (a + b) / 2) * PI * p.r) / 180, 0.44, 0.30, ((b - a) * PI * p.r) / 360, 0.08)); } return d; };
/** Everything about a spot that does not depend on the height, kept for the row that is being worked on: the formula is asked many times above the same spot. */
interface Near { h: Hollow; s: number; e: number; t: number; L: number; k: 0 | 1 | 2 }
interface Column { rims: number[]; turns: number[]; fores: number[]; abs: [number, number][]; near: Near[]; lofts: [number, number, number, number][]; r: number; s: number; wave: number; light: number; edge: number[] }
const ALL_HOLLOWS: readonly (readonly [Hollow, 0 | 1 | 2])[] = [...GALLERIES.map((g) => [g, 0] as const), ...DOORS.map((g) => [g, 1] as const), ...HUTS.map((h) => [h.door, 1] as const), ...CELLS.map((g) => [g, 2] as const), ...HUTS.map((h) => [h.cell, 2] as const)];
const row = { v: NaN, list: new Map<number, Column>() };
const column = (u: number, v: number): Column => {
  if (row.v !== v) { row.v = v; row.list.clear(); } let c = row.list.get(u); if (c) return c; const near: Near[] = [];
  for (const [h, k] of ALL_HOLLOWS) { const dx = h.bx - h.ax, dz = h.bz - h.az, L = hypot(dx, dz), t = ((u - h.ax) * dx + (v - h.az) * dz) / L, s = ((u - h.ax) * dz - (v - h.az) * dx) / L, e = abs(t - L / 2) - L / 2; if (e < 1.7 && abs(s) < h.half + 1.7) near.push({ h, s, e, t, L, k }); }
  const rims = PITS.map((_, i) => rim(i, u, v)), turns = PITS.map((p) => atan2(v - p.z, u - p.x)), lofts: Column['lofts'] = []; for (const [i, deg, up] of LOFTS) { const p = PITS[i], a = (deg * PI) / 180, x = (u - p.x) * cos(a) + (v - p.z) * sin(a), s = -(u - p.x) * sin(a) + (v - p.z) * cos(a); if (abs(s) < 1.8 && x > 2 && x < p.r + 2.9) lofts.push([x - p.r, s, up, i]); }
  const [r, s] = slide(u, v); let light = 9; for (const [x, z] of LIGHTS) light = min(light, hypot(u - x, v - z) - 0.33);
  c = { rims, turns, fores: MOUTHS.map((m) => fore(m, u, v)), abs: MOUTHS.map((m) => along(m, u, v)), near, lofts, r, s, light, wave: 0.25 * noise(u / 3, v / 3, 309), edge: rims.map((e, i) => (e < 2.2 ? max(0, noise(turns[i] * PITS[i].r * 1.25, i * 3 + 0.4, 310) - 0.12) : 0)) }; row.list.set(u, c); return c;
};
const inHill = (u: number, y: number, v: number) => {
  const C = column(u, v), Y = y - HILL.floor, wob = 0.07 * noise(u / 1.6, v / 1.6 + y / 2.1, 304) + 0.04 * noise(u / 0.7 + y, v / 0.7, 305), bed = Y > 1.9 ? 0.075 * noise(Y * 1.9 + C.wave, 5.1, 306) * smoothstep(1.9, 2.6, Y) : 0 /* harder and softer layers of the earth */; let c = 9;
  C.rims.forEach((e, i) => { if (e < 2.2) c = min(c, e - 0.030 * Y - 0.16 * C.edge[i] * smoothstep(3.2, 6.8, Y) /* the rain has washed runnels into the upper edge */ + wob + bed); });
  for (const e of C.fores) if (e < 2) c = min(c, e - 0.05 * Y + wob * 0.8 + bed * 0.7);
  for (const { h, s, e, t, L, k } of C.near) { const a = vault(s, Y, h.half, h.spring), m = max(a, e); let d = max(m > 0 ? hypot(max(a, 0), max(e, 0)) : m, -Y); if (k === 2) { d += wob * 0.4; if (h.half > 1.47 || L < 4) d = min(d, block(abs(t - L * 0.52) - 0.95, Y - 1.32, abs(s) - h.half, 0.36, 0.27, 0.34, 0.06)); /* shelves in the walls */ } c = smin(c, k ? d : d + wob * 0.6, k ? 0.08 : 0.16); }
  for (const [x, s, up] of C.lofts) c = smin(c, max(vault(s, Y - up, 0.46, 0.66), up - Y, abs(x) - 1.35), 0.06);
  /* two small windows over each front door */ C.abs.forEach(([a, b], i) => { if (C.fores[i] < 2.4) c = min(c, block(abs(b) - 1.7, Y - 3.15, a - 5.4, 0.27, 0.34, 0.7, 0.05)); });
  if (C.light < 2) c = min(c, max(C.light, 2.4 - Y));
  { const p = PITS[0], r = hypot(u - p.x, v - p.z), a = (C.turns[0] * 180) / PI; if (r > 4.5 && r < 9) { const d = max(abs(r - (STEPS.r0 + STEPS.r1) / 2) - (STEPS.r1 - STEPS.r0) / 2, ((abs(a - (STEPS.a0 + STEPS.a1) / 2) - (STEPS.a1 - STEPS.a0) / 2) * PI * 6.3) / 180, (climb(a) - y) * 0.84); c = min(c, d); } }
  if (C.r > 1 && abs(C.s) < 6) c = smin(c, inBreach(u, y, v), 0.2);
  return max(c, HILL.floor - y);
};
/** Low walls round the edges, so that nobody walks over them in the dark. They have gaps, one of them at the head of the stair. */
const parapet = (u: number, y: number, v: number, t: number) => {
  const up = y - t; if (up > 1.1 || up < -1.6) return 9; let d = 9; const C = column(u, v); const high = 0.52 + 0.06 * noise(u / 0.9, v / 0.9, 311);
  PITS.forEach((_, i) => { const e = C.rims[i] - 0.030 * (y - HILL.floor); if (e < -0.4 || e > 2.6) return; const a = (C.turns[i] * 180) / PI, stair = i ? 0 : smoothstep(62, 58, abs(turn(a, 34))), o = i ? 0.5 : lerp(0.5, 1.85, stair), hole = i ? 0.16 + 0.2 * noise(a / 26 + i * 9, 1.5, 312) : noise(a / 22, 4.5, 312) * 0.5 + 0.25; let g = max(abs(e - o) - 0.19, up - high, -up - 1.5, (0.06 - hole) * 6); if (!i) g = max(g, 1.4 - abs(turn(a, 92)) * 0.1); if (i === BREACH.p) g = max(g, 2.6 - abs(C.s)); d = min(d, g); });
  MOUTHS.forEach((_, i) => { const e = C.fores[i] - 0.05 * (y - HILL.floor); if (e < -0.4 || e > 1.4) return; const [a] = C.abs[i]; d = min(d, max(abs(e - 0.42) - 0.18, up - high + 0.1, -up - 1.5, 1.1 - a)); });
  return d;
};
/** What is built before the earth: a thick white frame round each way in, with a step in the middle. */
const frame = (u: number, y: number, v: number) => { let d = 9; const C = column(u, v), Y = y - HILL.floor; for (let i = 0; i < MOUTHS.length; i++) { const e = C.fores[i], [a, b] = C.abs[i]; if (a < 3 || abs(b) > 2.2 || Y > 3.2) continue; const wob = 0.02 * noise(b / 0.8, Y / 0.8, 313); d = min(d, max(min(block(Y, b, 0, 2.72, 1.52, 1, 0.1), block(Y, b, 0, 2.95, 0.72, 1, 0.1)), abs(e + 0.02 - 0.05 * Y) - 0.20, -vault(b, Y, 0.94, 1.40)) + wob); } return d; };
const white = (u: number, y: number, v: number) => {
  let d = 9; const Y = y - HILL.floor; for (const g of [...DOORS, ...CELLS, ...HUTS.map((h) => h.cell), ...HUTS.map((h) => h.door)]) d = min(d, hollow(g, u, y, v) - (g.half > 1 ? 0.45 : 0.14)); for (const g of [...DOORS, ...HUTS.map((h) => h.door)]) d = min(d, hollow({ ...g, half: 1.05, spring: 1.62 }, u, y, v) - 0.05);
  for (const [i, deg, up] of LOFTS) { const p = PITS[i], a = (deg * PI) / 180, x = (u - p.x) * cos(a) + (v - p.z) * sin(a), s = -(u - p.x) * sin(a) + (v - p.z) * cos(a); d = min(d, max(vault(s, Y - up, 0.66, 0.70), up - 0.18 - Y, abs(x - p.r) - 1.2)); }
  /* the lower part of the walls in two of the courtyards, and of the fronts */ for (const i of [0, 2]) { const e = rim(i, u, v), a = atan2(v - PITS[i].z, u - PITS[i].x); d = min(d, max(e - 0.5, Y - 1.95 - 0.22 * noise(a * 2.2, i, 314))); } for (const m of MOUTHS) { const [a, b] = along(m, u, v); d = min(d, max(fore(m, u, v) - 0.6, Y - 2.55 - 0.3 * noise(b / 1.7, 2, 314), 1.2 - a)); }
  return min(d, frame(u, y, v) - 0.05, bench(u, y, v) - 0.06, y > hillTop(u + HILL.x, v + HILL.z) - 0.2 && min(rim(0, u, v), rim(2, u, v), ...MOUTHS.map((m) => fore(m, u, v))) < 2.6 ? parapet(u, y, v, hillTop(u + HILL.x, v + HILL.z)) - 0.1 : 9);
};
export const pits: Clay = {
  key: 'pits', dark: [0.52, 0.34], lo: [HILL.x - 35, 5.2, HILL.z - 32], hi: [HILL.x + 35, 14.6, HILL.z + 32], step: 0.155, tris: 31000,
  f: (x, y, z) => { const t = hillTop(x, z), u = x - HILL.x, v = z - HILL.z, wall = parapet(u, y, v, t), d = min((y - t) * 0.72, wall); if (d > 0.6) return d; return min(smax(d, -inHill(u, y, v), 0.1), frame(u, y, v), bench(u, y, v)); },
  hollow: (x, z) => { const u = x - HILL.x, v = z - HILL.z; let c = 9; for (const y of [6.4, 7.4, 9, 11, 12.6]) c = min(c, inHill(u, y, v)); return c < 1.35; },
  mat: (x, y, z, _nx, ny) => { const u = x - HILL.x, v = z - HILL.z, t = hillTop(x, z); if (parapet(u, y, v, t) < 0.06 || (y > HILL.floor + 0.12 && frame(u, y, v) < 0.06) || bench(u, y, v) < 0.05) return 'clay'; if (ny > 0.3 && inBreach(u, y + 0.3, v) < 0.1) { const [r] = slide(u, v); if (r > 3.6 && r < 14) return 'clayrubble'; } if (ny > 0.62 && y > t - 0.35) return 'hillclay'; return ny > (y < HILL.floor + 0.12 ? 0.3 : 0.7) ? 'earthfloor' : 'clay'; },
  paint: (x, y, z) => white(x - HILL.x, y, z - HILL.z),
};

// ------------------------------------------------------------------ The Ksar: vaulted store cells round a yard, up to three floors
export const KSAR = { x: 0, z: 0, hx: 17, hz: 12.5, yx: 10.5, yz: 6, floor: 13.25, storey: 2.75, back: 1.25 } as const;
const K = KSAR, F = [K.floor, K.floor + K.storey, K.floor + 2 * K.storey, K.floor + 3 * K.storey] as const, PITCH = 2.9;
/** Cells along the long sides: number of the cell from -5 to 5. */ const cellAt = (x: number) => max(-5, min(5, Math.round(x / PITCH))) * PITCH;
/** Ways up in the yard: along the northern front at its western end, along the southern front from the middle to the west; and one flight cut into the first floor of the northern side. */
export const RAMPS = [{ x0: -9.9, x1: -4.9, z: -5.2, y0: F[0], y1: F[1], land: 0.95 }, { x0: -3.65, x1: -8.65, z: 5.2, y0: F[0], y1: F[1], land: 1.7 }, { x0: 10.0, x1: 5.0, z: -7.95, y0: F[1], y1: F[2], land: 0 }] as const;
const rampY = (r: (typeof RAMPS)[number], x: number) => { const t = (x - r.x0) / (r.x1 - r.x0), L = abs(r.x1 - r.x0), y = clamp01(t) * (r.y1 - r.y0), rise = 0.275, k = floor(y / rise), q = y / rise - k; void L; return r.y0 + lerp(y, (k + smoothstep(0.3, 1, q)) * rise, 0.5); };
/** The heap of rubble where the south-eastern corner has fallen, up to the roof, and the one in the breach. */
const heap = (x: number, z: number) => { const so = (t: number) => 0.5 * (t + hypot(t, 1.7)); /* no sharp ridges: stones roll */ const a = -smax(-(F[2] + 0.30 - 0.16 * max(0, 9.2 - x)), -(F[2] + 1.0 - 0.50 * so(x - 8.2) - 0.42 * so(7.8 - z) - 0.80 * so(z - 9.0) - 0.35 * max(0, z - 12.3) + 0.30 * noise(x / 3.4, z / 3.4, 310) * smoothstep(8.5, 11, x)), 0.5) - 0.95 * max(0, 9.2 - x) * smoothstep(12.1, 13.0, z) /* outside the wall it runs out before the ground falls away */ - 0.74 * max(0, 8.6 - x) * (1 - smoothstep(3.6, 7.4, z)) /* it has slid out into the yard */ + 0.08 * noise(x / 1.3, z / 1.3, 311), b = K.floor + 1.15 - 0.40 * max(0, abs(x - 14.2) - 2) - 0.30 * abs(z - 0.4) + 0.14 * noise(x / 1.2, z / 1.2, 312); return max(a, b); };
const cellHole = (s: number, y: number, dep: number, len: number) => max(vault(s, y, 1.17, 1.13), abs(dep - len / 2) - len / 2, -y);
const ksar_ = (x: number, y: number, z: number) => {
  const ax = abs(x), az = abs(z), north = z < 0, wob = 0.05 * noise(x / 1.5 + z / 1.7, y / 1.4, 313) + 0.03 * noise(x / 0.6, y / 0.6 + z / 0.6, 314);
  if (y > F[3] + 1.6 || ax > K.hx + 4.5 || az > K.hz + 4.5) return 1;
  const lean = 0.035 * (y - K.floor), long = az > K.yz - 0.01 || az - K.yz > ax - K.yx, k = max(0, min(2, floor((y - K.floor) / K.storey))) , Y = y - F[k as 0 | 1 | 2];
  // ---- the mass: a ring round the yard, the northern side one storey higher, each storey a step back
  const out = max(ax - K.hx + lean, az - K.hz + lean), hump = 0.32 * sqrt(max(0, 1 - ((x - cellAt(x)) / 1.45) ** 2)), roofN = F[3] - 0.15 + hump, roofS = F[2] + 0.03 * noise(x, z, 315), backN = K.yz + K.back * k, front = K.yz + (north ? K.back * k : 0);
  let mass: number; { const n = max(-z - K.hz + lean, -(-z - backN), ax - K.hx + lean, y - roofN), ring = max(out, -max(ax - K.yx, north ? -9 : az - K.yz), y - roofS); /* the northern side stands by itself */ mass = min(n, ring); /* breastwork round the outside of the roofs, with gaps */ const gap = 0.5 + 0.5 * noise(x / 2.3, z / 2.3, 316), high = F[2] + 0.35 + 0.72 * smoothstep(0.28, 0.42, gap), par = max(out, -(out + 0.42), y - high, north ? -(ax - K.yx) : -1); mass = min(mass, par); }
  void front; if (mass > 1.2) mass = min(mass, 1.2);
  // ---- hollows
  let c = 9;
  if (long && y > K.floor - 0.4 && (north || k < 2)) { const s = x - cellAt(x), n = Math.round(cellAt(x) / PITCH), stair = north && k === 1 && x > 4.4 && x < 10.4, face = north ? backN : K.yz, inner = stair ? 9.35 : face + 0.42, len = K.hz - 0.72 - inner, dep = az - inner; if (ax < 5.5 * PITCH) { c = min(c, cellHole(s, Y, dep, len)); /* door to the yard or the ledge */ if (!stair) c = min(c, max(vault(s, Y, 0.62, 1.36), abs(az - face - 0.2) - 0.7, -Y)); /* holes in the walls between them: along the southern side one can walk through the whole row, on the northern side they go in pairs; the last one at each end has no door to the yard and is entered from its neighbour */ for (const e of [-1, 1]) { const m = n + e / 2; if (abs(m) > 4.6 || !(!north || (n + 40) % 2 === (e > 0 ? 1 : 0) || abs(m) === 4.5 || m === -3.5 || (m === -1.5 && k === 0) /* their doors lie behind the stairs */)) continue; /* behind the stairs the cells are shallower */ const mid = north && k === 1 && (m === 1.5 || m === 3.5) ? (9.35 + K.hz - 0.72) / 2 : inner + len * 0.5; c = min(c, max(vault(az - mid, Y, 0.62, 1.36), abs(x - m * PITCH) - 0.6, -Y)); } if (stair) { const w = x - PITCH * 2.5; c = min(c, max(vault(az - inner - len * 0.5, Y, 0.62, 1.36), abs(w) - 0.6, -Y)); } /* slit to the outside, wider towards the inside */ const d = K.hz - az; c = min(c, block(s, Y - 1.47, d - 0.4, 0.17 + 0.16 * clamp01(d / 0.8), 0.23 + 0.10 * clamp01(d / 0.8), 0.75)); } }
  if (!long || ax > K.yx) { /* the short sides: a gate in the west, a guard room on each side of it */ if (x < 0) { c = min(c, max(vault(z, y - K.floor, 1.75, 1.75), abs(ax - 13.75) - 4.4, K.floor - y)); if (k === 0 && az < K.yz) { c = min(c, max(vault(az - 4.0, Y, 1.15, 1.13), abs(ax - 13.75) - 2.4, -Y)); c = min(c, max(vault(ax - 13.75, Y, 0.62, 1.36), abs(az - 2.4) - 0.9, -Y)); c = min(c, block(az - 4.0, Y - 1.47, ax - 16.6, 0.24, 0.3, 0.8)); } } else { /* the breach */ const w = 1.9 + 0.42 * max(0, y - K.floor - 0.8) + 0.4 * noise(x / 1.4, y / 1.1, 317); c = min(c, max(abs(z - 0.4) - w, abs(ax - 13.75) - 5)); } }
  { const r = RAMPS[2]; if (north) c = min(c, max(abs(z - r.z) - 0.72, abs(x - 7.55) - 2.85, (rampY(r, x) - y) * 0.86, y - F[2] - 3)); }
  let d = smax(mass, -c + wob * 0.6, 0.07) + wob * 0.4;
  for (const r of [RAMPS[0], RAMPS[1]]) { const end = r.x1 + Math.sign(r.x1 - r.x0) * r.land /* a landing at the top */, lo = min(r.x0, end), hi = max(r.x0, end); d = min(d, max(abs(z - r.z) - 0.85, abs(x - (lo + hi) / 2) - (hi - lo) / 2, (y - rampY(r, x)) * 0.86)); }
  // ---- the fallen corner
  { const cut = max(-(x - 6.2) + 0.6 * noise(z / 1.7, y / 1.7, 318), -(z - 4.6) + 0.5 * noise(x / 1.5, y / 1.5, 319)); d = smax(d, -max(cut, (heap(x, z) - y) * 0.85), 0.15); if (x > 1.2) d = min(d, max((y - heap(x, z)) * 0.80, -x + 1.6 + 3.6 * smoothstep(5.0, 6.6, z) + (y - F[0]) * 0.1, z < 4.4 && x > 20.2 ? 1 : -1)); }
  return min(d, (y - K.floor - 0.02 * noise(x / 2, z / 2, 320)) * 1.0 + max(0, max(ax - K.hx - 1.5, az - K.hz - 1.5)) * 0.4);
};
export const ksar: Clay = {
  key: 'ksar', dark: [0.45, 0.46], lo: [-21.4, 12.4, -16.6], hi: [22.6, 23.2, 16.6], step: 0.15, tris: 26000, f: ksar_, hollow: (x, z) => abs(x) < 24 && abs(z) < 18 && max(abs(x) - K.hx - 1.5, abs(z) - K.hz - 1.5) < 1,
  mat: (x, y, z, _nx, ny) => { if (y < heap(x, z) + (y > F[2] - 0.35 ? 0.07 : 0.12) && x > (z < 6 ? 1.6 : y > F[2] - 0.35 ? 5.7 : 5) && y > K.floor + 0.08) return ny > 0.45 ? 'clayrubble' : 'ksarclay'; /* bricks lie all about the foot of it */ if (ny > 0.6 && ((x > K.hx - 0.4 && z > -7) || (z > K.hz - 0.4 && x > 1)) && y < K.floor + 1.2) return 'clayrubble'; const inside = max(abs(x) - K.hx + 0.5, abs(z) - K.hz + 0.5) < 0 && (abs(z) > K.yz + 0.35 || abs(x) > K.yx + 0.35); return ny > 0.75 ? 'earthfloor' : inside && y < F[3] - 0.45 ? 'clayroom' : 'ksarclay'; },
};

// ------------------------------------------------------------------ The Watchtower on the ridge: a square tower of the Roman frontier, half fallen, in a yard of dry walls
export const TOWER = { x: 16, z: -77.5, dx: 0.982, dz: -0.189, foot: 19.2, half: 4.6, up: 3.9 } as const;
/** From the middle of the tower: along its front (u, to the east) and out of its front door (v, to the south); and back. */
export const inTower = (x: number, z: number): [number, number] => { const a = x - TOWER.x, b = z - TOWER.z; return [a * TOWER.dx + b * TOWER.dz, -a * TOWER.dz + b * TOWER.dx]; };
export const atTower = (u: number, v: number): [number, number] => [TOWER.x + u * TOWER.dx - v * TOWER.dz, TOWER.z + u * TOWER.dz + v * TOWER.dx];
/** The wall round the yard: middle, half sizes, how round the corners are. */
export const YARD = { u: 0, v: 3.4, a: 13, b: 12.2, r: 4 } as const;
/** Openings in it: a point in the gap and its half width. */
export const GAPS = [[-0.6, 15.6, 1.5], [-13, 5.4, 1.4], [13, 1.2, 1.5], [3.4, -8.8, 1.3], [11.8, 14.4, 1.4], [-11.8, -7.6, 1.4]] as const;
/** The stair on the western side: from the front to the back, up to the floor that is left. */
const FLIGHT = { v0: 5.6, v1: -1.3, land: -3.0, u0: -6.15, u1: -4.35 } as const;
const flightY = (v: number) => { const L = FLIGHT.v0 - FLIGHT.v1, t = clamp01((FLIGHT.v0 - v) / L), y = t * TOWER.up, rise = 0.26, k = floor(y / rise), q = y / rise - k; return lerp(y, (k + smoothstep(0.35, 1, q)) * rise, 0.55); };
/** What came down at the south-eastern corner lies there as a slope of stones. */
const scree = (u: number, v: number) => { const d = (u + v) * 0.7071 - 5.3, s = max(0, abs(u - v) * 0.7071 - 0.9), out = 0.5 * (d + hypot(d, 0.9)); return min(TOWER.up + 0.08, TOWER.up + 0.45 - hypot(0.535 * out, 0.84 * s) + 0.34 * noise(u / 1.9, v / 1.9, 351) * smoothstep(0, 1.6, d)) + 0.17 * noise(u / 0.75, v / 0.75, 352) * smoothstep(-0.6, 0.4, d); };
/** How high the wall still stands, going round it: the western side from -1 (front) to 1 (back), the northern one from there to 3, the eastern one to 5, the front to 7. */
const CROWN: readonly (readonly [number, number])[] = [[-1.0, 4.75], [-0.62, 4.85], [-0.48, 6.2], [-0.05, 7.0], [0.5, 7.0], [1.0, 9.4], [1.35, 8.9], [1.6, 7.1], [2.5, 6.7], [2.9, 7.7], [3.25, 7.2], [3.45, 5.0], [4.3, 4.85], [4.55, 5.6], [4.8, 4.0], [5.0, 3.2], [5.3, 3.4], [5.62, 5.3], [5.8, 4.85], [7.0, 4.75]];
const ringAt = (u: number, v: number) => { const h = TOWER.half; return -u >= abs(v) ? -v / h : -v >= abs(u) ? 2 + u / h : u >= abs(v) ? 4 + v / h : 6 - u / h; };
const crown = (u: number, v: number) => { const q = ringAt(u, v); let i = 0; while (i + 2 < CROWN.length && CROWN[i + 1][0] < q) i++; const [a, ya] = CROWN[i], [b, yb] = CROWN[i + 1], y = lerp(ya, yb, clamp01((q - a) / (b - a))) + 0.35 * noise(u / 1.1, v / 1.1, 353), k = floor(y / 0.42), f = y / 0.42 - k; return lerp(y, (k + smoothstep(0.35, 0.65, f)) * 0.42, 0.85); };
const yardEdge = (u: number, v: number) => { const a = abs(u - YARD.u) - YARD.a + YARD.r, b = abs(v - YARD.v) - YARD.b + YARD.r; return (a > 0 && b > 0 ? hypot(a, b) : max(a, b)) - YARD.r + 0.35 * noise(u / 5, v / 5, 354); };
const tower_ = (x: number, y: number, z: number) => {
  const [u, v] = inTower(x, z), Y = y - TOWER.foot, T = TOWER, m = max(abs(u), abs(v)); if (Y > 10.4) return Y - 9.9; const wob = 0.035 * noise(u / 0.55 + v / 0.7, Y / 0.5, 355) + 0.05 * noise(u / 1.7, v / 1.7 + Y / 1.9, 356); let d = 9;
  if (m < T.half + 2.6) {
    const out = m - T.half + 0.03 * Y, top = crown(u, v), wall = max(out, -(out + (Y > 6.6 ? 0.72 : 1.0)), Y - top), body = max(out, Y - T.up - 0.03 * noise(u, v, 357)); d = min(wall, body);
    let c = 9; for (const q of [-1.85, 1.85]) c = min(c, max(vault(u - q, Y, 1.5, 1.85), abs(v) - 3.4)); for (const q of [-1.7, 1.7]) c = min(c, max(vault(v - q, Y, 0.85, 1.45), abs(u) - 0.8));
    /* front door in the western room, back door in the eastern one, slits */ c = min(c, max(vault(u + 1.85, Y, 0.78, 1.5), abs(v - 4.5) - 1.6), max(vault(u - 1.85, Y, 0.78, 1.5), abs(v + 4.5) - 1.6)); { const e = T.half - m; c = min(c, max(block(v + 1.0, Y - 1.62, u - 4.2, 0.13 + 0.15 * clamp01(e), 0.30 + 0.1 * clamp01(e), 1.1)), max(block(u + 1.85, Y - 1.62, v + 4.2, 0.13 + 0.15 * clamp01(e), 0.30 + 0.1 * clamp01(e), 1.1))); }
    /* above: the door at the head of the stair, windows to the north and the west */ c = min(c, max(vault(v + 2.15, Y - T.up, 0.72, 1.42), abs(u + 4.4) - 1.6, T.up - Y)); for (const q of [-1.7, 1.5]) c = min(c, max(vault(u - q, Y - T.up - 0.98, 0.5, 0.72), abs(v + 4.4) - 1.6, T.up + 0.98 - Y)); c = min(c, max(vault(v - 1.3, Y - T.up - 0.98, 0.42, 0.62), abs(u + 4.4) - 1.6, T.up + 0.98 - Y));
    c = max(c, -Y); d = smax(d, -c, 0.04);
    { const w = max(abs(u - (FLIGHT.u0 + FLIGHT.u1) / 2) - (FLIGHT.u1 - FLIGHT.u0) / 2, FLIGHT.land - v, v - FLIGHT.v0, (Y - flightY(v)) * 0.87); d = min(d, w); /* a little arch under its head, and a kerb along it */ d = max(d, -max(vault(v + 1.0, Y, 1.05, 1.0), u + 5.05, -7 - u)); d = min(d, max(abs(u - FLIGHT.u0 - 0.13) - 0.14, FLIGHT.land - v, v - 3.9, Y - flightY(v) - 0.34 - 0.1 * noise(v / 0.8, 3, 358), -(Y - flightY(v) + 0.4))); }
    d += wob * 0.7;
  }
  if (u > -1 && v > -1) { const h = (Y - scree(u, v)) * 0.80; d = min(d, m < T.half - 0.1 ? max(h, 3.3 - u, 3.3 - v) : max(h, m - 14)); }
  { const e = yardEdge(u, v); if (abs(e) < 1.5) { let high = 1.18 + 0.75 * noise(u / 3.1, v / 3.1, 359) + 0.12 * noise(u / 0.7, v / 0.7, 360); const cu = abs(u) - 8.4, cv = abs(v - YARD.v) - 7.8; high = max(0.55, high) + 0.55 * smoothstep(0, 2.4, min(cu, cv) + 1.2); for (const [a, b, w] of GAPS) high -= 3 * smoothstep(w + 0.7, w, hypot(u - a, v - b)); const k = floor(high / 0.19), f = high / 0.19 - k; high = lerp(high, (k + smoothstep(0.3, 0.7, f)) * 0.19, 0.7); d = min(d, max(abs(e) - 0.34 + 0.06 * Y, (Y - high) * 0.9) + wob * 1.3); } }
  return d;
};
export const tower: Clay = {
  key: 'tower', dark: [0.42, 0.42], lo: [-1.4, 16.9, -92], hi: [34.6, 29.6, -57], step: 0.17, tris: 15000, f: (x, y, z) => { const [u, v] = inTower(x, z), Y = y - TOWER.foot, in_ = max(abs(u), abs(v)) - TOWER.half; return min(tower_(x, y, z), max(Y - 0.03, in_ - 0.3)); },
  hollow: (x, z) => { const [u, v] = inTower(x, z); return max(abs(u), abs(v)) < TOWER.half + 0.1; },
  mat: (x, y, z, _nx, ny) => { const [u, v] = inTower(x, z), Y = y - TOWER.foot, m = max(abs(u), abs(v)); if (Y > 0.06 && Y < scree(u, v) + 0.09 && u + v > (m < TOWER.half - 0.1 ? 6.6 : 3) && ny > 0.1) return 'clayrubble'; if (Y < 0.1 && ny > 0.7) return 'earthfloor'; if (Y > TOWER.up - 0.15 && Y < TOWER.up + 0.15 && ny > 0.7 && m < TOWER.half) return 'earthfloor'; if (m > TOWER.half + 0.35 && !(u < -4 && u > -6.4 && v > -3.3 && v < 5.9)) return 'drystone'; return Y < 2.6 || (m < TOWER.half - 0.9 && Y < TOWER.up - 0.2) ? 'ashlar' : 'drystone'; },
};

// ------------------------------------------------------------------ The cistern under the Roman town
export const FORUM = { x0: 62.5, x1: 104, z0: -17, z1: 9, y: 8 } as const;
export const CISTERN = { x0: 64, x1: 84, z0: -15, z1: -3, floor: 2.6, spring: 4.95, bay: 4, water: 2.86 } as const;
/** Round holes in the vault: light, and a way down for the brave. */ export const WELLS = [[70, -9], [78, -9]] as const;
/** The old water channel: from the hall to the tank ditch, under a low bank. */
export const CHANNEL: Hollow = { ax: 65, az: -9, bx: 43.5, bz: -21.5, half: 0.92, spring: 1.4, y: CISTERN.floor };
/** The stair down from the square. */ export const DOWN = { x0: 83.4, x1: 92.4, z: -9, half: 1.6 } as const;
const C = CISTERN, downY = (x: number) => { const t = clamp01((x - DOWN.x0 - 0.5) / (DOWN.x1 - DOWN.x0 - 0.5)), y = t * (FORUM.y - C.floor), rise = 0.27, k = floor(y / rise), q = y / rise - k; return C.floor + lerp(y, (k + smoothstep(0.3, 1, q)) * rise, 0.55); };
/** The bank over the channel: how high the ground stands here. */
const bank = (x: number, z: number) => { const dx = CHANNEL.bx - CHANNEL.ax, dz = CHANNEL.bz - CHANNEL.az, L = hypot(dx, dz), u = ((x - CHANNEL.ax) * dx + (z - CHANNEL.az) * dz) / L, s = abs((x - CHANNEL.ax) * dz - (z - CHANNEL.az) * dx) / L; return PLAIN + 0.75 - 0.62 * max(0, s - 1.9 + 0.3 * noise(x / 2, z / 2, 341)) - 5 * max(0, u - L + 3.1) + 0.08 * noise(x / 1.1, z / 1.1, 342); };
const inCistern = (x: number, y: number, z: number) => {
  const mx = (x - C.x0) / C.bay, mz = (z - C.z0) / C.bay, a = (mx - floor(mx)) * C.bay - 2, b = (mz - floor(mz)) * C.bay - 2, h = (q: number) => sqrt(max(0, 4 - q * q)) * 0.74, hall = max(abs(x - (C.x0 + C.x1) / 2) - (C.x1 - C.x0) / 2, abs(z - (C.z0 + C.z1) / 2) - (C.z1 - C.z0) / 2, (y - C.spring - max(h(a), h(b))) * 0.75);
  const px = abs(x - C.x0 - Math.round((x - C.x0) / C.bay) * C.bay), pz = abs(z - C.z0 - Math.round((z - C.z0) / C.bay) * C.bay), post = max(px, pz) - 0.4 - 0.14 * smoothstep(C.spring - 0.35, C.spring - 0.2, y) - 0.12 * smoothstep(C.floor + 0.55, C.floor + 0.4, y);
  let c = max(hall, -post); for (const [wx, wz] of WELLS) c = min(c, max(hypot(x - wx, z - wz) - 0.75, C.spring - y)); c = min(c, hollow(CHANNEL, x, y, z)); { const f = downY(x); c = min(c, max(vault(z - DOWN.z, y - f, DOWN.half, 1.5), abs(x - (DOWN.x0 + DOWN.x1) / 2) - (DOWN.x1 - DOWN.x0) / 2, (f - y) * 0.86)); /* where the roof would get thin the stair is open to the sky */ c = min(c, max(abs(z - DOWN.z) - DOWN.half, abs(x - 89.9) - 2.9, (f - y) * 0.86)); }
  return max(c, C.floor - y);
};
const cistern_ = (x: number, y: number, z: number) => { const slab = max(FORUM.x0 - x, x - FORUM.x1 - 0.2, FORUM.z0 - z, z - FORUM.z1 - 0.2, y - FORUM.y - 0.03), m = min(slab, (y - bank(x, z)) * 0.8 + max(0, x - 64) * 0.7, max(y - C.floor, inCistern(x, C.floor + 0.9, z) - 1.6)); return smax(m, -inCistern(x, y, z), 0.05); };
export const cistern: Clay = {
  key: 'cistern', dark: [0.40, 0.40], lo: [42, 1.8, -27], hi: [105, 9, 10], step: 0.16, tris: 14000, f: cistern_, hollow: (x, z) => { let c = 9; for (const y of [2.9, 4, 5, 6.2, 7.4]) c = min(c, inCistern(x, y, z)); return c < 1.4; },
  mat: (x, y, z, _nx, ny) => (y > FORUM.y - 0.12 && ny > 0.7 ? 'forum' : ny > 0.75 && x > DOWN.x0 && y > C.floor + 0.1 ? 'ashlar' : inCistern(x, y, z) < 0.15 ? 'romanvault' : x < 62 ? 'hillclay' : 'ashlar'),
  /* plastered as high as the water once stood */ paint: (_x, y) => y - C.spring + 0.2,
};
export const CLAYS: readonly Clay[] = [pits, ksar, tower, cistern];
