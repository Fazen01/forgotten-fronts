import type { V3 } from '../core/math';
import { Rng } from '../core/Rng';
import { deckY, BARRIERS, FACE, LADDERS, BORE_Y, BREACH, FORT, NORTH, RAIL, SIDE_STAIR, TOP, TOWER, TUNNEL, YARD, beyond, fromTunnel, greatwall, inTunnel, way, inTower, fromTower, TOWER_Y, TOWER_PASS, TOWER_STAIR, TOWER_HATCH } from './greatwall';
export { inTower, fromTower, TOWER_Y, TOWER_PASS, TOWER_STAIR, TOWER_HATCH } from './greatwall';
import type { P2 } from './shapes';
/** Everything solid of the Great Wall: the Wall with its battlements, the fortress on the pass with its yard and the tunnel below, and the towers. Convex blocks for bullets and boots; the towers and the fortress are drawn by their own models, the Wall by render/Bricks. North half and south half are the same, turned half round. */
export interface Solid { /** Corners, x y z. */ p: Float32Array; /** What it is, so that a model can take its place. */ of: 'wall' | 'fort' | 'tower'; /** A flight of stairs: walked on like a ramp, drawn with steps. */ stair?: boolean; /** A tooth of the battlements: first its four corners near the start, then those near the end. */ tooth?: boolean; /** Where along the Wall such a tooth begins and ends. */ along?: [number, number] }
/** Half the way on top, and to the outer face of the battlements. */ export const WAY = 2.3, OUT = FACE;
/** The face of the Wall leans in a little: how far out it stands so many metres below the top. */ export const batter = (down: number) => OUT + 0.075 * down;
/** Does the Wall stand here, seen along its line? */ export const stands = (s: number) => s < BREACH.s - BREACH.half || s > BREACH.s + BREACH.half;
/** How far the Wall is solid: past the edge of the map (at about 134). From there on it is only scenery, hollow and without a floor. */ const LAST = 138;
/** Gap in the battlements for the side stair, on the home side: two pieces of the Wall wide. With one, the bots could not find the way through. */ export const GATE_S = [SIDE_STAIR.s - 4.4, SIDE_STAIR.s - 1.3] as const;
const TS = TOWER.s, TH = TOWER.half;
/** Stretches of the Wall that stand: from the gate to the breach, on to the tower, and past it. */ export const RUNS: readonly (readonly [number, number])[] = [[-0.6, BREACH.s - BREACH.half], [BREACH.s + BREACH.half, TS - TH + 0.2], [TS + TH - 0.2, LAST]];
/** How many straight pieces a stretch is made of. */ export const pieces = (a: number, b: number) => Math.ceil((b - a) / 1.8);
/** Where the battlements are really open at the side stair: whole pieces of the Wall. */ export const OPEN_S: readonly [number, number] = (() => { const [a, b] = RUNS[1], n = pieces(a, b), k = (b - a) / n; let lo = 1e9, hi = -1e9; for (let i = 0; i < n; i++) { const c = a + (i + 0.5) * k; if (c > GATE_S[0] && c < GATE_S[1]) { lo = Math.min(lo, a + i * k); hi = Math.max(hi, a + (i + 1) * k); } } return [lo, hi]; })();
/** Height of the way as it is built: straight from joint to joint, while way() bends. */
export const level = (s: number) => { for (const [a, b] of RUNS) { if (s < a - 0.05 || s > b + 0.05) continue; const n = pieces(a, b), k = (b - a) / n, i = Math.min(n - 1, Math.max(0, Math.floor((s - a) / k))), t = (s - a) / k - i, y0 = way(a + i * k); return y0 + (way(a + (i + 1) * k) - y0) * t; } return way(s); };
/** The joints of the Wall between two places. */
export const joints = (s0: number, s1: number) => { const o: number[] = []; for (const [a, b] of RUNS) { const n = pieces(a, b), k = (b - a) / n; for (let i = 1; i < n; i++) { const s = a + i * k; if (s > s0 + 1e-3 && s < s1 - 1e-3) o.push(s); } } return o; };
/** The teeth of the battlements: 1.5 m of wall, 0.62 m of gap. Shells have knocked the heads off some, all of them beside the breach. high = top above the way. */
export interface Tooth { s: number; q: 1 | -1; high: number; whole: boolean; long: number }
export const TOOTH = 1.5, HEAD = 1.78, SILL = 0.95;
export const TEETH: Tooth[] = (() => { const o: Tooth[] = [], v = new Rng(1505); for (const [a, b] of RUNS) for (const q of [1, -1] as const) for (let s = a + 0.3; s + TOOTH < b - 0.2; s += 2.12) { const hit = v.next(), low = v.next(); if ((q > 0 && s + TOOTH > GATE_S[0] && s < Math.max(GATE_S[1], OPEN_S[1])) || LADDERS.some(([m, w]) => w === q && Math.abs(s + TOOTH / 2 - m) < 1)) continue; const near = Math.min(Math.abs(s - BREACH.s + BREACH.half + TOOTH), Math.abs(s - BREACH.s - BREACH.half)), whole = near > 2.6 && hit > (near < 7 ? 0.45 : 0.1); o.push({ s, q, high: whole ? HEAD : 1.08 + 0.4 * low, whole, long: TOOTH }); }
  /* what is left beside the tower gets a shorter tooth: a gap twice as wide as the others stood there */ { const [a, b] = RUNS[1], n = Math.floor((b - 0.2 - TOOTH - a - 0.3) / 2.12) + 1, s = a + 0.3 + n * 2.12, long = b - 0.15 - s; if (long > 0.5) for (const q of [1, -1] as const) o.push({ s, q, high: HEAD, whole: true, long }); } return o; })();
