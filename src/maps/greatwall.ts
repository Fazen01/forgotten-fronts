import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import type { SurfaceId } from '../physics/Heightfield';
import type { Post } from './honkajarvi';
import { Land, Things, noise, type Mark } from './Land';
import type { Bank } from './Trench';
import { curve, even, grid, seg, turned, type P2 } from './shapes';
import { LANE, farm } from './greatwallfields';
import { dress } from './greatwalldress';
/** The Great Wall in the mountains north of Beiping, August 1937. A pass: the ground climbs along the Wall from the gate in the middle up to two towers, and falls away from it on both sides into valleys, the Chinese in the west, the Japanese in the east. One can walk on the Wall, through it and, by the railway tunnel, under it. The ground is the same for both when it is turned half round. The plan behind it is in plans/greatwall. */
export const SIZE = 512, EDGE = [-176, -118, 176, 118] as const;

// ------------------------------------------------------------------ the line of the Wall
/** Northern half: from the edge of the fortress at the gate to the Beacon Tower and away over the mountains. It winds, so that nobody can shoot along all of it. */
const LINE: P2[] = [[-9, -17], [-9, -23], [-11, -31], [-18, -41], [-28, -48], [-37, -55], [-42, -65], [-50, -74], [-62, -80], [-73, -87], [-80, -101], [-88, -122], [-106, -142], [-126, -170], [-160, -190], [-196, -222], [-258, -250]];
/** The same as short straight pieces, about one metre each, with how far along it each point lies. */
export interface Mile { x: number; z: number; s: number; /** Direction. */ dx: number; dz: number }
const miles = (l: P2[]): Mile[] => { const c = curve(l, 24), o: Mile[] = []; let s = 0, px = c[0][0], pz = c[0][1], last = -1; for (const [x, z] of c) { s += Math.hypot(x - px, z - pz); px = x; pz = z; if (s - last >= 1) { o.push({ x, z, s, dx: 0, dz: 0 }); last = s; } } o.forEach((m, i) => { const a = o[Math.max(0, i - 1)], b = o[Math.min(o.length - 1, i + 1)], d = Math.hypot(b.x - a.x, b.z - a.z) || 1; m.dx = (b.x - a.x) / d; m.dz = (b.z - a.z) / d; }); return o; };
export const NORTH = miles(LINE);
/** Where along it: the gap that shells tore, the barriers on the stairs, the stair on the home side, the tower. */
export const BREACH = { s: 34.5, half: 5 } as const, TOWER = { s: 88.5, half: 5.5 } as const, SIDE_STAIR = { s: 66.5, run: 8.6 } as const, /** From the middle of the Wall to its face at the top. */ FACE = 2.78, /** Storm ladders at the northern half: where along the Wall (the middle of a tooth that is gone), on which side (1 = towards the village), which model, how far its foot stands from the Wall. */ LADDERS = [[21.65, 1, 'tikapuu', 1.88], [21.65, -1, 'tikapuu', 1.88], [61.75, -1, 'tikapuu_b', 1.5]] as const, BARRIERS = [[51.4, 1], [55, -1], [58.6, 1]] as const;
/** Height of the way on top of the Wall. */
const WAY: P2[] = [[0, 16], [10, 16], [16, 18.6], [27, 19.2], [41, 20.7], [49, 21.2], [60.5, 27.2], [72, 27.8], [79.5, 31.4], [97, 31.5], [104, 34], [130, 41], [175, 52], [240, 66], [340, 74]];
const table = (t: P2[], s: number) => { if (s <= t[0][0]) return t[0][1]; for (let i = 0; i + 1 < t.length; i++) if (s <= t[i + 1][0]) return lerp(t[i][1], t[i + 1][1], (s - t[i][0]) / (t[i + 1][0] - t[i][0])); return t[t.length - 1][1]; };
export const way = (s: number) => table(WAY, s);
/** Height of the ground the Wall stands on. */ export const crest = (s: number) => way(s) - 6;
/** Point beside the line: s along it, off to its left (west, in the northern half) positive. */
export const beyond = (s: number, off: number): { x: number; z: number; dx: number; dz: number } => { let i = NORTH.findIndex((m) => m.s >= s); if (i < 0) i = NORTH.length - 1; const b = NORTH[i], a = NORTH[Math.max(0, i - 1)], t = b.s === a.s ? 0 : clamp01((s - a.s) / (b.s - a.s)), dx = lerp(a.dx, b.dx, t), dz = lerp(a.dz, b.dz, t), l = Math.hypot(dx, dz); return { x: lerp(a.x, b.x, t) + (dz / l) * off, z: lerp(a.z, b.z, t) - (dx / l) * off, dx: dx / l, dz: dz / l }; };
/** The tower's middle and heading. */
export const TOWER_AT = beyond(TOWER.s, 0);
/** The tower seen from its middle: u along the Wall (away from the gate), v to the left (home side). */
export const inTower = (x: number, z: number): P2 => { const a = x - TOWER_AT.x, b = z - TOWER_AT.z; return [a * TOWER_AT.dx + b * TOWER_AT.dz, a * TOWER_AT.dz - b * TOWER_AT.dx]; };
export const fromTower = (u: number, v: number): P2 => [TOWER_AT.x + u * TOWER_AT.dx + v * TOWER_AT.dz, TOWER_AT.z + u * TOWER_AT.dz - v * TOWER_AT.dx];
/** Floor of the hidden passage through its foot, floor of the room, and the stair between them. */
export const TOWER_Y = { low: way(TOWER.s) - 6.05, room: way(TOWER.s) + 0.02, roof: way(TOWER.s) + 4.4 } as const, TOWER_PASS = { u0: -4.1, u1: -2.5 } as const, TOWER_STAIR = { foot: -2.5, head: 4, v0: 2.98, v1: 4.5 } as const;
/** Hole in the roof with a ladder in it: the ladder's foot, and the hole. */
export const TOWER_HATCH = { u0: 2.35, u1: 4.05, v0: -3.05, v1: -1.85, foot: 3.62, v: -2.45 } as const;
export const YARD = 10, RAIL = 2.2, TOP = 16;
export const FLAGS: Post[] = [{ id: 'willow', name: 'Willow Village', x: -96, z: 4, side: 'cn' }, { id: 'beacon', name: 'The Beacon Tower', x: TOWER_AT.x, z: TOWER_AT.z, side: 'none', y: way(TOWER.s), low: way(TOWER.s) - 2.6, r: 12, watch: { y: way(TOWER.s) + 2, r: 26, from: way(TOWER.s) - 5.5 } }, { id: 'gate', name: 'The Gate', x: 0, z: 0, side: 'none', y: YARD, low: YARD - 1.4, watch: { y: TOP, r: 27, from: TOP - 1 } }, { id: 'dragon', name: 'The Dragon Tower', x: -TOWER_AT.x, z: -TOWER_AT.z, side: 'none', y: way(TOWER.s), low: way(TOWER.s) - 2.6, r: 12, watch: { y: way(TOWER.s) + 2, r: 26, from: way(TOWER.s) - 5.5 } }, { id: 'station', name: 'The Station', x: 96, z: -4, side: 'jp' }];
export const BASES = { cn: { x: -152, z: 12, yaw: -Math.PI / 2 }, jp: { x: 152, z: -12, yaw: Math.PI / 2 } } as const;

