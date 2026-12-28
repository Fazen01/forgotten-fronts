import { Rng } from '../core/Rng';
import { clamp, lerp, smoothstep } from '../core/math';
import { DRY, type Tulips } from '../physics/Heightfield';
import { floorsOf, type Floors } from './floors';
import floors from './holland_floors.json';
import type { Post } from './honkajarvi';
import { Land, Things, noise, type Pt } from './Land';
/** The flower fields: Holland, April 1945. x = east, z = south. The British come from the dunes in the west, the Germans hold the little town in the east. The land lies lower than the water: a canal runs along the north on top of its dike, an old sleeper dike divides the fields, and in the south everything is drowned. Made up after the north of Holland, no building is a copy. */
export const SIZE = 640, EDGE = [-178, -118, 172, 128] as const, S = 0, N = Math.PI, E = -Math.PI / 2, W = Math.PI / 2;
/** Heights: the fields are 0. */
export const Y = { canal: 3.0, crest: 3.9, town: 3.9, lake: 2.3, sea: 5.4, sleeper: 2.4, flood: -0.3, ditch: -1.15, drowned: -0.95 } as const;
/** Middle of the ring canal. Beyond the dunes it turns away to the north. */
export const canalZ = (x: number) => -86 + 5 * Math.sin((x + 60) / 58) * smoothstep(136, 112, x) - 80 * smoothstep(-158, -250, x);
/** Middle of the sleeper dike, and where it is open: there the road and the field railway go through. */
export const sleeperX = (z: number) => 4 + 6 * Math.sin(z / 45); export const GAP = { z0: -19, z1: 19 } as const;
/** The low bank between the dry fields and the drowned ones. */
export const bankZ = (x: number) => 57 + 2.5 * Math.sin(x / 38);
export const FARM = { x: -9, z: 94, r: 19 } as const, SHED = { x: 5.3, z: 3 } as const, MILL = { x: -38, z: -62 } as const, GRACHT = { x: 104, half: 4.5, z0: -79, z1: -15.5 } as const, TOWN = { x0: 64, x1: 150, z0: -72, z1: 48 } as const, LOCK = { x: 145, z: -86, half: 4 } as const, /** The brick wall of the town in the south-west: its outer face, from where to where, and the gate where the ditch goes in. */ WALL = { x: 66, z0: 14.5, z1: 46, x1: 84, gate: 36.5 } as const, /** Brick bridge that carries the sleeper dike over the main ditch. */ HEUL = { x: sleeperX(36), z: 36 } as const;
export const FLAGS: Post[] = [
  { id: 'glass', name: 'The Glasshouses', x: -100, z: 15, side: 'uk' }, { id: 'mill', name: 'The Mill', x: MILL.x + 11, z: MILL.z - 7, side: 'none' }, { id: 'shed', name: 'The Bulb Shed', x: SHED.x, z: SHED.z, side: 'none' },
  { id: 'farm', name: 'The Drowned Farm', x: FARM.x + 2, z: FARM.z - 12, side: 'none' }, { id: 'market', name: 'The Market', x: 105, z: 11, side: 'de' }, { id: 'lock', name: 'The Lock', x: 145, z: -73, side: 'none' },
];
export const BASES = { uk: { x: -152, z: -26, yaw: E }, de: { x: 143, z: 66, yaw: W } } as const;
/** Ditches between the fields: line and depth of the floor. The first one is the hidden way: deep enough to walk in with one's head down. */
export const MAIN: Pt[] = [[-90, 40], [-68, 41], [-40, 38.5], [-14, 37], [-1, 36], [18, 36], [30, 36.5], [50, 36.8], [60, 36.5], [66, 36.5]];
export const DITCHES: Pt[][] = [
  [[-126, -45], [-90, -46], [-50, -46.5], [-6, -48.5]], [[14, -52], [40, -52], [62, -50]], [[-76, -44], [-76, -14]], [[-76, 10], [-76, 39]], [[-126, 46], [-104, 45], [-90, 40]], [[-47, 38], [-47, 53]], [[-10, -44], [-10, -22]], [[-10, 22], [-11, 37]], [[17, -50], [17, -22]], [[17, 21], [17, 36]], [[38, 37], [38, 54]],
];
/** Dams with a pipe in them, where one crosses a ditch with dry feet: x, z, half length along the ditch. */
export const DAMS: [number, number, number][] = [[-76, -28, 2], [-76, 24, 2], [-100, -46, 2], [-62, -46.5, 2], [-20, -48, 2], [-58, 40.4, 1.8], [-24, 37.6, 1.8], [34, 36.6, 1.8], [38, -52, 2], [-10, -33, 1.8], [-10.4, 29, 1.6], [17, -36, 1.8], [17, 28, 1.6], [-47, 46, 1.6], [38, 46, 1.6], [-112, 45.5, 1.8]];
/** Roads and tracks: from the dunes through the gap to the town, along the dike, over the drowned land. half = half the width, y = fixed height. */
export const ROAD: Pt[] = [[-150, -24], [-134, -19], [-118, -14], [-96, -11], [-70, -10.5], [-40, -11], [-14, -11.5], [4, -11], [24, -9.5], [42, -4], [50, 0], [58, 2, { y: 1.8 }], [66, 2, { y: Y.town }], [74, 2, { y: Y.town }]];
export const CAUSEWAY: Pt[] = [[-134, 36, { y: 0.4 }], [-116, 58, { y: 0.35 }], [-92, 68, { y: 0.15 }], [-64, 66, { y: 0.1 }], [-40, 68, { y: 0.1 }], [-22, 78, { y: 0.35 }], [-9, 86, { y: 0.45 }], [6, 80, { y: 0.3 }], [28, 72, { y: 0.1 }], [52, 70, { y: 0.1 }], [72, 66, { y: 0.4 }], [86, 58, { y: 2.2 }], [90, 48, { y: Y.town }], [90, 40, { y: Y.town }]];
/** Bulb fields: x0, z0, x1, z1, and which flowers grow there, bed by bed from the west or north. */
export const FIELDS: [number, number, number, number, string][] = [
  [-124, -42, -80, -23, 'yyyyWWWyyyyWWW....rrrrrrppppp'], [-73, -43.5, -49, -15, 'rrrrrrooooyyyyyy'], [-46, -43.5, -13.5, -15, 'vvvvvpppppWWWWvvvvvkkk'],
  [-73, -4, -49, 36, 'rrrrRRRRrrrrRRRR'], [-46, -4, -13.5, 34, 'yyyyyyooooooyyyyyy....'], [21, -48.5, 58, -17, 'ppppprrrrrWWWWkkkkk..'], [21, 12, 58, 33.5, 'WWWWyyyyrrrrvv'], [-73, 44, -50, 53, '....rrrrrrrrrrrr'], [-44, 43, -15, 53, 'WWWWWW'], [18, 41, 35, 53, 'oooooo'],
];
/** Clipped hedges between the fields: from x, z to x, z, 1 = low ones one shoots over. The gaps between the rows are the ways through. Nobody sees through them, but bullets fly through. */
export const HEDGES: [number, number, number, number, 1?][] = [
  /* round the glasshouses */ [-77.8, -8, -77.8, 8], [-77.8, 14, -77.8, 21], [-77.8, 28, -77.8, 37], [-124, -6.5, -108, -5.2, 1], [-126.5, 38, -110, 39.5], [-104, 40, -94, 40],
  /* north polder, west of the old dike */ [-78, -42, -78, -31], [-47.5, -43, -47.5, -33], [-47.5, -28, -47.5, -16], [-73, -14.2, -61, -14.2], [-56, -14.2, -49, -14.2, 1], [-45.5, -14.2, -33.5, -14.2, 1], [-28.5, -14.2, -12.5, -14.2],
  /* south of the road */ [-73, -5, -65, -5, 1], [-60, -5, -50, -5], [-47.5, -4, -47.5, 8], [-47.5, 13, -47.5, 22], [-47.5, 27, -47.5, 35], [-45, -5, -29, -5], [-24, -5, -13, -5, 1], [-12.2, 6, -12.2, 18],
  /* east of the old dike */ [21, -16, 33, -16], [38, -16, 50, -16, 1], [59.6, -47, 59.6, -35], [59.6, -30, 59.6, -18], [39, -48.6, 39, -48.6 + 12], [22, 10.6, 34, 10.6, 1], [39, 10.6, 51, 10.6], [59.6, 13, 59.6, 21], [59.6, 26, 59.6, 33.5], [20, 39.6, 32, 39.6], [40, 39.8, 52, 39.8],
  /* before the drowned land */ [-88, 47, -78, 47], [-48.4, 43, -48.4, 50], [-14, 41.5, -14, 53],
];
/** Shell holes: x, z, radius, depth. */
export const CRATERS: [number, number, number, number][] = [
  [-66, -30, 2.4, 0.9], [-56, -22, 1.9, 0.7], [-36, -32, 2.6, 1.0], [-26, -22, 2.0, 0.8], [-19, -36, 1.8, 0.7], [-62, 6, 2.5, 0.95], [-54, 20, 2.0, 0.8], [-66, 26, 1.8, 0.7], [-38, 6, 2.2, 0.85], [-26, 21, 2.7, 1.0], [-20, 4, 1.9, 0.75], [-36, 27, 1.9, 0.7], [30, -40, 2.3, 0.9], [44, -28, 2.6, 1.0], [52, -40, 1.8, 0.7], [28, -24, 1.9, 0.75], [30, 20, 2.4, 0.9], [46, 25, 2.1, 0.8], [40, 2, 2.0, 0.7], [30, 3, 2.4, 0.9], [52, -8, 2.2, 0.8], [-90, -30, 2.2, 0.85], [-108, -34, 1.9, 0.7], [-80, 44, 1.8, 0.7], [-100, 34, 1.7, 0.6], [12, -26, 2.1, 0.8], [-6, 22, 2.0, 0.75], [-120, -20, 2.4, 0.9], [64, -22, 2.0, 0.8], [8, 28 - 58, 1.8, 0.7],
];
/** Petals. R = red with yellow flames, k = nearly black violet, dot = heads already cut off. */
const PETAL: Record<string, [number, number, number]> = { r: [205, 22, 18], y: [246, 196, 20], W: [240, 236, 224], p: [236, 112, 146], o: [240, 104, 20], v: [128, 58, 168], k: [70, 18, 62], R: [222, 60, 24], '.': [60, 110, 50] };
export interface Holland { land: Land; things: Things; tulips: Tulips }
let made: Holland | null = null;
const box = (x: number, z: number, x0: number, z0: number, x1: number, z1: number) => Math.hypot(Math.max(x0 - x, 0, x - x1), Math.max(z0 - z, 0, z - z1));
/** Height across the ring dike: q = distance from the middle of the water. Tow path below the crest on the water side, a cart road on the crest, a slope to the fields. */
const ring = (q: number) => q < 7.5 ? Y.canal - 1.12 * smoothstep(7.5, 4.8, q) - 0.02 : q < 10.6 ? lerp(Y.canal - 0.02, 3.38, smoothstep(7.5, 8.6, q)) : q < 16 ? lerp(3.38, Y.crest, smoothstep(10.6, 11.8, q)) : Y.crest * (1 - smoothstep(16, 26.5, q));
const line = (p: Pt[], x: number, z: number) => { let d = 1e9; for (let i = 0; i + 1 < p.length; i++) { const [ax, az] = p[i], dx = p[i + 1][0] - ax, dz = p[i + 1][1] - az, t = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz), 0, 1); d = Math.min(d, Math.hypot(x - ax - dx * t, z - az - dz * t)); } return d; };
/** Ridge of the dunes, from the plain in the east up to the west. */
const dunes = (x: number, z: number) => { const k = smoothstep(-128, -176, x + 6 * noise(z / 26, 3.3, 41)); return k * (3.2 + 2.6 * noise(x / 24, z / 30, 42) + 1.5 * noise(x / 11, z / 13, 43) + 3.5 * smoothstep(-172, -205, x)) + 0.25 * k * noise(x / 4, z / 4, 44); };
function shape(): Land {
  const land = new Land(SIZE, true), tide = (land.tide = new Float32Array(land.n * land.n).fill(DRY)); const dunesHere = (x: number) => x < -120;
  land.each((x, z, i) => {
    const q = z - canalZ(x), a = Math.abs(q), wob = 0.10 * noise(x / 7, z / 7, 2) + 0.05 * noise(x / 2.6, z / 2.6, 3); let y = wob * 0.6, s = 5, w: number = DRY;
    /* drowned land in the south, down to a far dike */ const b = z - bankZ(x), south = smoothstep(2, 7, b) * smoothstep(-128, -118, x + 4 * noise(z / 14, 1, 7)), far = smoothstep(204, 214, z); if (south > 0) { y = lerp(y, Y.drowned + 0.30 * noise(x / 17, z / 13, 8) + 0.10 * noise(x / 5, z / 5, 9), south * (1 - far)); if (z > 214) y = 3.2 * smoothstep(214, 222, z) * smoothstep(238, 230, z); if (south > 0.05 && z < 216) { w = Y.flood; } }
    /* the low bank */ if (Math.abs(b) < 5.5 && x < 64) y = Math.max(y, lerp(b > 0 ? Y.drowned : 0, 0.75 + wob, smoothstep(5.5, 1.6, Math.abs(b))));
    /* dunes */ if (dunesHere(x)) y += dunes(x, z);
    /* ring dike and canal: the dunes stand higher than the dike and slope down to it */ const cut = Math.max(0, y - 3.4) * smoothstep(8, 24, a), r = ring(a); if (a < 26.5) { y = Math.max(r, x < -120 ? Math.min(y, r + cut + Math.max(0, y) * smoothstep(12, 26, a)) : Math.min(y, r)); if (a < 10) y = r; } if (a < 8.4) { w = Y.canal; if (a < 7.4) s = 9; }
    /* sleeper dike */ if (z > -66 && z < 60) { const d = Math.abs(x - sleeperX(z)), open = smoothstep(GAP.z0 - 5.5, GAP.z0, z) * smoothstep(GAP.z1 + 5.5, GAP.z1, z); if (d < 8) y = Math.max(y, (Y.sleeper * smoothstep(8.0, 1.9, d) + wob * 0.5) * (1 - open)); }
    /* the raised ground of the town, the sea dike, the lake */ const T = box(x, z, TOWN.x0 + 8, TOWN.z0, 200, TOWN.z1 - 6), T2 = box(x, z, 122, 40, 200, 84), wall = smoothstep(11.5, WALL.z0 + 1, z) * smoothstep(WALL.x1 + 5, WALL.x1 - 1, x), up = lerp(Math.max(smoothstep(8.5, 0.5, T), smoothstep(9, 0, T2) * 0.82), x >= WALL.x + 1 && z <= WALL.z1 - 1 ? 1 : 0, wall); /* by the wall the fields go up to its foot, and the yards begin right behind it */ if (up > 0 && a >= 10.5) y = lerp(Math.max(0, y), Math.max(y, Y.town), up);
    const e = x - (161 + 3 * Math.sin(z / 60) + 14 * smoothstep(96, 190, z) - 10 * smoothstep(-120, -220, z)), sea = Math.abs(e); if (e > -11 && a >= 10.5) { y = Math.max(e < 0 ? y : -9, Y.sea * smoothstep(10.5, 2.4, sea)); if (e > 2.4) y = Math.max(lerp(Y.sea, 0.6, smoothstep(2.4, 13, e)), 0.6 - 0.05 * (e - 13)); } if (e > 4) { if (a < 10.5) y = Math.min(y, 1.6 - 0.04 * e); w = Y.lake; if (e > 10) s = 9; }
    /* the canal of the town */ const g = box(x, z, GRACHT.x - GRACHT.half, GRACHT.z0 - 6, GRACHT.x + GRACHT.half, GRACHT.z1); if (g <= 0.5) { y = Y.canal - 1.1; w = Y.canal; s = 9; }
    /* the lock: level ground on both sides of walls that go straight down, deep water between them */ const l = Math.abs(x - LOCK.x); if (l < 40 && a < 22) { if (a <= LOCK.half + 0.2 && l < 34) { y = 1.6; s = 9; w = x < LOCK.x + 9 ? Y.canal : Y.lake; } else if (l <= 17.2 && a < 14) y = Math.max(y, 4.2); else if (x < LOCK.x && a > 10.5) y = Math.max(y, lerp(y, 4.2, smoothstep(24, 17, l) * smoothstep(20, 14, a))); }
    land.h[i] = y; land.surf[i] = s; tide[i] = w;
  });
  /* the farm on its mound */ land.around(FARM.x, FARM.z, FARM.r + 8, (i, d) => { land.h[i] = Math.max(land.h[i], lerp(0.45, -1.1, smoothstep(FARM.r, FARM.r + 6.5, d))); });
  /* a round shoulder of the dike for the mill */ land.around(MILL.x, MILL.z, 15.5, (i, d) => { land.h[i] = Math.max(land.h[i], Y.crest * smoothstep(15.5, 8.6, d)); });
  /* ditches, the one to creep along and the small ones */ const dams = DAMS.map(([x, z, r]) => ({ x, z, r })), dig = (p: Pt[], floor: number, half: number, soft: number) => land.each((x, z, i) => { if (x < -132 || x > 66 || z < -62 || z > 60) return; const d = line(p, x, z) + 0.18 * noise(x / 3, z / 3, 12); if (d > half + soft) return; for (const m of dams) if (Math.hypot(x - m.x, z - m.z) < m.r + 0.4) return; if (p === MAIN && Math.abs(x - HEUL.x) < 8.3 && Math.abs(z - HEUL.z) > 1.1) return; /* walls of the brick bridge */ if (x > WALL.x) return; const y = lerp(floor, land.h[i], smoothstep(half, half + soft, d)); if (y < land.h[i]) land.h[i] = y; if (d < half + soft * 0.85) tide[i] = Math.max(tide[i], Y.ditch); if (d < half + 0.6) land.surf[i] = 9; });
  for (const p of DITCHES) dig(p, -1.42, 0.45, 2.3); dig(MAIN, -1.55, 1.0, 2.5);
  /* the cellar behind the gate, and its stairs */ land.each((x, z, i) => { if (x >= WALL.x && x <= WALL.x + 16 && z >= WALL.gate - 5.5 && z <= WALL.gate + 1.5) { land.h[i] = -2.1; land.surf[i] = 9; if (x < WALL.x + 5 && Math.abs(z - WALL.gate) <= 1.6) tide[i] = Y.ditch; } });
  /* fields: level, and nothing but flowers on them */ for (const [x0, z0, x1, z1] of FIELDS) land.each((x, z, i) => { const d = box(x, z, x0, z0, x1, z1); if (d < 1.2 && land.h[i] > -0.4 && land.h[i] < 0.5) { land.h[i] = lerp(land.h[i], 0.04, smoothstep(1.2, 0, d)); if (d === 0) land.surf[i] = 8; } });
  for (const [x, z, R, d] of CRATERS) { land.crater(x, z, R, d); land.around(x, z, R * 1.25, (i, q) => { if (land.surf[i] === 8 && q > R * 0.6) land.surf[i] = 3; }); }
  land.road(ROAD, { half: 2.3, soft: 2.4, grade: 0.26, surface: 6 }); land.road(CAUSEWAY, { half: 2.0, soft: 3.2, grade: 0.24, surface: 6 });
  /* what the ground is made of */ land.each((x, z, i) => {
    if (land.surf[i] === 8 || land.surf[i] === 9) return; const y = land.h[i], w = tide[i], q = z - canalZ(x), a = Math.abs(q), on = land.surf[i] === 6;
    if (w > DRY && y < w - 0.12) { land.surf[i] = 9; return; } if (on) { if (x > 60 && y > 3) land.surf[i] = 11; return; }
    if (a > 11.6 && a < 14.4 && x < 128 && x > -128) land.surf[i] = 6; /* cart road on the crest */
    if (x < -128 + 7 * noise(z / 9, 2, 13)) land.surf[i] = noise(x / 13, z / 13, 14) > 0.05 && y > 2.5 ? 7 : 10;
    if (x > TOWN.x0 + 7 && x < 153 && z > -70 && z < 46 && y > 3.7 && y < 4.4) land.surf[i] = 11;
    if (Math.abs(x - sleeperX(z)) < 0.8 && y > 1.6 && z > -60 && z < 55) land.surf[i] = 6; /* trodden path on the sleeper dike */
  });
  land.clear((x, z) => (land.surf[land.index(x, z)] === 8 || land.surf[land.index(x, z)] === 11 ? 1 : 0)); return land;
}
/** The flowers bed by bed, half a metre to a dot. The colours run a little over the edge of the field, so that nothing dark shows there. */
function flowers(land: Land): Tulips {
  const x = -130, z = -60, w = 200, d = 124, turn = sleeperX(0), data = new Uint8Array(w * 2 * d * 2 * 4), r = new Rng(77); for (const [x0, z0, x1, z1, plan] of FIELDS) {
    const west = x0 < turn, beds = Math.floor((west ? x1 - x0 : z1 - z0) / 1.5) + 2; for (let j = Math.floor((z0 - 1 - z) * 2); j < (z1 + 1 - z) * 2; j++) for (let i = Math.floor((x0 - 1 - x) * 2); i < (x1 + 1 - x) * 2; i++) { if (i < 0 || j < 0 || i >= w * 2 || j >= d * 2) continue; const px = x + (i + 0.5) / 2, pz = z + (j + 0.5) / 2, bed = clamp(Math.floor(((west ? px - x0 : pz - z0) / (beds * 1.5)) * plan.length), 0, plan.length - 1), k = plan[bed], [cr, cg, cb] = PETAL[k], o = (j * w * 2 + i) * 4, v = 0.90 + 0.16 * noise(px / 5, pz / 5, 31) + r.range(-0.05, 0.05), along = west ? pz : px, stray = k === 'R' ? r.next() < 0.45 : false;
      data[o] = clamp((stray ? 246 : cr) * v, 0, 255); data[o + 1] = clamp((stray ? 180 : cg) * v, 0, 255); data[o + 2] = clamp((stray ? 40 : cb) * v, 0, 255); const inside = px > x0 && px < x1 && pz > z0 && pz < z1 && land.surf[land.index(px, pz)] === 8, thin = noise(px / 3.1, pz / 3.1, 32) > 0.80; data[o + 3] = !inside || thin ? 0 : k === '.' ? 128 : 255; void along; }
  } return { x, z, w, d, data, turn };
}
/** How wide the houses of the rows are, along the street. */
export const WIDE: Record<string, number> = { pand_a: 6.2, pand_b: 5.2, pand_c: 6.6, pand_d: 5.4, pand_e: 7.0, pand_f: 5.6, pand_g: 6.0, cafe: 7.4, hoekhuis: 7.0 };
type Put = (n: string, x: number, z: number, yaw?: number, y?: number) => void;
/** The little town behind its canal: rows of narrow houses, wall to wall. */
function town(put: Put) {
  const FE = Math.PI / 2, FW = -Math.PI / 2, row = (names: string, line: number, from: number, yaw: number) => { let p = from; for (const n of names.split(' ')) { if (+n) { p += +n; continue; } const k = n.length === 1 ? 'pand_' + n : n, w = WIDE[k]; if (Math.abs(Math.sin(yaw)) > 0.5) put(k, line, p + w / 2, yaw, Y.town); else put(k, p + w / 2, line, yaw, Y.town); p += w + 0.02; } };
  row('c a e b 3 d g f', 90.2, -62, FE); row('f b c a 3.4 e d g', 117.8, -62, FW); /* along the canal of the town */
  row('cafe', 86, -12.6, FE); row('g d b', 86.5, 7.2, FE); row('c a e', 125.5, -5, FW); row('b e 3.2 a d', 32.4, 90.6, N); /* round the market */
  put('waag', 104, -8.6, S, Y.town); put('kerk', 138.6, 30, S, Y.town);
  put('hoekhuis', 74.5, -6, FW, Y.town); put('pand_e', 74.5, 10.5, FW, Y.town);
}
/** Floors over the ground: mill, shed, farm, weigh house, tap room, bridges, the yard over the cellar. Written by tests/holland_floors.test.ts. */
export const decks = floorsOf(floors as Floors);
/** Good ways to a flag: which one, how much it is wanted, then the places one passes (x, z and, on upper floors, the height). Without them everybody takes the road. */
export const WAYS: [string, number, ...(readonly [number, number, number?])[]][] = [
  /* glasshouses: along the road, by the ditch behind them, over the dune side, from the drowned land */ ['glass', 1, [-70, -10], [-84, -11]], ['glass', 1.2, [-62, 41], [-84, 41.4], [-97, 34]], ['glass', 1, [-76, 24], [-84.2, 30]], ['glass', 0.8, [-104, -40], [-104, -12]],
  /* the mill: over the crest of the dike from both sides, up out of the fields, along the tow path */ ['mill', 1, [-112, -72], [-72, -69.5]], ['mill', 1.2, [-108, -79], [-74, -79], [-46, -76.5]], ['mill', 1.1, [-62, -46.5], [-52, -57]], ['mill', 1.1, [5.6, -40], [4, -62], [-12, -69]], ['mill', 0.9, [-20, -48], [-16, -58]], ['mill', 0.9, [30, -72], [8, -72]],
  /* the shed: through the gap, over the old dike and the plank bridge into the upper floor, between the hedges */ ['shed', 1, [-30, -10], [-12, -8.6]], ['shed', 1.5, [8.4, 32, 2.4], [7.05, 24.6, 2.4], [7.05, 8, 4.1]], ['shed', 1.1, [-24, 37.6], [-12.4, 26], [-4, 18]], ['shed', 1, [6, -30, 2.4], [5, -22]], ['shed', 1, [34, 3], [20, 1]], ['shed', 1.1, [17, 28], [14, 18]],
  /* the farm: the causeway from both ends, out of the orchard, over the bank */ ['farm', 1, [-92, 68], [-40, 68], [-22, 78]], ['farm', 1, [52, 70], [28, 72], [6, 80]], ['farm', 1.2, [-47, 53], [-46, 66], [-34, 84], [-27, 90]], ['farm', 1, [38, 54], [24, 70], [10, 88]],
  /* the market: the gate, the ditch and the cellar under the yard, the quays, the causeway, the back of the eastern row */ ['market', 0.9, [50, 0], [66, 2], [80, 1]], ['market', 1.7, [40, 36.6], [60, 36.5], [72, 36.5, -1.35], [81, 36.5], [88, 40]], ['market', 1.2, [80, -72], [96.6, -62], [97, -22]], ['market', 1.1, [112, -66], [111.6, -24]], ['market', 1, [72, 66], [88, 52], [87, 40]], ['market', 0.9, [124.5, -60], [124.6, -14], [121, -8]],
  /* the lock: the dike road over the drawbridge, the far bank and over the gates, the sea dike */ ['lock', 1, [84, -72], [113, -71.4], [124, -76]], ['lock', 1.3, [60, -101], [112, -101], [135, -95], [135.2, -86, 4.4], [136, -76, 4.2]], ['lock', 1, [160.6, 20], [161, -40], [156, -70]], ['lock', 0.9, [124.5, -40], [126, -64]],
];
/** Everything small. F turns a front towards a direction. */
function clutter(things: Things, land: Land) {
  const put = (n: string, l: (readonly number[])[]) => things.put(n, l), F = Things.face, at = (n: string, x: number, z: number, yaw: number, y: number) => things.add(n, x, z, yaw, { y }), g = (x: number, z: number) => land.height(x, z), H = Math.PI / 2; for (const [x, z, R] of [[-160, -36, 6.5], [-163, -20, 6.5], [-143.6, -34.4, 3.5], [-146.4, -14.6, 3.5]]) land.pad(x, z, R);
  /* the field railway from the glasshouses past the shed to the edge of the town, with tubs on it */ for (let x = -81; x < 34; x += 5) at('smalspoor', x, -6.2, 0, 0.02 + Math.max(0, g(x, -6.2) - 0.05)); for (const [x, l] of [[-79.4, 1], [-77.2, 0], [-41, 1], [-38.8, 1], [-4, 1], [-1.8, 0], [0.4, 1], [28.2, 0]]) at(l ? 'lorrie_a' : 'lorrie_b', x, -6.2, 0, Math.max(0, g(x, -6.2) - 0.05));
  /* heaps of heads cut off the tulips, at the ends of the fields */ put('hoop_r', [[-52, -12.8, 0.1], [-22.5, 14.6, 0.4], [-47, 32.6, 1.2], [16.6, 14.6, 0.3], [23, 36.2, 0.2], [-101.5, 28.6, 0.7]]); put('hoop_g', [[-4.2, 15.4, 0.2], [-70.6, -12.8, 0.2], [-60, 43.2, 0.1], [55.2, 9.6, 0.4], [-101, 3.4, 1.4]]); put('hoop_p', [[-30.6, -12.7, 0.3], [-11, 13.8, 1.1], [19.4, -14.4, 0.2], [36.4, -14.2, 0.1], [-103.4, 20.8, 1.2]]); put('hoop_w', [[13.2, 16.8, 0.8], [-14, -12.4, 0.2], [35.4, 35 - 25, 0.1], [-26, 41.5, 0.1]]);
  /* crates of bulbs in stacks: cover in the open */ put('kratten_a', [[-10.4, 10.6, 0.2], [-14.8, -1.2, 1.5], [21.6, -8, 1.3], [-18, -9.8 - 3.2, 0.1], [-35, -7.9, 0.1], [-54, -7.9, 0.05], [31, 9.2, 0.2], [44.6, 8.8, -0.1], [-101, 9.8, 1.2], [-103.6, 12, 1.4], [-84.4, 11.8, 0.2], [-62.6, 38.6, 0.2], [50.6, -13.6, 0.1], [-88, -14.6, 0.1]]); put('kratten_b', [[-8.6, 11.8, 0.3], [20.8, 3.6, 1.5], [-12.4, 2.8, 1.6], [-101.8, 24.6, 1.5], [-57.8, -3.1, 0.1], [28.4, -14.1, 0.1], [51.8, 10.6, 0.05]]); put('kratten_c', [[-13.2, 9.4, 0.4], [22.8, 11.2 - 4, 0.8], [-42.4, -8, 0.3], [-97.2, 11.6, 0.9], [-105, 4.6, 0.2], [-67, -7.8, 0.3], [40, -14.4, 0.4], [-28.8, 42.4, 0.7], [58, 8.6, 0.3]]);
  /* the glasshouses */ at('ketelhuis', -112.4, -0.6, S, 0.02); put('koudebak', [[-114, 29.2, 0], [-107.4, 29.2, 0], [-114, 32.4, 0], [-107.4, 32.4, 0], [-102.6, 35.4, H]]); put('drums', [[-107.2, 2.2, 0.4]]); put('bloemkar', [[-101.6, 17.8, 0.5], [-9.4, -8.6 - 5.2, 0.2], [112.6, 18.4, 1.3], [97.2, 19.4, 2.7]]); put('polkupyora', [[-107.9, -1.6, H], [-12.6, -2.4, H]]); put('tynnyri', [[-104.9, 7.4, 0], [-104.7, 24.4, 0], [-84.6, 13.4, 0]]);
  /* white gates on the dams between the fields */ for (const [x, z, a] of [[-76, -28, H], [-76, 24, H], [-62, -46.5, 0], [-20, -48, 0], [38, -52, 0], [-10, -33, H], [17, -36, H], [17, 28, H], [-58, 40.4, 0], [-24, 37.6, 0], [34, 36.6, 0], [-47, 46, H], [38, 46, H], [-10.4, 29, H]] as const) put('hekje', [[x, z, a]]);
  /* the farm */ put('hooiberg', [[5.4, 102.2, 0.1]]); put('lanta', [[-24.6, 88.2, 0.4]]); put('maitolaituri', [[-13.6, 80.2, F(0, -1) + Math.PI]]); put('pyykit', [[-23.6, 100.4, 1.35]]); put('heinakuorma', [[-15.4, 84.4, 0.3]]); put('koirankoppi', [[0.6, 86.2, -0.5]]); put('kasvimaa', [[2.6, 90.6, 1.4]]); put('polkupyora', [[-5.4, 88.1, 0.05]]); put('sandbags', [[-1.4, 80.4, -0.2], [-17.6, 79.4, 0.3], [-26.4, 93, 1.5], [7.4, 91.6, -1.4]]); put('kratten_a', [[-3, 84.8, 0.5], [-21, 84.6, 1.2]]); put('kratten_b', [[-10.6, 84.6, 0.1]]); put('fence_m', [[-19, 111.4, 0.1], [-15.8, 111.6, 0], [-3, 111.6, 0], [0.2, 111.4, -0.1]]);
  /* on the water */ const boat = (x: number, z: number, a: number, w: number) => at('punter', x, z, a, w - 0.12); boat(-32, 72.4, 0.5, Y.flood); boat(9.6, 86.6, 1.1, Y.flood); boat(-29.4, 97.6, 1.5, Y.flood); boat(36, 88, -0.4, Y.flood); boat(100.9, -28.5, H + 0.03, Y.canal); boat(100.9, -57, H, Y.canal); boat(107.2, -44, H - 0.04, Y.canal); boat(MILL.x + 15, canalZ(MILL.x + 15) + 6.4, -0.05, Y.canal); boat(74, canalZ(74) + 6.2, 0.1, Y.canal); boat(-88, canalZ(-88) - 6.4, 0, Y.canal); boat(118, canalZ(118) + 6, 0.02, Y.canal);
  at('steiger', 7.6, 82.6, -0.35 + H, 0.12); at('steiger', MILL.x + 9.4, canalZ(MILL.x + 9.4) + 6.2, H, Y.canal + 0.42); at('steiger', 71, canalZ(71) + 6.2, H, Y.canal + 0.42); at('loopplank', MILL.x - 15.6, canalZ(MILL.x - 15.6) + 7.8, H + 0.06, Y.canal + 0.62);
  /* the mill and the dike */ put('sandbags', [[MILL.x + 14.5, -58.6, 0.2], [MILL.x + 15.2, -69.4, 1.3], [MILL.x - 14.6, -60.4, -0.4], [6, -60, 1.5], [1.5, -60.4, 1.6], [58, -71.4, 1.5], [-88, -68.4, 1.4]]); put('kratten_c', [[MILL.x + 5, -47.4, 0.3], [MILL.x + 13.6, -72.4, 0.2]]); put('kratten_a', [[MILL.x + 17.4, -65.4, 1.4], [MILL.x - 11.6, -70.4, 0.3]]); put('heinakuorma', [[-13.4, -70.6, 0.2]]); 
  /* the far bank of the canal, the dike and the meadows: something to lie behind every few steps */ put('haystack', [[-66, -99, 0.2], [-31, -98.6, 1.1], [21, -97.4, 0.4], [37, -91, 0.8], [83, -94, 0.3], [104, -99.4, 1.2]]); put('sandbags', [[-52, -98, 0.1], [-40, -91.6, 0.2], [-20, -95, -0.2], [16, -89, 0.3], [28, -92, -0.2], [44, -90, 0.1], [92, -98, 0.2], [96, -90.4, -0.1], [112, -94, 1.4], [20, -69.8, 1.5], [36, -70.4, 1.6], [-107, -71.4, 1.5], [-74, -67.4, 1.5], [-101, -78.6, 0.3], [139.6, -47, 0.2], [140.4, -33, 0.1], [139, -21, 0.4]]); put('kratten_a', [[24, -70.6, 0.2], [-78.6, -77.6, 0.4], [106, -92.6, 0.9]]); put('kratten_b', [[42, -71.4, 1.1], [-106, -64, 0.2], [-58, -100.6, 0.3]]); put('hooiberg', [[143, -39.6, 0.2]]); put('haystack', [[-101, -27, 0.4], [-112, -23.4, 1.2], [140.6, -54, 0.6], [-124, 91, 0.3]]); put('sandbags', [[-95, -31.4, 0.3], [-105.4, -33, 1.4], [-117, -29.4, 1.3], [-128, 95.4, 1.2], [-61.4, -34, 0.2], [-30.4, -33.4, 0.1], [-62.6, 15, 0.1], [-30.4, 15.6, 0.2], [-29, 21, 1.4], [-128, 57, 1.5], [14.6, 77, 0.2]]);
  /* before the town: the gun at the gate, wire, the barricade */ put('pak40', [[69.4, 3.7, F(-1, -0.1)]]); put('hylsyt', [[72.4, 5.2, 0.4]]); put('sandbags', [[66.1, 5.3, H], [66.6, 9.8, 1.4], [67.2, -5.6, 1.5], [69.6, -11.6, 1.6], [70.6, 21, H], [70.4, 32.4 - 4, H], [71, -30, 1.5], [71, -44, 1.6]]); put('barrikadi', [[80.8, 3.4, H]]); put('kniferest', [[60, 5.6, 1.4], [61.4, -2.6, 1.7], [55.6, 6.8, 1.2]]); put('wire', [[61.4, -12, 1.4], [61.2, -16.2, 1.6], [60.6, 14.6, 1.6], [61, 18.8, 1.5]]); put('hedgehog', [[57.8, 0.6, 0.4], [59.2, 3.4, 1.2]]);
  /* streets, quays and the market */ put('lyhty', [[98, -60.6, 0], [98, -31.4, 0], [98, -13.8, 0], [110, -62.5, 0], [110, -39.6, 0], [110, -14.6, 0], [93.6, 4.4, 0], [118.2, 14.6, 0], [107, 25.4, 0], [84.6, 27.2, 0], [122.4, 23.2, 0], [130.6, -66, 0], [76, 0, 0]]); put('penkki2', [[97.9, -49.4, H], [110.1, -53, -H], [110.1, -22.8, -H], [108.8, 1.4, 0], [94, 14.6, H]]); put('pyora', [[95.9, -40.6, H], [112.2, -29.6, H], [92, -14.4 + 9.6, H], [118.6, 6.8, H]]); at('pomp', 112.2, 5, 0, Y.town - 0.02); put('kraam', [[97.4, 11.6, H], [97.4, 15.4, H], [101.6, 20.8, N], [113.8, 12.8, -H]]); put('kratten_a', [[95.4, 7.6, 1.5], [103, 5.8, 0.2], [109.6, 17, 0.5], [116.4, -9.6, 1.5], [83.2, -33.6, 0.4], [90, 43.4, 0.3], [122, -36.4, 1.4]]); put('kratten_b', [[100.2, 1.8, 0.3], [113, 22, 0.1], [92.6, 25, 0.8], [83.4, -44, 1.5]]); put('kratten_c', [[108.6, 7.4, 0.2], [116.4, 19.4, 0.8], [96.2, -8.4, 0.4], [111.8, -10.4, 1], [96.2, -65.6, 0.3]]);
  put('sandbags', [[98, -13.4 + 4.6, 1.4], [104, -2.6, 0.05], [111.4, -3, 0.8], [96.6, -70.2, H], [112.2, -68.2, 1.4], [104.6, 23.6, 0.1], [118, 11.6, H], [97.4, -41.4, H], [110.6, -31, H], [83.6, 42.6, 0.1], [73.6, 43.4, 0.1]]); put('nest', [[101.2, 8, F(-1, 0.1)], [88.2, 1.6, F(-1, 0)]]); put('kasa1', [[122.4, -14.2, 0.3], [82.8, 25.6, 0.4]]); put('drums', [[124.2, 45.4 - 4, 0.3]]);
  /* the churchyard */ for (let i = 0; i < 8; i++) for (const z of [40.4, 43.6]) { const x = 129 + i * 2.7 + (z > 42 ? 0.7 : 0); if (Math.hypot(x - 143, z - 46) < 2.6) continue; put(i % 3 === 1 ? 'grave_iron' : 'grave_stone', [[x, z, 0.06 * (i % 3) - 0.05]]); }
  /* the lock */ put('sandbags', [[127.4, -74.6, 1.2], [152.6, -74.2, -0.5], [139.6, -69.6, 0.1], [140.6, -97, 0.2], [150.4, -96.6, -0.2], [160.6, -72, 0.4], [161, -98.6, -0.4]]); put('kratten_a', [[147.8, -78.6, 0.2], [141.4, -76.6, 1.4]]); put('kratten_b', [[143.4, -69.4, 0.4]]); put('kratten_c', [[137.6, -93.4, 0.3], [152.2, -92.8, 1]]); put('drums', [[150.6, -69.6, 0.2]]); put('penkki2', [[129, -73.4, -H]]);
  /* camps */ put('teltta_uk', [[-160, -36, F(1, 0.3)], [-163, -20, F(1, 0)]]); put('varasto_uk', [[-152, -41, 0.4], [-157.6, -13.6, 1.2]]); put('jeep', [[-143.6, -34.4, F(1, 0.5)], [-146.4, -14.6, F(1, -0.3)]]); put('fieldkitchen', [[-150, 128 - 134, 0.6]]); put('radio', [[-148.6, -38.4, 0.3]]); put('drums', [[-160.4, -8, 0.3]]); put('maptable', [[-155.4, -30.4, 0.3]]); put('sandbags', [[-134, -28, H], [-133.4, -11.6, 1.4], [-128, -40, 1.7], [-130.6, 18, 1.4], [-134.6, 30, 1.6]]);
  put('tent_su', [[150, 74, F(-1, -0.2)], [152, 62, F(-1, 0.1)]]); put('crate_supply', [[140, 74.6, 0.2], [146.8, 58.6, 1.2], [74.2, 5.4, 0.4], [107, -2.2, 0.2], [138, -68, 0.2]]); put('fieldkitchen', [[145.4, 77.4, 0.5]]); put('maptable', [[149, 68, 0.4]]); put('sandbags', [[128.6, 58, H], [131, 72.6, 1.2], [138, 53.6, 0.1]]);
}
export function holland(): Holland {
  if (made) return made; const land = shape(), things = new Things(land, new Rng(1945)), put = (n: string, x: number, z: number, yaw = S, y = land.height(x, z)) => things.add(n, x, z, yaw, { y });
  /* water works */ put('sluis', LOCK.x, LOCK.z, S, 4.2); put('sluiswachter', 133.6, -72.8, S, 4.15); put('ophaalbrug', GRACHT.x, -71.4, S, Y.town); put('boogbrug', GRACHT.x, -36, S, Y.town); put('heul', HEUL.x, HEUL.z, S, 0);
  for (let i = 0; i < 10; i++) { const z = GRACHT.z1 - 3 - 6 * i; put(i === 1 || i === 6 ? 'kadetrap' : 'kade', GRACHT.x - GRACHT.half, z, W, Y.town); put(i === 2 || i === 7 ? 'kadetrap' : 'kade', GRACHT.x + GRACHT.half, z, E, Y.town); } put('kade', 101, GRACHT.z1, N, Y.town); put('kade', 107, GRACHT.z1, N, Y.town);
  put('waterpoort', WALL.x, WALL.gate, S, 0); for (const [z, n] of [[17.5, ''], [23.5, '_b'], [29.5, ''], [43.5, '']] as const) put('stadsmuur' + n, WALL.x, z, E, 0); for (const [x, n] of [[69, ''], [75, '_b'], [81, '']] as const) put('stadsmuur' + n, x, WALL.z1, S, 0);
  put('tjalk', MILL.x - 18, canalZ(MILL.x - 18) + 4.6, 0.06, Y.canal); for (const [x, s] of [[-101, 1], [-3, 1], [58, 1]] as const) put('molentje', x, canalZ(x) - 14.6 * s, S, Y.crest - 0.1);
  put('molen', MILL.x, MILL.z, S, Y.crest);
  town(put);
  put('bollenschuur', SHED.x, SHED.z, S, 0.02); put('loopbrug', SHED.x + 1.75, SHED.z + 7 + 0.02, S, 0.02);
  put('stolp', FARM.x, FARM.z + 3, S, 0.42);
  put('kas_a', -112, 16, S, 0.02); put('kas_b', -92, 23, S, 0.02); put('kas_a', -92, 1, N, 0.02);
  clutter(things, land); return (made = { land, things, tulips: flowers(land) });
}
