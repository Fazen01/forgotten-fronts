import { smoothstep } from '../core/math';
import type { Post } from './honkajarvi';
import { noise } from './Land';
import { Town, type P2, type Square, type Street } from './Town';
/** Shanghai, autumn 1937, the blue hour after rain: where streets, houses and water lie. Our own streets and our own houses, no real ones. A town laid out in blocks between a creek in the south and a back street in the north; no street runs straight from one camp to the other. x = east, z = south. */
export const SIZE = 608;
export const EDGE = [-262, -133.4, 262, 100.6] as const;
/** Height of the creek, of the land, and of the water in the garden's pond. */
export const WATER = 0, LAND = 2.1, POND = 1.35;
export const BASES = { cn: { x: -246, z: -20, yaw: -Math.PI / 2 }, jp: { x: 244, z: -100, yaw: Math.PI / 2 } } as const;
export const FLAGS: Post[] = [{ id: 'garden', name: 'The Tea Garden', x: -170, z: 32.6, y: 1.9, side: 'cn' }, { id: 'lanes', name: 'The Lanes', x: -79.9, z: -93.6, side: 'none' }, { id: 'store', name: 'The Warehouse', x: 20, z: 60, y: LAND + 1.1, side: 'none' }, { id: 'cinema', name: 'The Cinema', x: 60, z: -44, y: LAND + 0.3, side: 'none' }, { id: 'depot', name: 'The Tram Depot', x: 172, z: 29.7, y: LAND + 0.3, side: 'jp' }];
/** Yaw for a front that looks north, east, south, west. */
export const N = Math.PI, E = Math.PI / 2, S = 0, W = -Math.PI / 2;
export interface Lot { n: string; x: number; z: number; yaw: number; y?: number; /** Half its width and depth along its own front. */ hw: number; hd: number }
// ------------------------------------------------------------------ streets: lines through their middle
export const WX = -121, AV = -24, EX = 118, NW = -42, NE = -18, BACK = -128.4, SW = 32, SE = 36, QUAY = 90;
/** Where the fronts of the houses stand along them. */
export const LINE = { wx0: -126.4, wx1: -115.6, av0: -32, av1: -16, ex0: 112.6, ex1: 123.4, nw0: -48.8, nw1: -35.2, ne0: -24.8, ne1: -11.2, back: -123.2, sw0: 28.2, sw1: 35.8, se0: 32.2, se1: 39.8, quay: 84.4 } as const;
const STREETS: Street[] = [
  /* neon street, west half and east half */ { pts: [[-262, NW], [-20, NW]], half: 4.2, walk: 2.6 }, { pts: [[-20, NE], [262, NE]], half: 4.2, walk: 2.6 },
  /* avenue with the trams, down to the bridge */ { pts: [[AV, -128], [AV, 100]], half: 5, walk: 3, rails: [-1.6, 1.6] },
  /* cross streets */ { pts: [[WX, -128], [WX, 90]], half: 3.4, walk: 2 }, { pts: [[EX, -128], [EX, 90]], half: 3.4, walk: 2, rails: [0] },
  /* back street, small streets, quay */ { pts: [[-262, BACK], [262, BACK]], half: 3.2, walk: 2 }, { pts: [[WX, SW], [AV, SW]], half: 2.6, walk: 1.2, stone: 'cobble' }, { pts: [[AV, SE], [EX, SE]], half: 2.6, walk: 1.2, stone: 'cobble' }, { pts: [[-262, QUAY], [262, QUAY]], half: 3.6, walk: [2, 0], stone: 'cobble' },
];
// ------------------------------------------------------------------ houses: width along the street, depth
const HOUSE: Record<string, [w: number, d: number]> = { sk_tee: [10, 12], sk_laake: [8, 12], sk_silkki: [9, 12], sk_ravintola: [11, 12], sk_kuva: [8, 12], sk_kirja: [8, 12], su_a: [8, 12], su_b: [10, 12], su_c: [9, 12], su_d: [12, 12], su_e: [7, 12], su_r1: [9, 12], su_r2: [8, 12], su_rivi1: [30, 5], su_rivi2: [30, 5], su_rivi3: [30, 5], lo_iso: [10.4, 12.4], lo_iso2: [10.4, 12.4], lo_pari: [10.4, 12.4], lo_pari2: [10.4, 12.4], lo_portti: [9, 5], sq_a: [4, 0.34], sq_b: [2, 0.34], sq_c: [4, 0.34], sq_kuu: [4, 0.34], sq_ikkuna: [4, 0.34], qiang_a: [4, 0.4], qiang_b: [2, 0.4], qiang_c: [4, 0.4], menlou: [3.8, 0.8] };
export const lots: Lot[] = [];
/** What is left over at the end of every row. */ export const spare: [string, number][] = [];
/** Houses shoulder to shoulder from a toward b, all with their front on that line and the street to the right hand. A number leaves a gap. */
function row(ax: number, az: number, bx: number, bz: number, list: (string | number)[]) {
  const l = Math.hypot(bx - ax, bz - az), dx = (bx - ax) / l, dz = (bz - az) / l, fx = -dz, fz = dx, yaw = Math.atan2(fx, fz); let s = 0;
  for (const q of list) { if (typeof q === 'number') { s += q; continue; } const [w, d] = HOUSE[q], back = d < 1 ? 0.6 : d / 2; lots.push({ n: q, x: ax + dx * (s + w / 2) - fx * back, z: az + dz * (s + w / 2) - fz * back, yaw, hw: w / 2, hd: d / 2 }); s += w; }
  spare.push([list.join(' '), l - s]);
}
const one = (n: string, x: number, z: number, yaw: number, hw: number, hd: number, y?: number) => { lots.push({ n, x, z, yaw, hw, hd, y }); };
const L = LINE, /** a gap for a cart */ G = 4.4, M4 = 'qiang_a', M2 = 'qiang_b';
/** Front doors of the lane houses look south. */ export const ROWS = [-70.2, -85.8, -101.4, -117] as const, LEFT = [-110.4, -100, -89.6] as const, RIGHT = [-70.2, -59.8, -49.4] as const;
/** Lots where a bomb fell: only a heap is left, and a way through. */ export const BOMBED = [[-59.8, -85.8], [-100, -101.4]] as const;
// ---- the lanes: four rows between neon street and back street, a gate house at either end of the middle lane
row(L.wx1, L.nw0, L.av0, L.nw0, ['su_d', 'sk_tee', 'sk_silkki', 0.2, 'lo_portti', 0.2, 'sk_ravintola', 'su_b', 'su_b', 'su_d']);
ROWS.forEach((z, i) => [...LEFT, ...RIGHT].forEach((x, j) => { if (!BOMBED.some(([a, b]) => a === x && b === z)) one((['lo_iso', 'lo_pari', 'lo_iso2', 'lo_pari2'] as const)[(i * 3 + j) % 4], x, z, S, 5.2, 6.2); })); one('lo_portti', -79.9, -120.6, N, 4.5, 2.5);
row(L.av0, -60.8, L.av0, L.back, [3.2, 'su_c', 'su_e', 'su_d', 3.2, 'sk_kuva', 'su_b', 'su_b']);
// ---- between the west half of neon street and the small street: shops all round, the old temple in the yard
row(L.av0, L.nw1, L.wx1, L.nw1, ['su_d', 'su_a', 4.4, 'sk_silkki', 'su_c', 'sk_laake', 'su_b', 4.2, 'su_e', 'su_d']); row(L.wx1, L.sw0, L.av0, L.sw0, ['su_d', 'su_e', 5, 'su_b', 'su_r1', 'su_a', 5.6, 'su_c', 'su_a', 'su_b']);
row(L.av0, 16.2, L.av0, -23.2, ['su_e', 'su_c', 4, 'sk_kirja', 'su_b', 1.4]); row(L.wx1, -23.2, L.wx1, 16.2, ['su_b', 4.7, 'su_a', 'su_d', 4.7]);
// ---- the bamboo yard between small street and quay
row(L.av0, L.sw1, L.wx1, L.sw1, ['su_c', 'su_e', 0.4, G, M4, M4, 'su_a', M4, M2, G, M4, 'su_r2', 'su_b', 'su_d']); row(L.av0, L.quay, L.av0, 47.8, ['su_b', 'su_a', 4.4, 'su_d', 2.2]); row(L.wx1, 47.8, L.wx1, L.quay, ['su_a', M4, G, M4, 'su_e', 'su_c']);
row(-103.6, L.quay, -44, L.quay, [M4, M2, 'su_d', G, M4, 'su_e', M4, G, 'su_c', M2, M4, 1.2]);
// ---- the warehouse and its yard; houses toward the cross street
one('sh_varasto', 20, 60, S, 18, 12); row(76, L.quay, L.ex0, L.quay, ['su_a', 'su_d', 4.4, 'su_d']); row(L.ex0, 72.4, L.ex0, 51.8, ['su_c', 4.6, 'su_e']); row(L.ex0, L.se1, 58, L.se1, ['su_d', 'su_a', 'su_r1', 4.6, 'su_b', 'su_c']);
row(58, L.se1, 28, L.se1, [G, M4, M4, G, M4, M4, 4]); row(10, L.se1, -16, L.se1, [M4, 5, 'su_e', 'su_b']); row(L.av1, 51.8, L.av1, L.quay, ['su_d', 5, 'su_a', 'su_e']);
// ---- between the east half of neon street and the small street
row(L.ex0, L.ne1, L.av1, L.ne1, ['su_e', 'su_a', 'sk_tee', 4.2, 'su_c', 'su_b', 'sk_kuva', 'su_r2', 4.4, 'sk_ravintola', 'su_a', 'su_b', 4, 'sk_laake', 'su_e', 'su_b', 2]); row(L.av1, L.se0, L.ex0, L.se0, ['su_c', 'su_a', 5, 'su_d', 'su_e', 'su_b', 4.4, 'su_a', 'su_r1', 'su_c', 4.4, 'su_d', 'su_a', 'su_b', 0.8, 'su_d']);
// ---- hotel, cinema, and the shops beside them; behind them the park
one('sh_hotelli', -4, -37.8, S, 12, 13); one('sh_teatteri', 60, -39.8, S, 12, 15); row(8.4, L.ne0, 48, L.ne0, ['sk_ravintola', 'su_c', 4.6, 'sk_kuva', 'su_e']); row(72, L.ne0, L.ex0, L.ne0, [4.6, 'sk_silkki', 'su_d', 'su_e', 'su_a']);
row(L.av1, L.back, L.av1, -50.8, ['su_b', 'su_c', 5, 'su_d', 'su_a', 5, 'su_e', 'su_b', 5.4]); row(L.ex0, -36.8, L.ex0, L.back, ['su_b', 4.8, 'su_e', 'su_d', 'su_a', 5, 'su_c', 'su_b', 'su_d', 'su_a']);
// ---- the burnt quarter in the north-west
row(-228, L.nw0, L.wx0, L.nw0, ['su_a', 'su_b', 'su_e', 5, 'su_d', 'sk_laake', 'su_r1', 5, 'su_c', 'su_b', 'sk_kirja', 'su_b']); row(L.wx0, -60.8, L.wx0, L.back, ['su_c', 4.6, 'su_e', 'su_c', 'su_r2', 4.8, 'su_a', 'su_d']);
for (const [x, z, y] of [[-212, -74, S], [-198, -72, E], [-176, -76, S], [-160, -73, W], [-214, -96, E], [-190, -94, S], [-168, -98, N], [-150, -92, S], [-206, -114, S], [-184, -115, E], [-158, -115, S], [-142, -110, W]] as const) one((x + z) % 4 === 0 ? 'su_r1' : 'su_r2', x, z, y, (x + z) % 4 === 0 ? 4.5 : 4, 6);
// ---- shops between neon street and the garden, the garden's walls
row(L.wx0, L.nw1, -228, L.nw1, ['su_c', 'sk_tee', 'su_a', 4.6, 'su_c', 'su_b', 'sk_silkki', 'su_e', 5, 'su_d', 'su_b', 'su_a']);
/** The garden: a wall with moon gates, the pond, the tea house in it. */ export const GARDEN = { x0: -216, x1: -127.6, z0: -18.6, z1: 80, pond: { x: -170, z: 34 } } as const;
// ---- the depot with its yard, houses along neon street, on the cross street and at the quay
one('sh_varikko', 172, 30, S, 23, 14.5, LAND); row(228, L.ne1, L.ex1, L.ne1, ['su_a', 'su_d', 'su_c', 4.6, 'su_c', 'sk_laake', 'su_e', 'su_d', 5, 'su_b', 'sk_kirja', 'su_d']); row(L.ex1, 0.8, L.ex1, 14, ['su_b']); row(L.ex1, 42, L.ex1, L.quay, ['su_c', 'su_a', 4.4, 'su_e', 'su_d']); row(136, L.quay, 228, L.quay, [M4, M2, G, M4, M4, 'su_b', 'su_d', M4, G, M4, M4, 'su_c', 'su_a', G, M4, M2, 'su_e']);
// ---- the cotton mill in the north-east
row(L.ex1, L.ne0, 228, L.ne0, ['su_b', 'sk_tee', 'su_a', 5, 'su_d', 'su_c', 'su_e', 4.6, 'sk_kuva', 'su_d', 'su_b', 'su_a']); one('sh_tehdas', 184, -78, S, 26, 15); one('sh_piippu', 218, -98, S, 1.9, 1.9);
row(L.ex1, L.back, L.ex1, -36.8, ['su_d', 4.8, 'su_c', 'su_e', 'su_d', 5, 'su_b', 'su_a', 'su_b', 4.4]);
// ---- far side of the back street, and what closes the streets in west and east: nobody gets there
for (let k = 0; k < 18; k++) one(['su_rivi1', 'su_rivi2', 'su_rivi3', 'su_rivi2', 'su_rivi1'][k % 5], -258 + k * 30.3, -136.2, S, 15, 2.5); for (const [x, y] of [[-265.4, E], [265.4, W]] as const) for (let k = 0; k < 8; k++) one(['su_rivi3', 'su_rivi1', 'su_rivi2'][k % 3], x, -118 + k * 30.2, y, 15, 2.5);
/** How far outside the footprint of a house a spot lies. */
export const beside = (h: Lot, x: number, z: number) => { const c = Math.cos(h.yaw), s = Math.sin(h.yaw), dx = x - h.x, dz = z - h.z, u = Math.abs(dx * c - dz * s) - h.hw, v = Math.abs(dx * s + dz * c) - h.hd; return Math.max(u, v, Math.hypot(Math.max(u, 0), Math.max(v, 0))); };
/** Pond of the garden: how far from its shore, less than 0 in the water. */
export const pond = (x: number, z: number) => { const dx = x - GARDEN.pond.x, dz = z - GARDEN.pond.z, a = Math.atan2(dz, dx), s = Math.sin(a) ** 2, r = 17 + s * (7.4 + 3.4 * Math.sin(a * 2 + 0.4) + 1.6 * Math.sin(a * 5 + 1)); /* at both ends of the bridges it is as wide as they are long */ return Math.hypot(dx, dz * 1.12) - r; };
/** Under the hall of the depot the ground is lower, for the pits. */
const hall = (x: number, z: number) => Math.max(Math.abs(x - 172) - 21.6, Math.abs(z - 30) - 13.1);
export const land = (x: number, z: number) => {
  if (hall(x, z) < 0) return LAND - 1.35; let y = LAND; const p = x < -126 && x > -217 && z > -20 && z < 82 ? pond(x, z) : 99;
  if (p < 9) y = p < 0.8 ? LAND - 1.0 - 0.55 * smoothstep(0.8, -3.4, p) : LAND - 0.42 * smoothstep(3.4, 0.8, p) - 0.58 * smoothstep(1.7, 0.8, p); else if (x < -126 && x > -217 && z > -20 && z < 82) y += 0.5 * smoothstep(9, 16, p) * smoothstep(0.1, 0.6, noise(x / 11, z / 11, 5)) * smoothstep(0, 8, Math.min(x + 215, -128.6 - x, z + 17.6, 79 - z));
  if (x < -126 && x > -217 && z > -20 && z < 82) return y;
  const open = (x > -110 && x < -40 && z > -22 && z < 15) || (x > -112 && x < -36 && z > 48 && z < 83) || (x > 8 && x < 108 && z < -58 && z > -120) || (x > -224 && x < -130 && z < -62 && z > -120) || (x > 214 && x < 232 && z < -40 && z > -120); return open ? y + 0.16 * noise(x / 6, z / 6, 21) : y;
};
const shore: P2[] = [[-320, -320], [320, -320], [320, 101], [-320, 101]], far: P2[] = [[-320, 149], [320, 149], [320, 320], [-320, 320]];
/** The park behind cinema and hotel. */ export const PARK = { x: 54, z: -92, rx: 44, rz: 24 } as const;
export const parkWay = (x: number, z: number) => Math.abs(Math.hypot((x - PARK.x) / PARK.rx, (z - PARK.z) / PARK.rz) - 1) * PARK.rz;
const inside = (x: number, z: number, [a, b, c, d]: readonly number[]) => x > a && x < c && z > b && z < d;
/** Ground pictures: 5 grass, 6 road, 3 mud, 13 soil, 15 rubble, 17 gravel, 9 bed. */
const ground = (x: number, z: number) => {
  const n = noise(x / 6, z / 6, 13); if (inside(x, z, [-217, -20, -126, 82])) { const p = pond(x, z); return p < 0.6 ? 9 : p < 2.6 ? 17 : n > -0.12 ? 5 : 7; }
  if (inside(x, z, [140, -122, 232, -40])) return n > 0.3 ? 5 : n > -0.35 ? 6 : 17;
  if (inside(x, z, [-4, -122, 112, -58])) return parkWay(x, z) < 2.2 || Math.abs(x - PARK.x) < 1.6 || Math.abs(z - PARK.z) < 1.6 ? 17 : n > -0.3 ? 5 : 6;
  if (inside(x, z, [-228, -122, -127, -61])) return n > 0.1 ? 15 : n > -0.35 ? 6 : 3; if (inside(x, z, [-112, 48, -36, 83])) return n > 0.24 ? 5 : n > -0.2 ? 6 : 3; if (inside(x, z, [-110, -23, -40, 16])) return n > 0.3 ? 5 : 6; return n > 0.42 ? 5 : 6;
};
const SQUARES: Square[] = [
  /* lanes: laid with slabs from wall to wall */ ...[-62.4, -78, -93.6, -109.2].map((z): Square => ({ poly: [[-116, z - 1.7], [-31.6, z - 1.7], [-31.6, z + 1.7], [-116, z + 1.7]], stone: 'cobble', turn: 0 })), { poly: [[-84.6, -123.4], [-75.2, -123.4], [-75.2, -48.6], [-84.6, -48.6]], stone: 'cobble', turn: 0.78 },
  /* yard of the warehouse, its quay */ { poly: [[-16, 39.8], [62, 39.8], [62, 84.6], [-16, 84.6]], stone: 'sett', turn: 0.3 }, /* the whole quay */ { poly: [[-290, 91], [290, 91], [290, 98.4], [-290, 98.4]], stone: 'cobble', turn: 0 },
  /* place in front of the depot */ { poly: [[121, 12], [150, 12], [150, 42], [121, 42]], stone: 'sett', turn: 0.2 }, /* foreyard of the cinema */ { poly: [[46, -26], [74, -26], [74, -21], [46, -21]], stone: 'slab', turn: 0.78 },
];
/** The two neon streets and the avenue still shine all over; in the side streets, the lanes and on the quay the stones have begun to dry, and puddles are left. */
const film = (x: number, z: number) => { const neon = Math.min(x < -14 ? Math.abs(z + 42) : 99, x > -34 ? Math.abs(z + 18) : 99), n = noise(x / 15, z / 15, 41); return Math.max(1 - 0.10 * (n + 1) - smoothstep(6, 13, neon), 0.78 - 0.16 * n - smoothstep(5, 11, Math.abs(x + 24)), 0.30 + 0.24 * n); };
/** Puddles that stay behind where the stones have dried: one every few metres along the streets, never in a row. */
const left = (): [number, number, number, number][] => { const o: [number, number, number, number][] = []; for (const [ax, az, bx, bz, half] of [[-240, -42, -30, -42, 3.4], [-18, -18, 240, -18, 3.4], [-24, -120, -24, 86, 3.6], [-121, -126, -121, 88, 3], [118, -126, 118, 88, 3], [-250, -128.4, 250, -128.4, 2.4], [-112, 32, 0, 32, 2.2], [0, 36, 118, 36, 2.2], [-250, 94, 250, 94, 2.6], [-79.9, -120, -79.9, -50, 2.4], [-114, -93.6, -34, -93.6, 0.8], [-114, -78, -34, -78, 0.8], [-10, 48, 58, 80, 9]] as const) { const L = Math.hypot(bx - ax, bz - az), n = Math.round(L / 6.5); for (let i = 0; i < n; i++) { const a = noise(i * 1.7 + ax * 0.31, az * 0.17, 43), b = noise(i * 2.3 + az * 0.29, ax * 0.13, 44), c = noise(i * 3.1 + bx * 0.23, bz * 0.19, 45), t = (i + 0.5 + a * 0.6) / n; if (c < -0.35) continue; o.push([ax + (bx - ax) * t - ((bz - az) / L) * half * b * 1.5, az + (bz - az) * t + ((bx - ax) / L) * half * b * 1.5, 2.0 + 1.5 * (c + 0.4), 0.40]); } } return o; };
export const plan = () => new Town({ sparse: true, dry: 0.035, film, size: SIZE, water: WATER, land, bed: () => -1.6, seed: 37, shores: [{ poly: shore, wide: 2.6 }, { poly: far, wide: 3 }], streets: STREETS, squares: SQUARES, ground: (x, z) => ground(x, z) as never,
  gaps: [], pools: [[-24, -42, 3.4], [-24, -18, 3], [-60, -42, 3.2], [-98, -42, 2.6], [-150, -42, 3], [-196, -42, 2.6], [20, -18, 3], [60, -19, 3.6], [96, -18, 2.6], [118, -18, 3], [160, -18, 3], [206, -18, 2.6], [-24, 10, 2.8], [-24, 60, 3], [-24, -90, 3], [-121, 0, 2.6], [-121, -80, 2.4], [118, 26, 2.8], [118, -70, 2.4], [-79.9, -72, 2.2], [-79.9, -96, 2.6], [-60, -78, 1.4], [-100, -93.6, 1.4], [40, 62, 3], [-10, 88, 3], [60, 90, 3], [-70, 90, 3], [136, 28, 3], [-70, 32, 2], [50, 36, 2.2], [-44, -44, 2.6], [-128, -40, 2.4], [-176, -44, 2.8], [40, -16, 2.6], [78, -20, 2.4], [140, -16, 2.8], [186, -20, 2.6], [-22, -66, 2.6], [-27, 36, 2.6], ...left()] });