// ------------------------------------------------------------------ ways
/** The old road over the pass, from the western camp to the west gate. */
const ROAD_W: P2[] = [[-152, 12], [-134, 10], [-114, 5], [-96, 5], [-80, 1], [-66, -8], [-52, -14], [-38, -9], [-28, -5.4], [-21, -5]];
export const ROADS = [ROAD_W, turned(ROAD_W)];
/** The railway: along the village, through a cutting and into the tunnel. */
const RAIL_W: P2[] = [[-258, 30], [-200, 29], [-150, 31], [-124, 27.4], [-110, 25.6], [-96, 25.1], [-82, 24.5], [-68, 20.4], [-50, 14.8], [-34, 11.6], [-21, 8]];
export const RAILS = [curve(RAIL_W), turned(curve(RAIL_W))];
const railY = (x: number) => { const a = Math.abs(x); return a < 24 ? RAIL : lerp(RAIL, 0.5, smoothstep(24, 74, a)); };
/** Footpaths: the way round through the terraces to the other tower, up to the breach, up to the tower, along the foot of the Wall. */
/** Foot bridge over the cutting: its middle, the way it runs (from the road down to the southern path), half its length, and its deck above the track bed at both ends. */
export const BRIDGE = { x: -35, z: 11.8, dx: 0.21, dz: 0.9777, half: 5.5, a: 3.52, b: 2.27 } as const;
/** Seen along the bridge: how far from its middle, how far beside it. */ const acrossBridge = (x: number, z: number): P2 => { const a = x - BRIDGE.x, b = z - BRIDGE.z; return [a * BRIDGE.dx + b * BRIDGE.dz, b * BRIDGE.dx - a * BRIDGE.dz]; };
/** Height of its deck here, or null beside it. */ export const deckY = (x: number, z: number): number | null => { const [u, v] = acrossBridge(x, z); return Math.abs(v) > 0.8 || Math.abs(u) > BRIDGE.half ? null : railY(BRIDGE.x) + lerp(BRIDGE.a, BRIDGE.b, (u + BRIDGE.half) / (2 * BRIDGE.half)); };
const headOf = (k: number): P2 => [BRIDGE.x + BRIDGE.dx * k * (BRIDGE.half + 0.1), BRIDGE.z + BRIDGE.dz * k * (BRIDGE.half + 0.1)], TO_BRIDGE: P2[][] = [[[-38.2, -7], [-37.2, 0], headOf(-1)], [headOf(1), [-33.8, 20.6], [-34.6, 24]]];
const PATHS_W: P2[][] = [curve([[-96, 8], [-84, 30], [-66, 48], [-44, 62], [-20, 72], [4, 78], [26, 84], [44, 86], [56, 88]]), curve([[-82, 0], [-70, -14], [-58, -28], [-46, -38], [-34, -44], [-24, -42]]), curve([[-98, -4], [-98, -24], [-92, -44], [-82, -62], [-72, -72]]), curve([[-20, 72], [-12, 56], [-4, 44], [6, 40], [14, 40]]), curve([[-66, 48], [-50, 34], [-36, 24], [-20, 24], [-2, 24]]), curve([[-146, 17], [-141, 27], [-134, 40]]), curve([...TO_BRIDGE[0], ...TO_BRIDGE[1]])];
export const PATHS = [...PATHS_W, ...PATHS_W.map(turned)];