/** What fills the corners above a round arch, cut into convex pieces: across (from its middle) and up, four corners each. */
export const corners = (half: number, spring: number, crown: number, n = 4): P2[][] => { const o: P2[][] = []; for (const q of [1, -1]) for (let k = 0; k < n; k++) { const a = (k / n) * (Math.PI / 2), b = ((k + 1) / n) * (Math.PI / 2), p = (t: number, y: number): P2 => [q * t, y], ha = spring + (crown - spring) * Math.sin(a), hb = spring + (crown - spring) * Math.sin(b); const l = [p(half * Math.cos(a), ha), p(half * Math.cos(b), hb), p(half * Math.cos(b), crown + 0.01), p(half * Math.cos(a), crown + 0.01)]; o.push(k === n - 1 ? [l[0], l[1], l[3]] : l); } return o; };
/** Side stair: from the landing down along the Wall, uphill, until it meets the ground. Offsets from the middle of the Wall. */ export const STAIR_OFF = [OUT, OUT + 1.7] as const;
export const stairY = (s: number) => { const { land } = greatwall(), a = GATE_S[1], top = way(a), b = a + SIDE_STAIR.run, e = beyond(b, (STAIR_OFF[0] + STAIR_OFF[1]) / 2), foot = land.height(e.x, e.z); return top + ((foot - top) * Math.max(0, s - a)) / SIDE_STAIR.run; };

/** Convex piece of a plan, between two heights. */
const slab = (plan: readonly P2[], y0: number, y1: number | ((x: number, z: number) => number)): Float32Array => { const o: number[] = []; for (const [x, z] of plan) o.push(x, y0, z, x, typeof y1 === 'number' ? y1 : y1(x, z), z); return Float32Array.from(o); };
const rect = (x0: number, z0: number, x1: number, z1: number): P2[] => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
/** Keeps the part of a plan where a·x + b·z <= c. */
const cut = (p: readonly P2[], a: number, b: number, c: number): P2[] => { const o: P2[] = []; for (let i = 0; i < p.length; i++) { const u = p[i], v = p[(i + 1) % p.length], du = a * u[0] + b * u[1] - c, dv = a * v[0] + b * v[1] - c; if (du <= 0) o.push(u); if (du * dv < 0) { const t = du / (du - dv); o.push([u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t]); } } return o; };
/** Strip along the tunnel: from u0 to u1, from v0 to v1. */ const strip = (u0: number, u1: number, v0: number, v1: number): P2[] => [fromTunnel(u0, v0), fromTunnel(u1, v0), fromTunnel(u1, v1), fromTunnel(u0, v1)];
const inStrip = (p: readonly P2[], u0: number, u1: number, v0: number, v1: number) => { const { dx, dz } = TUNNEL; let q = cut(p, dx, dz, u1); q = cut(q, -dx, -dz, -u0); q = cut(q, -dz, dx, v1); return cut(q, dz, -dx, -v0); };

