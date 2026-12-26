import { clamp01, lerp, smoothstep } from '../core/math';
import { noise } from './Land';
import { block, hollow, smax, smin, vault, type Clay, type Hollow } from './clay';
/** The four places of the desert map that are cut out of clay and rock: the houses dug into the hill, the ksar, the rock arch and the Roman cistern. All numbers in metres. */
const { hypot, abs, max, min, sin, cos, atan2, floor, sqrt, PI } = Math;
export const PLAIN = 6;

// ------------------------------------------------------------------ The Pit Houses: a bare hill with round courtyards in it
export const HILL = { x: -88, z: 0, rx: 31, rz: 28, top: 13.1, floor: 6.05 } as const;
/** Courtyards: x, z from the middle of the hill, radius. */
export const PITS = [{ x: 0, z: 1, r: 5.8 }, { x: -13, z: -8.5, r: 4.7 }, { x: 13.5, z: -9, r: 4.7 }, { x: 12, z: 11.5, r: 4.4 }] as const;
const way = (ax: number, az: number, bx: number, bz: number, half = 0.98, spring = 1.42): Hollow => ({ ax, az, bx, bz, half, spring, y: HILL.floor });
/** Dark passages: three from the foot of the hill, three between the courtyards. */
export const GALLERIES: readonly Hollow[] = [way(-34, -5.4, -13, -8.5), way(34, -7.6, 13.5, -9), way(13.4, 32, 12, 11.5), way(-13, -8.5, 0, 1), way(13.5, -9, 0, 1), way(12, 11.5, 0, 1)];
/** A room off a courtyard: which one, the direction it lies in (degrees, 0 = east, 90 = south), how long and wide. */
export const ROOMS = [[0, 96, 4.6, 1.55], [0, -92, 4.4, 1.5], [0, 162, 5, 1.6], [1, -88, 4, 1.5], [1, 88, 4.2, 1.4], [2, -80, 4, 1.5], [2, 60, 3.6, 1.3], [3, -8, 4.4, 1.5]] as const;
const DOORS: Hollow[] = [], CELLS: Hollow[] = []; for (const [p, a, L, w] of ROOMS) { const { x, z, r } = PITS[p], c = cos((a * PI) / 180), s = sin((a * PI) / 180); DOORS.push(way(x + c * (r - 0.8), z + s * (r - 0.8), x + c * (r + 1.4), z + s * (r + 1.4), 0.68, 1.42)); CELLS.push(way(x + c * (r + 0.95), z + s * (r + 0.95), x + c * (r + 0.95 + L), z + s * (r + 0.95 + L), w, 1.3)); }
/** The stair in the wall of the big courtyard: from this angle round to that one, up to the top of the hill. */
export const STEPS = { a0: -23, a1: 86, r0: 5.6, r1: 7.05 } as const;
export const hillTop = (x: number, z: number) => { const u = x - HILL.x, v = z - HILL.z, a = atan2(v / HILL.rz, u / HILL.rx), s = ((abs(u) / HILL.rx) ** 2.6 + (abs(v) / HILL.rz) ** 2.6) ** (1 / 2.6) * (1 + 0.05 * sin(a * 3 + 1) + 0.035 * noise(x / 9, z / 9, 301)); return PLAIN - 0.9 + (HILL.top - PLAIN + 0.9) * (1 - smoothstep(0.6, 1.04, s)) + 0.22 * noise(x / 6, z / 6, 302) + 0.1 * noise(x / 2.2, z / 2.2, 303); };
const climb = (deg: number) => { const L = ((STEPS.a1 - STEPS.a0) * PI * 6.3) / 180, u = ((deg - STEPS.a0) * PI * 6.3) / 180, up = (HILL.top - HILL.floor) / L, rise = 0.27, y = clamp01(u / L) * L * up, k = floor(y / rise), t = y / rise - k; return HILL.floor + lerp(y, (k + smoothstep(0.35, 1, t)) * rise, 0.6); };
const inHill = (u: number, y: number, v: number) => {
  let c = 9; const wob = 0.09 * noise(u / 1.6, v / 1.6 + y / 2.1, 304) + 0.05 * noise(u / 0.7 + y, v / 0.7, 305);
  for (const p of PITS) c = min(c, hypot(u - p.x, v - p.z) - p.r - 0.035 * (y - HILL.floor) + wob);
  for (const g of GALLERIES) c = smin(c, hollow(g, u, y, v) + wob * 0.7, 0.22); for (const g of DOORS) c = smin(c, hollow(g, u, y, v), 0.12); for (const g of CELLS) c = smin(c, hollow(g, u, y, v) + wob * 0.5, 0.1);
  { const p = PITS[0], r = hypot(u - p.x, v - p.z), a = (atan2(v - p.z, u - p.x) * 180) / PI; if (r > 4.5 && r < 9) { const d = max(abs(r - (STEPS.r0 + STEPS.r1) / 2) - (STEPS.r1 - STEPS.r0) / 2, ((abs(a - (STEPS.a0 + STEPS.a1) / 2) - (STEPS.a1 - STEPS.a0) / 2) * PI * 6.3) / 180, (climb(a) - y) * 0.84); c = min(c, d); } }
  return max(c, HILL.floor - y);
};
/** Whitewashed gates where the three passages leave the hill, so that one sees from the camp where the way in is: middle, and the direction that leads in. */
export const MOUTHS = GALLERIES.slice(0, 3).map((g) => { const L = hypot(g.bx - g.ax, g.bz - g.az), c = (g.bx - g.ax) / L, s = (g.bz - g.az) / L; let u = 0; while (u < L && hillTop(HILL.x + g.ax + c * u, HILL.z + g.az + s * u) < HILL.floor + 0.8) u += 0.1; return { x: g.ax + c * u, z: g.az + s * u, c, s }; });
const gate = (u: number, y: number, v: number) => { let d = 9; for (const m of MOUTHS) { const a = (u - m.x) * m.c + (v - m.z) * m.s, b = (u - m.x) * m.s - (v - m.z) * m.c, Y = y - HILL.floor, wob = 0.03 * noise(b / 0.8, Y / 0.8, 306); /* a front wall with rounded shoulders and a little step in the middle, behind it a vault that disappears in the slope, and a low cheek on each side of the way */
  d = min(d, block(a - 0.1, Y - 0.95, b, 0.36, 2.0, 1.95, 0.2) + wob, block(a - 0.1, Y - 1.2, b, 0.33, 2.12, 1.0, 0.18) + wob, max(vault(b, Y, 1.5, 1.42), abs(a - 3) - 2.9) + wob, block(a + 1.2, Y - 0.05 - 0.26 * a, abs(b) - 1.62, 1.35, 0.95, 0.27, 0.16) + wob); } return d; };