/** Houses: name, x, z, turn, radius of the level spot. Willow Village in the west has three courtyards; the east has the station with houses across the road. Both have the same number, in the same kind of places. */
const U = Math.PI / 2, H = Math.PI;
export const HOUSES: readonly (readonly [string, number, number, number, number])[] = [
  ['tang', -110, -19.5, 0, 8], ['xiang', -117.5, -9.8, U, 6], ['xiang', -102.5, -9.8, -U, 6], ['tang', -87.5, -16.5, 0, 8], ['dian', -104, 12.3, H, 7], ['xiang', -86.5, 11.2, H, 6], ['xiang', -104.5, 38.5, 0, 6],
  ['tang', 110, 5.9, 0, 8], ['xiang', 102.5, 15.6, U, 6], ['xiang', 117.5, 15.6, -U, 6], ['chezhan', 96, -15.9, 0, 10], ['dian', 87, 7.6, H, 7], ['xiang', 78, -11.4, 0, 6], ['xiang', 104.5, -38.5, H, 6], ['tang', 86.5, 21.5, 0, 8],
];

// ------------------------------------------------------------------ the land
/** The mountain under the Wall: every piece of the Wall lifts the land around it, and the highest wins, so there are no seams. Beside it how far away the Wall is, for every metre of ground up to 90 m. */
const R = 262, N = 2 * R + 1, REACH = 88; let near_: { d: Float32Array; up: Float32Array } | null = null;
const near = () => {
  if (near_) return near_; const d = new Float32Array(N * N).fill(90), up = new Float32Array(N * N), wide = new Float32Array(N * N), bend = new Float32Array(N * N), pts: { x: number; z: number; g: number }[] = []; for (let j = 0, o = 0; j < N; j++) for (let i = 0; i < N; i++, o++) { const x = i - R, z = j - R; wide[o] = 74 + 9 * even(x, z, 34, 5); bend[o] = 3.2 * even(x, z, 15, 6); }
  for (const q of [1, -1]) for (let i = 0; i < NORTH.length; i += 2) { const m = NORTH[i]; pts.push({ x: m.x * q, z: m.z * q, g: crest(m.s) }); } /* through the fortress */ for (let t = -1; t <= 1; t += 0.1) pts.push({ x: 9 * t, z: 17 * t, g: crest(0) });
  for (const p of pts) { const x0 = Math.max(-R, Math.ceil(p.x - REACH)), x1 = Math.min(R, Math.floor(p.x + REACH)), z0 = Math.max(-R, Math.ceil(p.z - REACH)), z1 = Math.min(R, Math.floor(p.z + REACH)); for (let j = z0; j <= z1; j++) for (let i = x0, o = (j + R) * N + x0 + R; i <= x1; i++, o++) { const e2 = (i - p.x) ** 2 + (j - p.z) ** 2; if (e2 > REACH * REACH) continue; const e = Math.sqrt(e2); if (e < d[o]) d[o] = e; const t = clamp01((e + (e > 20 ? bend[o] : e > 8 ? (bend[o] * (e - 8)) / 12 : 0) - 4) / (wide[o] - 4)), y = p.g * (1 - t * t * (3 - 2 * t)); if (y > up[o]) up[o] = y; } } return (near_ = { d, up });
};
/** The mountain under the Wall alone, without anything else. */ export const lift = (x: number, z: number) => { const c = (v: number) => Math.max(-R, Math.min(R, Math.round(v))); return near().up[(c(z) + R) * N + c(x) + R]; };
/** Distance to the middle of the Wall. */ export const dWall = (x: number, z: number) => near().d[(Math.max(-R, Math.min(R, Math.round(z))) + R) * N + Math.max(-R, Math.min(R, Math.round(x))) + R];
/** Terraces: level strips with a step between them, on the slopes away from the villages. */
const steps = (y: number, h: number) => { const k = Math.floor(y / h), t = y / h - k; return (k + smoothstep(0.72, 1, t)) * h; };
const bare = (x: number, z: number) => {
  const w = near(), i = (z + R) * N + x + R, far = smoothstep(5, 24, w.d[i]); let y = 0.35 * even(x, z, 30, 1) + 0.3 * even(x, z, 12, 2);
  /* mountains all round, beyond the edge of the map */ const out = Math.max(smoothstep(150, 235, Math.abs(x)) * smoothstep(34, 70, Math.abs(z - (x < 0 ? 12 : -12))), smoothstep(98, 200, Math.abs(z)) * smoothstep(60, 110, Math.abs(x) + 30)); y += out * (30 + 12 * even(x, z, 52, 4));
  y = Math.max(y, 0) * far + w.up[i] + Math.min(y, 0) * far * 0.6; return y + (0.8 * even(x, z, 17, 7) + 0.3 * even(x, z, 6, 8)) * far * smoothstep(0, 6, w.up[i]);
};
export const height0 = grid(bare);