/** The shaft: a stair from the tunnel up into the yard, beside the flag. Seen along the tunnel: foot, head, from the lining to its outer wall, and where the hole in the yard begins. */
export const SHAFT = { u0: -13.5, foot: -11.7, head: 0.8, v0: 2.7, v1: 4.3, open: -8 } as const;
export const shaftY = (u: number) => (u <= SHAFT.foot ? RAIL : u >= SHAFT.head ? YARD : RAIL + ((YARD - RAIL) * (u - SHAFT.foot)) / (SHAFT.head - SHAFT.foot));
/** Stairs from the yard to the way round the top: along the north side and along the west side. From, to (the foot), and the line they lie on. */
export const YARD_STAIRS = { north: { top: -4.4, foot: -13, z0: -12.4, z1: -10.2, land: -2.6 }, west: { top: 2.2, foot: 10.8, x0: -16, x1: -13.8, land: 0.4 } } as const;
const YX = 16, YZ = 12.4, DEEP = 1; /** Half the tunnel, half its walls. */ export const BORE = 2.2; /** Gate passage. */ export const ARCH = { z0: -7, z1: -3, y: 14.2 } as const;

let made: Solid[] | null = null;
export function solids(): Solid[] {
  if (made) return made; const { land } = greatwall(), half: Solid[] = [], both: Solid[] = [], add = (of: Solid['of'], p: Float32Array, l = half, stair = false, tooth = false) => { if (p.length >= 18) l.push({ p, of, ...(stair ? { stair } : null), ...(tooth ? { tooth } : null) }); };
  // ---- the Wall between fortress, breach and tower, and a little beyond the tower
  const at = (s: number, off: number): P2 => { const m = beyond(s, off); return [m.x, m.z]; }, foot = (s: number) => { let y = 1e9; for (const o of [-3.4, 0, 3.4]) { const [x, z] = at(s, o); y = Math.min(y, land.height(x, z)); } return y - 0.9; };
  /** One piece between two places along the line and two offsets; top and bottom may slope. */
  const piece = (s0: number, s1: number, a: number, b: number, y0: (s: number) => number, y1: (s: number) => number, lean = 0) => { const o: number[] = []; for (const s of [s0, s1]) for (const [v, k] of [[a, -1], [b, 1]] as const) { const [x, z] = at(s, v), [u, w] = at(s, v + k * lean * (y1(s) - y0(s))); o.push(x, y1(s), z, u, y0(s), w); } return Float32Array.from(o); };
  for (const [a, b] of RUNS) { const n = pieces(a, b); for (let i = 0; i < n; i++) { const s0 = a + ((b - a) * i) / n - 0.02, s1 = a + ((b - a) * (i + 1)) / n + 0.02; add('wall', piece(s0, s1, -OUT, OUT, (s) => Math.min(foot(s0), foot(s1), way(s) - 1), way, 0.075)); for (const q of [1, -1]) { const c = (s0 + s1) / 2; if (q > 0 && c > GATE_S[0] && c < GATE_S[1]) continue; add('wall', piece(s0, s1, q > 0 ? WAY : -OUT, q > 0 ? OUT : -WAY, way, (s) => way(s) + 0.95)); } } }
  /* a tooth is straight and the Wall under it may bend: it goes down into the sill, so that no slit stays open */ for (const { s, q, high, long } of TEETH) { add('wall', piece(s, s + long, q > 0 ? WAY : -OUT, q > 0 ? OUT : -WAY, (t) => level(t) + 0.72, (t) => level(t) + high), half, false, true); half[half.length - 1].along = [s, s + long]; }
  // barriers across the stairs
  for (const [s, side] of BARRIERS) add('wall', piece(s - 0.25, s + 0.25, side > 0 ? -0.55 : -WAY, side > 0 ? WAY : 0.55, way, (t) => way(t) + 2));
  // the side stair
  add('wall', piece(GATE_S[0], GATE_S[1], STAIR_OFF[0] - 0.1, STAIR_OFF[1], (s) => foot(s) - 1, () => way(GATE_S[1]))); { const a = GATE_S[1], b = a + SIDE_STAIR.run, n = 4; for (let i = 0; i < n; i++) add('wall', piece(a + ((b - a) * i) / n, a + ((b - a) * (i + 1)) / n + 0.02, STAIR_OFF[0] - 0.1, STAIR_OFF[1], (s) => Math.min(foot(s), stairY(s)) - 1, stairY), half, true); }
  // ---- the fortress: western rampart with gate and tunnel mouth, northern rampart
  const W = rect(-FORT.x, -FORT.z, -YX, FORT.z), box = (x0: number, z0: number, x1: number, z1: number, y0: number, y1: number) => add('fort', slab(rect(x0, z0, x1, z1), y0, y1));
  box(-FORT.x, -FORT.z, -YX, ARCH.z0, DEEP, TOP); box(-FORT.x, ARCH.z0, -YX, ARCH.z1, DEEP, YARD); box(-FORT.x, ARCH.z0, -YX, ARCH.z1, ARCH.y, TOP); box(-FORT.x, ARCH.z1, -YX, FORT.z, BORE_Y, TOP); for (const [a, b] of [[-40, -BORE], [BORE, 40]]) add('fort', slab(inStrip(cut(W, 0, -1, -ARCH.z1), -60, 60, a, b), DEEP, BORE_Y + 0.02));
  box(-YX, -FORT.z, YX, -YZ, YARD - 2.4, TOP);
  /* the Wall leaves the fortress a little askew: this closes the wedge between them */ box(-11.76, -FORT.z - 0.16, -9, -FORT.z + 0.02, DEEP, TOP - 0.012); box(-11.78, -FORT.z - 0.16, -11.3, -FORT.z + 0.02, TOP - 0.02, TOP + 0.938);
  // battlements round the outside, a low wall on the inside
  const line = (x0: number, z0: number, x1: number, z1: number, out: boolean, gaps: [number, number][] = []) => { const L = Math.hypot(x1 - x0, z1 - z0), dx = (x1 - x0) / L, dz = (z1 - z0) / L, free = (t: number) => !gaps.some(([a, b]) => t > a && t < b), t0 = [0, ...gaps.map((g) => g[1])], t1 = [...gaps.map((g) => g[0]), L], w = 0.24, wall = (a: number, b: number, y0: number, y1: number, tooth = false) => { if (b - a < 0.1) return; const p: P2[] = [[a, -w], [b, -w], [b, w], [a, w]].map(([t, v]) => [x0 + dx * t - dz * v, z0 + dz * t + dx * v]); add('fort', slab(p, y0, y1), half, false, tooth); }; t0.forEach((a, i) => wall(a, t1[i], TOP, TOP + (out ? 0.95 : 0.7))); if (out) for (let t = 0.3; t + 1.5 < L; t += 2.12) if (free(t) && free(t + 1.5) && free(t + 0.75)) wall(t, t + 1.5, TOP + 0.9, TOP + HEAD, true); };
  const jx = NORTH[0].x + FORT.x; line(-FORT.x, -FORT.z + 0.24, FORT.x, -FORT.z + 0.24, true, [[jx - WAY, jx + WAY]]); line(-FORT.x + 0.24, -FORT.z + 0.48, -FORT.x + 0.24, FORT.z - 0.48, true);
  const n = YARD_STAIRS.north, w = YARD_STAIRS.west; /* the one along the yard's long side takes the corners, the other ends at it */ const K = YX + 0.44; line(-K, -YZ - 0.2, K, -YZ - 0.2, false, [[n.top + K, n.land + K]]); line(-YX - 0.2, -YZ + 0.04, -YX - 0.2, YZ - 0.04, false, [[w.land + YZ - 0.04, w.top + YZ - 0.04]]);
  // stairs in the yard
  box(n.top, n.z0, n.land, n.z1, YARD - 0.5, TOP); add('fort', slab(rect(n.foot, n.z0, n.top, n.z1), YARD - 0.6, (x) => YARD + ((TOP - YARD) * (x - n.foot)) / (n.top - n.foot)), half, true); box(w.x0, w.land, w.x1, w.top, YARD - 0.5, TOP); add('fort', slab(rect(w.x0, w.top, w.x1, w.foot), YARD - 0.6, (_x, z) => YARD + ((TOP - YARD) * (w.foot - z)) / (w.foot - w.top)), half, true);
  { /* side walls, so that nobody falls off or tries to climb on from the side */ const c = 0.26, up = 0.78, L = TOP + 0.7; add('fort', slab(rect(n.foot, n.z1, n.top, n.z1 + c), YARD - 0.6, (x) => YARD + up + ((L - YARD - up) * (x - n.foot)) / (n.top - n.foot))); box(n.top, n.z1, n.land + c, n.z1 + c, YARD - 0.5, L); box(n.land, n.z0, n.land + c, n.z1, YARD - 0.5, L); add('fort', slab(rect(w.x1, w.top, w.x1 + c, w.foot), YARD - 0.6, (_x, z) => YARD + up + ((L - YARD - up) * (w.foot - z)) / (w.foot - w.top))); box(w.x1, w.land - c, w.x1 + c, w.top, YARD - 0.5, L); box(w.x0, w.land - c, w.x1, w.land, YARD - 0.5, L); }
  // ---- the yard, with a hole for each shaft
  const yard = rect(-YX, -YZ, YX, YZ), floor = (u0: number, u1: number, v0: number, v1: number, l = both) => add('fort', slab(inStrip(yard, u0, u1, v0, v1), BORE_Y, YARD), l); floor(-60, 60, -SHAFT.v0, SHAFT.v0); floor(-60, SHAFT.open, SHAFT.v0, SHAFT.v1, half); floor(SHAFT.head, 60, SHAFT.v0, SHAFT.v1, half); floor(-60, 60, SHAFT.v1, 60, half);
  // ---- lining of the tunnel and the shaft (southern side; the northern one is the same turned round)
  const side = rect(-FORT.x, -30, FORT.x, 30), wall = (u0: number, u1: number, v0: number, v1: number, y0: number, y1: number | ((x: number, z: number) => number)) => add('fort', slab(inStrip(side, u0, u1, v0, v1), y0, y1)); const S = SHAFT; wall(-60, S.u0, BORE, S.v0, DEEP, BORE_Y + 0.01); wall(S.foot, 60, BORE, S.v0, DEEP, BORE_Y + 0.01); wall(S.u0, S.foot, BORE, S.v0, RAIL + 2.5, BORE_Y + 0.01); wall(S.u0 - 1, S.u0, S.v0, S.v1 + 1, DEEP, BORE_Y); wall(S.u0 - 1, S.head + 1, S.v1, S.v1 + 1, DEEP, BORE_Y + 0.01); wall(S.head, S.head + 1, S.v0, S.v1, DEEP, BORE_Y + 0.01);
  add('fort', slab(inStrip(side, S.foot, S.head, S.v0, S.v1), DEEP, (x, z) => shaftY(inTunnel(x, z)[0])), half, true);
  // round vaults: over the gate passage, and all along the tunnel from portal to portal
  for (const c of corners(2, ARCH.y - 2, ARCH.y)) add('fort', Float32Array.from([-FORT.x, -YX].flatMap((x) => c.flatMap(([t, y]) => [x, y, (ARCH.z0 + ARCH.z1) / 2 + t]))));
  for (const c of corners(BORE, BORE_Y - BORE, BORE_Y)) add('fort', Float32Array.from([-1, 1].flatMap((q) => c.flatMap(([v, y]) => { const u = (q * FORT.x + v * TUNNEL.dz) / TUNNEL.dx, [x, z] = fromTunnel(u, v); return [x, y, z]; }))), both);
  // low wall round the hole
  add('fort', slab(strip(S.open - 0.3, S.head, S.v1, S.v1 + 0.35), YARD, YARD + 0.95)); add('fort', slab(strip(S.open - 0.3, S.head, S.v0 - 0.35, S.v0), YARD, YARD + 0.95)); add('fort', slab(strip(S.open - 0.3, S.open, S.v0, S.v1), YARD, YARD + 0.95));
  // ---- the tower
  for (const t of tower()) add('tower', t.p, half, t.stair, t.tooth);
  const turn = (s: Solid): Solid => { const p = s.p.slice(); for (let i = 0; i < p.length; i += 3) { p[i] = -p[i]; p[i + 2] = -p[i + 2]; } return { ...s, p }; }; return (made = [...half, ...half.map(turn), ...both]);
}