export const pits: Clay = {
  key: 'pits', dark: [0.52, 0.34], lo: [HILL.x - 35, 5.2, HILL.z - 32], hi: [HILL.x + 35, 14.6, HILL.z + 32], step: 0.17, tris: 22000,
  f: (x, y, z) => { const t = hillTop(x, z), u = x - HILL.x, v = z - HILL.z, d = min((y - t) * 0.72, gate(u, y, v)); if (d > 0.6) return d; return smax(d, -inHill(u, y, v), 0.16); },
  hollow: (x, z) => { const u = x - HILL.x, v = z - HILL.z; let c = 9; for (const y of [6.4, 7.4, 9, 11, 12.6]) c = min(c, inHill(u, y, v)); return c < 1.35; },
  mat: (x, y, z, _nx, ny) => { if (y > HILL.floor + 0.12 && gate(x - HILL.x, y, z - HILL.z) < 0.1 && y > hillTop(x, z) - 0.2) return 'clay'; if (ny > 0.62 && y > hillTop(x, z) - 0.35) return 'hillclay'; return ny > (y < HILL.floor + 0.12 ? 0.3 : 0.7) ? 'earthfloor' : 'clay'; },
  /* the rooms are white inside, and so is a band round every door */ paint: (x, y, z) => { const u = x - HILL.x, v = z - HILL.z; let d = 9; for (const g of [...DOORS, ...CELLS]) d = min(d, hollow(g, u, y, v) - 0.14); for (const g of DOORS) d = min(d, hollow({ ...g, half: 1.05, spring: 1.62 }, u, y, v) - 0.05); return min(d, gate(u, y, v) - 0.12); },
};

// ------------------------------------------------------------------ The Ksar: vaulted store cells round a yard, up to three floors
export const KSAR = { x: 0, z: 0, hx: 17, hz: 12.5, yx: 10.5, yz: 6, floor: 13.25, storey: 2.75, back: 1.25 } as const;
const K = KSAR, F = [K.floor, K.floor + K.storey, K.floor + 2 * K.storey, K.floor + 3 * K.storey] as const, PITCH = 2.9;
/** Cells along the long sides: number of the cell from -5 to 5. */ const cellAt = (x: number) => max(-5, min(5, Math.round(x / PITCH))) * PITCH;
/** Ways up in the yard: along the northern front at its western end, along the southern front from the middle to the west; and one flight cut into the first floor of the northern side. */
export const RAMPS = [{ x0: -9.9, x1: -4.9, z: -5.2, y0: F[0], y1: F[1], land: 0.95 }, { x0: -2.6, x1: -7.6, z: 5.2, y0: F[0], y1: F[1], land: 1.75 }, { x0: 10.0, x1: 5.0, z: -7.95, y0: F[1], y1: F[2], land: 0 }] as const;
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

// ------------------------------------------------------------------ The Arch on the ridge
export const ARCH = { x: 16, z: -74, dx: 0.982, dz: -0.189, foot: 17, half: 4.7, high: 6.7 } as const;
export const alongArch = (x: number, z: number): [number, number] => { const a = x - ARCH.x, b = z - ARCH.z; return [a * ARCH.dx + b * ARCH.dz, -a * ARCH.dz + b * ARCH.dx]; };
const arch_ = (x: number, y: number, z: number) => {
  const [u, v] = alongArch(x, z), Y = y - ARCH.foot, wild = 0.42 * noise(x / 3.1, z / 3.1 + y / 2.7, 331) + 0.2 * noise(x / 1.2 + y / 1.5, z / 1.2, 332) + 0.09 * noise(x / 0.5, z / 0.5 + y / 0.6, 333), layer = 0.30 * noise(Y * 1.15 + 0.12 * u, 3.3, 334) + 0.14 * noise(Y * 3.1 + 0.2 * u, 7.1, 335);
  const top = 9.5 * (1 - (u / 19.5) ** 2) + 0.22 * noise(u / 2.4, v / 2.4, 336), wide = 1.75 + 0.15 * max(0, top - Y) + 0.55 * smoothstep(5, 9, abs(u)) + layer, hole = (hypot(u / (ARCH.half + 0.35 * noise(Y / 2, 1, 337)), max(0, Y + 0.4) / (ARCH.high + 0.4)) - 1) * 4.2;
  return smax(smax((Y - top) * 0.8, abs(v) - wide + wild * 0.8, 0.45), -hole - wild * 0.5, 0.4) + 0.0 * wild;
};
export const arch: Clay = { key: 'arch', lo: [-3.4, 15.2, -83], hi: [35.4, 27.6, -65], step: 0.2, tris: 7000, f: arch_, mat: () => 'desertrock' };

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
export const CLAYS: readonly Clay[] = [pits, ksar, arch, cistern];