/** The tunnel runs slantwise under the yard: its middle line from portal to portal. */
export const TUNNEL = { x: -21, z: 8, long: Math.hypot(42, 16), dx: 42 / Math.hypot(42, 16), dz: -16 / Math.hypot(42, 16) } as const;
/** Seen along the tunnel: from its middle towards the east, and to its southern side. */
export const inTunnel = (x: number, z: number): P2 => [x * TUNNEL.dx + z * TUNNEL.dz, -x * TUNNEL.dz + z * TUNNEL.dx];
export const fromTunnel = (u: number, v: number): P2 => [u * TUNNEL.dx - v * TUNNEL.dz, u * TUNNEL.dz + v * TUNNEL.dx];
export const FORT = { x: 21, z: 17 } as const, /** Crown of the tunnel's vault. */ BORE_Y = 7.6;
/** Lamps in the tunnel and under the vaults of the towers: where they hang. */
export const LAMPS: readonly (readonly [number, number, number])[] = [...[-15, -5, 5, 15].map((u) => { const [x, z] = fromTunnel(u, 0); return [x, BORE_Y - 0.02, z] as const; }), ...[1, -1].map((q) => { const [x, z] = fromTower(-1.8, 0); return [x * q, TOWER_Y.roof - 0.02, z * q] as const; })];
/** How strongly a lamp shines on a spot that looks along n, 0 to 1 (its square is the light), if nothing is in between. */
export const shine = (l: readonly [number, number, number], x: number, y: number, z: number, nx: number, ny: number, nz: number) => { const a = l[0] - x, b = l[1] - 0.16 - y, c = l[2] - z, d2 = a * a + b * b + c * c; if (d2 > 121) return 0; const d = Math.sqrt(d2) || 1, f = Math.max(0, (a * nx + b * ny + c * nz) / d); return (l[1] < 10 ? 1.55 : 0.8) * (0.3 + 0.7 * f) / (1 + d2 / 11); };