type Block = { p: Float32Array; stair: boolean; tooth?: boolean };
function tower(): Block[] {
  const o: Block[] = [], h = TH, y0 = TOWER_Y.low, y1 = TOWER_Y.room, P = TOWER_PASS, S = TOWER_STAIR, box = (u0: number, u1: number, v0: number, v1: number, a: number, b: number | ((u: number, v: number) => number), stair = false, tooth = false) => { const p = ([[u0, v0], [u1, v0], [u1, v1], [u0, v1]] as P2[]).map(([u, v]) => fromTower(u, v)); o.push({ p: slab(p, a, typeof b === 'number' ? b : (x, z) => b(...inTower(x, z))), stair, tooth }); };
  /** Corners over an arch across a wall: the middle of the opening, its half width, and from where to where the wall goes. */ const arch = (along: 'u' | 'v', c: number, hw: number, spring: number, crown: number, a: number, b: number, n = 3) => { for (const q of corners(hw, spring, crown, n)) o.push({ p: Float32Array.from([a, b].flatMap((d) => q.flatMap(([t, y]) => { const [x, z] = along === 'u' ? fromTower(d, c + t) : fromTower(c + t, d); return [x, y, z]; }))), stair: false }); };
  // foot: solid, but for the passage across and the stair along
  box(-h, P.u0, -h, h, y0 - 2, y1); box(P.u0, P.u1, -h, h, y0 - 2, y0); box(P.u0, P.u1, -h, S.v0, y0 + 2.4, y1); box(P.u0, P.u1, S.v1, h, y0 + 2.4, y1); box(P.u0, P.u1, S.v0, S.v1, y0 + 4.2, y1); box(P.u1, h, -h, S.v0, y0 - 2, y1); box(P.u1, h, S.v1, h, y0 - 2, y1); box(S.head, h, S.v0, S.v1, y0 - 2, y1); box(S.foot, S.head, S.v0, S.v1, y0 - 2, (u) => y0 + ((y1 - y0) * (u - S.foot)) / (S.head - S.foot), true); for (const q of [-1, 1]) arch('v', (P.u0 + P.u1) / 2, 0.8, y0 + 1.6, y0 + 2.4, q * h, q * (h - 1.2));
  /* headroom over the stair: covered until one needs the height */ box(P.u1, -0.4, S.v0, S.v1, y1 - 0.4, y1);
  // room: walls with doors to the Wall and three windows on each side
  const t = 0.9, top = TOWER_Y.roof, sill = y1 + 1, lin = y1 + 2.35, wallV = (v0: number, v1: number) => { const w: [number, number][] = [[-3.35, -2.25], [-0.55, 0.55], [2.25, 3.35]]; box(-h, h, v0, v1, y1, sill); box(-h, h, v0, v1, lin, top); let a = -h; for (const [b, c] of [...w, [h, h] as [number, number]]) { box(a, b, v0, v1, sill - 0.01, lin + 0.01); a = c; } for (const [b, c] of w) arch('v', (b + c) / 2, 0.55, lin - 0.55, lin, v0, v1); }; wallV(-h, -h + t); wallV(h - t, h);
  const wallU = (u0: number, u1: number, shut: boolean) => { box(u0, u1, -h, -0.8, y1, top); box(u0, u1, 0.8, h, y1, top); box(u0, u1, -0.8, 0.8, shut ? y1 : y1 + 2.4, top); if (!shut) arch('u', 0, 0.8, y1 + 1.6, y1 + 2.4, u0, u1); }; wallU(-h, -h + t, false); wallU(h - t, h, true); const K = TOWER_HATCH; box(-h, K.u0, -h, h, top, top + 0.45); box(K.u1, h, -h, h, top, top + 0.45); box(K.u0, K.u1, -h, K.v0, top, top + 0.45); box(K.u0, K.u1, K.v1, h, top, top + 0.45);
  /* the parapet, closed at the corners: two sides reach round them, the other two stand in between */ const w = 0.24, long = h + w, short = h - w, five = (l: number) => [0, 1, 2, 3, 4].map((k) => -l + (k * (2 * l - TOOTH)) / 4);
  for (const q of [1, -1]) { box(-long, long, q * h - w, q * h + w, top + 0.45, top + 1.4); box(q * h - w, q * h + w, -short, short, top + 0.45, top + 1.4); for (const t of five(long)) box(t, t + TOOTH, q * h - w, q * h + w, top + 1.35, top + 0.45 + HEAD, false, true); for (const t of five(short)) box(q * h - w, q * h + w, t, t + TOOTH, top + 1.35, top + 0.45 + HEAD, false, true); } return o;
}

// ------------------------------------------------------------------ floors for the bots
/** Heights of the floors over the ground at a spot. */
export function decks(x: number, z: number): number[] {
  const o: number[] = [], q = x * 0.6 + z * 0.8 > 0 ? -1 : 1; const X = x * q, Z = z * q; // the northern half
  if (Math.abs(x) < FORT.x + 0.5 && Math.abs(z) < FORT.z + 0.5) { for (const k of [1, -1]) { const a = x * k, b = z * k, [u, v] = inTunnel(a, b), n = YARD_STAIRS.north, w = YARD_STAIRS.west;
    if (b < -YZ && a < FORT.x) o.push(TOP); else if (a < -YX && b >= -YZ && b < YZ) o.push(TOP); if (a < -YX && b > ARCH.z0 && b < ARCH.z1) o.push(YARD);
    if (b > n.z0 && b < n.z1 && a > n.foot && a < n.land) o.push(a > n.top ? TOP : YARD + ((TOP - YARD) * (a - n.foot)) / (n.top - n.foot)); else if (a > w.x0 && a < w.x1 && b > w.land && b < w.foot) o.push(b < w.top ? TOP : YARD + ((TOP - YARD) * (w.foot - b)) / (w.foot - w.top));
    if (v > SHAFT.v0 && v < SHAFT.v1 && u > SHAFT.foot && u < SHAFT.head) o.push(shaftY(u)); }
    if (Math.abs(x) < YX && Math.abs(z) < YZ) { let free = true; for (const k of [1, -1]) { const a = x * k, b = z * k, [u, v] = inTunnel(a, b), n = YARD_STAIRS.north, w = YARD_STAIRS.west; if ((v > SHAFT.v0 && v < SHAFT.v1 && u > SHAFT.open && u < SHAFT.head) || (b > n.z0 && b < n.z1 && a > n.foot && a < n.land) || (a > w.x0 && a < w.x1 && b > w.land && b < w.foot)) free = false; } if (free) o.push(YARD); } return o; }
  const [tu, tv] = inTower(X, Z); if (Math.abs(tu) < TH && Math.abs(tv) < TH) { const S = TOWER_STAIR, stair = tv > S.v0 && tv < S.v1 && tu > S.foot && tu < S.head; if (stair) o.push(TOWER_Y.low + ((TOWER_Y.room - TOWER_Y.low) * (tu - S.foot)) / (S.head - S.foot)); if (!stair || tu < -0.4) o.push(TOWER_Y.room); return o; }
  const b = deckY(X, Z); if (b !== null) o.push(b);
  const m = foot(X, Z); if (!m) return o; const { s, off } = m; if (s >= 0 && s < TS && stands(s) && Math.abs(off) < WAY + 0.1) o.push(way(s)); if (off > STAIR_OFF[0] - 0.5 && off < STAIR_OFF[1] && s > GATE_S[0] && s < GATE_S[1] + SIDE_STAIR.run) o.push(s < GATE_S[1] ? way(GATE_S[1]) : stairY(s)); return o;
}
let rows: Map<number, number[]> | null = null; const key = (x: number, z: number) => Math.floor(x / 8) * 4096 + Math.floor(z / 8);
/** Nearest point of the Wall's line: how far along, how far beside it (positive = home side). Only within some metres of the Wall. */
export function foot(x: number, z: number): { s: number; off: number } | null {
  if (!rows) { rows = new Map(); NORTH.forEach((m, i) => { if (m.s > 135) return; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const k = key(m.x + a * 8, m.z + b * 8), l = rows!.get(k); if (l) { if (l[l.length - 1] !== i) l.push(i); } else rows!.set(k, [i]); } }); }
  const l = rows.get(key(x, z)); if (!l) return null; let best = -1, bd = 1e9; for (const i of l) { const m = NORTH[i], d = (m.x - x) ** 2 + (m.z - z) ** 2; if (d < bd) { bd = d; best = i; } } if (bd > 64) return null; const m = NORTH[best], a = x - m.x, b = z - m.z; return { s: m.s + a * m.dx + b * m.dz, off: a * m.dz - b * m.dx };
}
export type { V3 };