/** Where the pines and oaks stand: on the slopes, in patches, never close to the Wall or on the terraces. 0 to 1. */
export const grove = grid((x, z) => { const d = dWall(x, z), t = 0.5 + 1.15 * even(x, z, 31, 61) + 0.5 * even(x, z, 13, 62); return clamp01(t) * smoothstep(11, 19, d) * smoothstep(0.6, 3.5, height0(x, z)); });
/** Where the grass is burnt by the sun: on the spurs and near the ridge. */
export const dry = (x: number, z: number, y: number) => 0.30 + 0.55 * even(x, z, 21, 63) + 0.45 * even(x, z, 7, 64) + 0.28 * smoothstep(10, 26, y);
/** Trodden courtyards of the western village: x0, z0, x1, z1. The eastern ones are these turned half round. */
const YARDS = [[-115, -17, -105, -3], [-92, -13, -83, -4], [-110, 2, -88, 9]] as const;
export interface Pass { land: Land; things: Things; banks: Bank[]; tracks: { marks: Mark[]; half: number }[] }
let made: Pass | null = null;
export function greatwall(): Pass {
  if (made) return made; const land = new Land(SIZE, true), r = new Rng(1937), things = new Things(land, r), tracks: Pass['tracks'] = [];
  land.each((x, z, i) => { land.h[i] = height0(x, z); });
  /* terraces on the slopes of the free corners */ land.each((x, z, i) => { const d = dWall(x, z), side = x * 0.8 + z * -0.6 > 0 ? -1 : 1, q = side < 0 ? 1 : -1, X = x * q, Z = z * q, hill = Math.hypot(height0(x + 2, z) - height0(x - 2, z), height0(x, z + 2) - height0(x, z - 2)) / 4, k = smoothstep(16, 26, d) * smoothstep(74, 62, d) * smoothstep(20, 34, -Z) * smoothstep(-30, -14, X) * smoothstep(0.46, 0.30, hill) * 0.9; if (k > 0) land.h[i] = lerp(land.h[i], steps(land.h[i], 1.5), k); });
  // level ground under the towers, the foot of the side stairs, and the fortress on the pass
  for (const q of [1, -1]) { land.pad(TOWER_AT.x * q, TOWER_AT.z * q, 8.6, 0, 0.45); const g = crest(TOWER.s) - 0.1; land.around(TOWER_AT.x * q, TOWER_AT.z * q, 12.5, (i, d) => { land.h[i] = lerp(g, land.h[i], smoothstep(8.6, 12.5, d)); }); }
  land.each((x, z, i) => { const e = Math.max(Math.abs(x) - FORT.x, Math.abs(z) - FORT.z); if (e > 9) return; land.h[i] = lerp(YARD - 0.1, land.h[i], smoothstep(1, 9, e)); land.firm[i] = Math.max(land.firm[i], smoothstep(3, 0, e)); if (e < 1) land.open[i] = 1; });
  for (const [, x, z, , r] of HOUSES) land.pad(x, z, r, 0, 0.5); /* the station square */ land.flat(83, -24, 110, -6, 0.5, 6); land.around(96, -15, 14, (i) => { land.firm[i] = 1; });
  // roads and paths
  for (const [i, l] of ROADS.entries()) { tracks.push({ marks: land.road(l.map(([x, z], k) => [x, z, k === l.length - 1 ? { y: YARD - 0.1 } : {}]), { half: 2.2, grade: 0.19, soft: 3.4, clear: 2, surface: 6 }), half: 2.5 }); void i; }
  for (const q of [1, -1]) TO_BRIDGE.forEach((l, k) => land.road(l.map(([x, z], i) => [x * q, z * q, i === (k ? 0 : l.length - 1) ? { y: railY(BRIDGE.x) + (k ? BRIDGE.b : BRIDGE.a) - 0.02 } : {}]), { half: 0.9, grade: 0.42, soft: 2.4, clear: 1.4, surface: 6 }));
  for (const l of PATHS) if (l !== PATHS_W[PATHS_W.length - 1] && l !== PATHS[PATHS.length - 1]) land.road(l.filter((_, i) => i % 3 === 0 || i === l.length - 1).map(([x, z]) => [x, z]), { half: 0.9, grade: 0.46, soft: 2.4, clear: 1.4, surface: 6 });
  for (const b of [BASES.cn, BASES.jp]) land.pad(b.x, b.z, 15, 0, 0.8); for (const f of [FLAGS[0], FLAGS[4]]) land.pad(f.x, f.z, 11, 0, 0.9);
  // the railway cutting: a level bed between steep walls of rock
  for (const q of [1, -1]) for (let k = 0; k + 1 < RAILS[0].length; k++) { const [ax, az] = RAILS[0][k], [bx, bz] = RAILS[0][k + 1], n = Math.ceil(Math.hypot(bx - ax, bz - az)); for (let j = 0; j < n; j++) { const x = lerp(ax, bx, j / n) * q, z = lerp(az, bz, j / n) * q, y = railY(x); land.around(x, z, 9.5, (i, d) => { const e = d - 2.9; if (e <= 0) { land.h[i] = y; land.surf[i] = 6; land.open[i] = 1; } else { land.h[i] = Math.min(land.h[i], y + e * 2.1); land.h[i] = Math.max(land.h[i], y - e * 0.7); if (e < 2) land.open[i] = 1; } }); } }
  // under the fortress: the bed of the tunnel, and the ground its yard rests on
  land.each((x, z, i) => { const ax = Math.abs(x), az = Math.abs(z); if (ax > FORT.x + 1 || az > FORT.z + 1) return; const [u, v] = inTunnel(x, z), low = Math.abs(v) < 6 && Math.abs(u) < 24, e = Math.max(ax - FORT.x, az - FORT.z); if (e < -0.4) land.h[i] = low ? RAIL : YARD - 1; land.surf[i] = low ? 3 : 6; /* nothing grows in the dark */ land.open[i] = 1; });
  // the breaches: two heaps of rubble against the broken ends, and a saddle between them
  for (const q of [1, -1]) { const m = beyond(BREACH.s, 0); land.around(m.x * q, m.z * q, 19, (i, _d, ox, oz) => { const X = m.x + ox * q, Z = m.z + oz * q, u = (X - m.x) * m.dx + (Z - m.z) * m.dz, v = (X - m.x) * m.dz - (Z - m.z) * m.dx; let y = land.h[i]; for (const e of [1, -1]) { /* out from the torn end of the Wall: level for a step, so that the heap reaches up to the paving, then down */ const t = BREACH.half - e * u, a = t < -0.4 ? (-0.4 - t) * 1.7 : Math.max(0, t - 0.7), b = Math.max(0, Math.abs(v) - 2.2 - 0.4 * noise(X / 2.3, Z / 2.3, 43)), h = way(BREACH.s + e * BREACH.half) - 0.13 - 0.72 * Math.hypot(a, b) + 0.1 * noise(X / 1.7, Z / 1.7, 41); if (h > y) { y = h; land.surf[i] = 15; } } const s = crest(BREACH.s) + 2.3 - 0.62 * Math.max(0, Math.abs(v) - 2.4) - Math.max(0, Math.abs(u) - 5) * 2; if (s > y) { y = s; land.surf[i] = 15; } land.h[i] = y; land.open[i] = 1; }); }
  // the farm land in the valleys
  const ways = [...ROADS, ...RAILS, ...PATHS, ...LANE.flatMap((l) => [l, turned(l)])], rocks = farm(land, things, (x, z) => { if (dWall(x, z) < 15 || Math.abs(x) > 175 || Math.abs(z) > 121) return 0; let d = 30; for (const l of ways) d = Math.min(d, seg(x, z, l)[0] - 2.6); for (const q of [1, -1]) { for (const [, a, b, , s] of HOUSES) d = Math.min(d, Math.hypot(a - x * q, b - z * q) - s - 3); for (const f of FLAGS) d = Math.min(d, Math.hypot(f.x - x * q, f.z - z * q) - 12); d = Math.min(d, Math.hypot(BASES.cn.x - x * q, BASES.cn.z - z * q) - 17); for (const [x0, z0, x1, z1] of YARDS) d = Math.min(d, Math.hypot(Math.max(x0 - x * q, 0, x * q - x1), Math.max(z0 - z * q, 0, z * q - z1)) - 2); const X = x * q, Z = z * q; if (X > -132 && X < -106 && Z > 41 && Z < 61) d = 0; /* the orchard */ } return d; }, grove);
  // what the ground is made of
  for (const [, x, z, , r] of HOUSES) land.around(x, z, r + 3, (i, d) => { if (d < r - 0.6 + 2.6 * noise(x / 3 + d, z / 3, 51)) land.surf[i] = 6; });
  for (const q of [1, -1]) for (const [x0, z0, x1, z1] of YARDS) for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) land.surf[land.index(x * q, z * q)] = 6;
  land.each((x, z, i) => { if (land.surf[i] === 3 || land.surf[i] === 6 || land.surf[i] === 15) return; const dx = land.height(x + 1, z) - land.height(x - 1, z), dz = land.height(x, z + 1) - land.height(x, z - 1), steep = Math.hypot(dx, dz) / 2; land.surf[i] = (steep > 0.93 + 0.22 * noise(x / 4, z / 4, 52) ? 4 : grove(x, z) > 0.50 + 0.16 * noise(x / 3, z / 3, 53) ? 7 : dry(x, z, land.h[i]) > 0.5 ? 10 : 5) as SurfaceId; });
  dress(land, things); rocks(); return (made = { land, things, banks: [], tracks });
}
