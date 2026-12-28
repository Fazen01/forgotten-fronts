import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import type { Post } from './honkajarvi';
import { Land, Things, noise } from './Land';
import { BIG_SANGARS, dressBig, floorsOf } from './bigwadidress';
import { BASES as CAMPS, FLAGS as OLD, WADI as OLD_WADI, decks as oldDecks, height0, wadi, type Pass } from './wadi';
import { beside, curve, grid, type P2 } from './shapes';
/** Wadi Akarit, the big map: everything of the smaller one stands where it stood. Behind the ridge in the north lies a salt pan, on it a transport plane with six engines that has come down; past the oasis in the south begins a white town inside its own wall, with a caravan inn in the middle of it. The plan behind it is in plans/wadi/big.md. */
export const SIZE = 512, EDGE = [-176, -224, 176, 226] as const, BASES = CAMPS;
/** Up to here the old land is taken as it is, from there on the new one begins. */ const SEAM = [104, 114] as const;

// ------------------------------------------------------------------ the places
/** The salt pan: middle, half sizes, height of the crust. */ export const PAN = { x: 2, z: -172, rx: 92, rz: 41, y: 4.9 } as const;
/** The plane came from the north-west and slid towards the ridge; `yaw` turns its nose there. */ export const GIANT = { x: 3.4, z: -161.6, yaw: -Math.PI / 2 + 0.45 } as const;
/** A place in the measures of the plane: u forwards, v to its right. */ export const atGiant = (u: number, v: number): P2 => { const c = Math.cos(GIANT.yaw), s = Math.sin(GIANT.yaw); return [GIANT.x + u * c + v * s, GIANT.z - u * s + v * c]; };
/** What it has ploughed into the salt, from the far end to its tail. */ export const FURROW = curve([[-46, -236], [-37, -223], [-28, -211], [-19, -201.5], atGiant(-36, 0.4), atGiant(-30, 0)], 6);
/** Basins where the sea of long ago is boiled down by the sun: x, z, half sizes. */ export const BASINS: readonly (readonly [number, number, number, number])[] = [[-62, -170, 8, 5.2], [-62, -157.6, 8, 5.2], [-43.6, -157.6, 8, 5.2]]; const BRINE = PAN.y - 0.13;
/** Roman aqueduct from the mountains to the town of the Romans: from, to. */ export const AQUEDUCT: readonly [P2, P2] = [[50, -234], [104, -112]];
/** The caravan inn. Its great gate looks north, to the square. */ export const INN = { x: 0, z: 167, yaw: Math.PI, floor: 0.15, up: 3.3, roof: 6.3 } as const;
/** Height of the ground in the town. */ const townY = (x: number, z: number) => 5.9 + 0.010 * (z - 165) - 0.006 * x + 0.18 * noise(x / 26, z / 26, 401);
/** Line of the town wall, corner by corner, all the way round. */
export const WALLS: readonly P2[] = [[-9.5, 124], [-50, 126], [-50, 149], [-50, 164], [-50, 205], [-10, 207.5], [36.5, 206], [37.5, 186], [47.5, 170], [55, 157], [55, 143], [55, 126], [4, 124]];
/** Towers stand at its corners and here and there between them. */ export const TOWERS: readonly P2[] = [[-50, 126], [-26, 125], [32, 125], [55, 126], [55, 157], [47.5, 170], [37.5, 186], [36.5, 206], [12, 206.8], [-50, 205], [-50, 187], [-32, 206.2], [-50, 143]];
/** White tombs under the southern wall. */ export const TOMBS: readonly P2[] = [[-40.4, 217.6], [20.6, 219.4]];
/** Gates: middle of the arch, which way out. */ export const GATES: readonly (readonly [number, number, number, number])[] = [[4, 122, 0, -1], [-52, 164, -1, 0], [57, 143, 1, 0]];
/** Where the wall has come down. */ export const BREACHES: readonly P2[] = [[-13, 207.4], [42.5, 178]];
export const FLAGS: Post[] = [{ id: 'giant', name: 'The Fallen Giant', x: atGiant(-10.6, 0)[0], z: atGiant(-10.6, 0)[1], side: 'none', r: 14, pull: 0.8 }, ...OLD, { id: 'inn', name: 'The Caravan Inn', x: INN.x, z: INN.z, side: 'none', r: 14, pull: 0.8, watch: { y: townY(INN.x, INN.z) + INN.up, r: 17, from: townY(INN.x, INN.z) + 2.4, fight: 0.3 } }];

/** Houses of the town and the farms: kind, x, z, which way the front looks (x, z), radius of the level ground. */
export type Lot = readonly [string, number, number, number, number, number];
export const TOWN: readonly Lot[] = ([
  ['funduq', INN.x, INN.z, 0, -1, 16.5], ['bab', 4, 122, 0, -1, 7], ['bab', -52, 164, -1, 0, 7], ['bab', 57, 143, 1, 0, 7],
  // the covered market: three pieces in a row, from the western gate towards the inn
  ['katettu_a', -38.4, 164, 1, 0, 4.6], ['katettu_b', -32.4, 164, 1, 0, 4.6], ['katettu_a', -26.4, 164, 1, 0, 4.6],
  // north-west: two rows between the wall and the market
  ['riad', -39.8, 133.5, 0, 1, 6.6], ['menzel', -27.6, 133.4, 0, 1, 6.2], ['kortteli_a', -16.2, 133.0, 0, 1, 6], ['kortteli_b', -6.2, 133.4, 1, 0, 5], ['kortteli_c', -36.4, 148.4, 0, -1, 6.6], ['dar', -22.2, 148.6, 1, 0, 6.2],
  // north-east: along the street from the eastern gate
  ['dar', 14.4, 133.4, -1, 0, 6.2], ['kortteli_a', 26.4, 133.2, 0, 1, 6], ['riad', 38.6, 133.4, 0, 1, 6.6], ['souk', 27.4, 150.6, 0, -1, 6.2], ['menzel', 41.6, 152.4, 0, -1, 6.2], ['ghorfa', 48.4, 149.6, 1, 0, 1],
  // east of the inn, round the yard of the dyers
  ['kortteli_b', 19.6, 161.6, -1, 0, 5], ['ghorfa', 19.6, 172.4, -1, 0, 5.4], ['kortteli_a', 20.8, 189.6, -1, 0, 6], ['ghorfa', 30.6, 196.6, 0, -1, 5.4],
  // south-west: the bath house, more houses
  ['hammam', -34.6, 179.2, 0, -1, 8.6], ['ghorfa', -20.4, 178.0, 1, 0, 5.4], ['menzel', -39.0, 196.4, 0, -1, 6.2], ['kortteli_c', -25.2, 194.4, 0, -1, 6.6],
  // south of the inn
  ['riad', -3.6, 191.6, 0, -1, 6.6], ['kortteli_b', 9.0, 194.0, -1, 0, 5], ['kubba', 8.4, 203.2, 0, -1, 1], ['ghorfa', -9.6, 199.4, 1, 0, 1],
  // farms outside: among the cactus fields in the west, in the palm gardens in the east
  ['dar', -106, 134.6, 0.5, 1, 6.6], ['ghorfa', -118.4, 141.6, 1, 0.1, 5.4], ['menzel', 128.6, 178.4, -1, -0.2, 6.6], ['ghorfa', 116.4, 186.4, 0.2, -1, 5.4], ['riad', -128, 196, 1, -0.3, 6.8],
] as Lot[]).filter((l) => l[5] !== 1);
/** Rooms that bridge a lane: x, z, turn. */ export const SABATS: readonly (readonly [number, number, number])[] = [[-22.4, 140.6, Math.PI / 2], [20.4, 180.0, Math.PI / 2], [-25.6, 187.6, Math.PI / 2]];
/** Yard of the dyers. */ export const DYERS = { x0: 24.6, x1: 40, z0: 160, z1: 183 } as const;
/** Fields between hedges of prickly pear in the south-west, corner by corner. */
export const CACTUS: readonly P2[][] = [
  [[-160, 126], [-140, 122], [-126, 126]], [[-160, 126], [-163, 146], [-160, 160]], [[-146, 140], [-130, 142]], [[-146, 140], [-148, 156], [-136, 160]], [[-120, 152], [-102, 150], [-88, 153]], [[-88, 128], [-84, 142]], [[-124, 160], [-122, 176], [-108, 180]], [[-104, 166], [-92, 170], [-90, 184]], [[-150, 176], [-134, 178]], [[-164, 176], [-162, 200], [-146, 210]], [[-108, 192], [-94, 198], [-78, 196]], [[-76, 176], [-72, 188]], [[-112, 208], [-92, 214]], [[-74, 130], [-66, 146]], [[-140, 214], [-124, 212]], [[-66, 200], [-62, 214]], [[-80, 152], [-78, 160]],
];
/** Gardens under the palms in the south-east, each inside a low wall of clay: middle, half sizes. */
export const PALMERY: readonly (readonly [number, number, number, number])[] = [[110, 156, 8, 6], [130, 154, 8, 7], [150, 160, 7, 8], [96, 172, 6, 7], [144, 188, 7.5, 7], [112, 202, 8, 6], [88, 196, 7, 7], [134, 206, 8, 5.5], [80, 216, 6, 4.5], [150, 138, 7, 6]];

// ------------------------------------------------------------------ lines
/** The dry river. In the north it is the old one; in the south it turns towards the town and runs along under its wall. */
const TAIL: P2[] = [[88, 106], [97, 114], [100.5, 124], [97, 136], [87, 144], [77, 151], [69, 161], [62.5, 173], [54, 188], [51.5, 204], [54.5, 220], [55, 262]];
export const WADI: P2[] = [...OLD_WADI.filter(([x]) => x < 87), ...curve(TAIL, 8)]; const SOUTH = curve(TAIL, 8);
const track = (p: P2[]) => curve(p, 6), far = (u: number, v: number) => atGiant(u, v);
export const BIG_ROADS: P2[][] = [
  /* from the camps down to the gates of the town */ track([[-152, 4], [-160, 22], [-162, 52], [-158, 84], [-146, 108], [-126, 118], [-104, 121], [-86, 134], [-73, 154], [-62, 163], [-52, 164], [-44, 164]]), track([[152, -4], [160, 16], [163, 46], [160, 78], [150, 104], [134, 122], [116, 131], [98, 133], [84, 136], [70, 141], [57, 143], [46, 143]]),
];
export const BIG_PATHS: P2[][] = [
  /* to the plane: along the edge of the plain round the ends of the ridge */ track([[-146, -10], [-153, -40], [-156, -74], [-149, -102], [-128, -126], [-100, -140], [-70, -148], [-40, -148], [-18, -157], far(-10.6, 7)]), track([[146, -18], [155, -44], [157, -76], [149, -104], [126, -126], [100, -138], [72, -150], [44, -160], [24, -166], far(-8, -7)]),
  /* over the ridge */ track([[-46, -108], [-40, -122], [-30, -138], [-14, -150], far(-2, 8)]), track([[66, -106], [58, -122], [42, -140], [26, -150], far(12, -5)]), track([[30, -97], [19, -114], [13, -130], far(20, 0), far(12, 0)]),
  /* round the far side */ track([[-100, -140], [-104, -164], [-96, -188], [-74, -205], [-46, -211], [-29, -212]]), track([[126, -126], [126, -152], [112, -180], [88, -200], [60, -209], [34, -205], [14, -194], far(-24, -3)]),
  /* from the oasis to the northern gate */ track([[28, 108], [20, 113], [11, 116], [4, 119], [4, 128], [4, 138], [2, 148]]), track([[-34, 74], [-46, 92], [-44, 106], [-30, 113], [-12, 115], [4, 118]]),
  /* round the town outside the wall */ track([[-73, 154], [-70, 172], [-66, 194], [-56, 211], [-36, 215], [-13, 214], [12, 215], [34, 216], [50, 217], [66, 212], [74, 200]]), track([[98, 133], [92, 150], [82, 164], [80, 182], [74, 200]]), track([[-13, 214], [-13, 206], [-12.6, 196], [-13, 184]]),
  /* up from the bed of the river through the breach into the yard of the dyers */ track([[84, 171], [72, 172], [62.5, 173], [51, 175.6], [42.5, 178], [35, 178], [27, 180]]),
  /* the streets of the town */ track([[46, 143], [32, 143.4], [18, 144], [2, 145.4], [-10, 146]]), track([[-20, 164], [-15, 160], [-14.6, 150], [-10, 146]]), track([[-15, 160], [-15, 176], [-13, 184], [0, 183], [13.4, 182.4], [20.4, 180], [27, 180]]), track([[16, 150], [15, 164], [14.6, 178], [13.6, 184], [14.4, 196], [14, 203.6], [0, 203.4], [-13, 203]]), track([[-13, 184], [-25.6, 187.6], [-46, 187.8], [-46.4, 172], [-46, 158], [-46, 141], [-28, 140.8], [-17, 140.6], [-6, 140.6], [2, 141]]),
  /* the farms */ track([[-104, 121], [-108, 142], [-112, 160], [-106, 186], [-118, 200], [-100, 206], [-66, 194]]), track([[-158, 100], [-152, 130], [-154, 166], [-140, 186], [-118, 200]]), track([[150, 104], [140, 126], [140, 146], [120, 168], [104, 186], [74, 200]]), track([[140, 146], [160, 172], [158, 196], [124, 214], [98, 210], [74, 200]]),
];
const toTail = beside([SOUTH], 24), toFurrow = beside([FURROW], 14); export const toBigWadi = beside([WADI], 24);
const cross = (() => { const l: P2[] = []; for (let i = 0; i < WALLS.length - 1; i++) l.push(WALLS[i]); return l; })();
/** Inside of the town wall. */ export const inTown = (x: number, z: number) => { let k = false; for (let i = 0, j = cross.length - 1; i < cross.length; j = i++) { const [ax, az] = cross[i], [bx, bz] = cross[j]; if (az > z !== bz > z && x < ((bx - ax) * (z - az)) / (bz - az) + ax) k = !k; } return k; };
const toWall = beside([[...WALLS]], 24);
/** 1 on the salt, 0 off it. */ export const salt = (x: number, z: number) => { const e = Math.hypot((x - PAN.x) / PAN.rx, (z - PAN.z) / PAN.rz) + 0.10 * noise(x / 17, z / 17, 402) + 0.03 * noise(x / 5, z / 5, 403); return 1 - smoothstep(0.90, 1.0, e); };
/** Bed of the river past the oasis, falling a little. */ const bed = grid((x, z) => 1.5 - 0.5 * smoothstep(106, 226, z));
const field = (x: number, z: number) => { const out = Math.max(smoothstep(150, 240, Math.abs(x)) * 5, smoothstep(206, 250, Math.abs(z)) * 6); return out * (0.6 + 0.4 * noise(x / 40, z / 40, 203)); };

// ------------------------------------------------------------------ the land
let made: Pass | null = null;
export function bigwadi(): Pass {
  if (made) return made; const small = wadi(), land = new Land(SIZE, true), r = new Rng(1944), things = new Things(land, r), tracks: Pass['tracks'] = [...small.tracks], n = land.n;
  land.each((x, z, i) => { const k = z > 0 ? smoothstep(SEAM[0], SEAM[1], z) : 0; land.h[i] = lerp(small.land.h[i], height0(x, z), k) + smoothstep(112, 170, Math.abs(z)) * field(x, z); land.surf[i] = z < SEAM[1] ? small.land.surf[i] : 17; if (land.surf[i] === 18) land.surf[i] = 17; land.open[i] = small.land.open[i] * (1 - k); land.firm[i] = small.land.firm[i] * (1 - k); });
  // ---- the salt pan: flat as a table, with a low shore round it
  land.each((x, z, i) => { if (z > -100) return; const e = Math.hypot((x - PAN.x) / PAN.rx, (z - PAN.z) / PAN.rz) + 0.10 * noise(x / 17, z / 17, 402) + 0.03 * noise(x / 5, z / 5, 403); if (e > 1.6) return; land.h[i] = lerp(PAN.y + 0.03 * noise(x / 2.2, z / 2.2, 404), land.h[i], smoothstep(0.93, 1.5, e)); });
  // ---- the ground of the town and round it: level enough for streets
  land.each((x, z, i) => { if (z < 106 || Math.abs(x) > 90) return; const d = inTown(x, z) ? 0 : toWall(x, z); if (d > 23) return; land.h[i] = lerp(townY(x, z), land.h[i], smoothstep(5, 23, d) * smoothstep(106, 114, z) + 1 - smoothstep(106, 118, z)); });
  // ---- the new end of the river, and the furrow of the plane with the salt it has thrown up
  land.each((x, z, i) => { const d = toTail(x, z); if (d > 23 || z < 100) return; const wide = 3.6 + 1.3 * noise(x / 15, z / 15, 251), e = d - wide, b = bed(x, z) + 0.18 * noise(x / 3, z / 3, 252), soft = 2.4 + 1.8 * (0.5 + 0.5 * noise(x / 11, z / 11, 253)); if (e < 0) { land.h[i] = Math.min(land.h[i], b); land.surf[i] = 9; land.open[i] = 1; } else land.h[i] = Math.min(land.h[i], b + (e < 0.9 ? e * 0.5 : 0.45 + (e - 0.9) * (6 / soft))); });
  const plough = (x: number, z: number, i: number) => { const d = toFurrow(x, z); if (d > 9) return; const q = 0.5 + 0.5 * noise(x / 4, z / 4, 405), w = 2.7 + 0.8 * noise(x / 6, z / 6, 406); const y = land.h[i]; if (d < w) { land.h[i] = y - 1.15 + 0.2 * q; land.surf[i] = 3; land.open[i] = 1; } else { land.h[i] = Math.min(y - 1.15 + (d - w) * 1.15, Math.max(y, y + (0.45 + 0.5 * q) * smoothstep(w + 0.6, w + 1.7, d) * smoothstep(w + 5, w + 2.2, d))); } };
  // ---- ways first, then the level places; the bed of the river stays free
  for (const l of BIG_ROADS) tracks.push({ marks: land.road(l.filter((_, i) => i % 3 === 0 || i === l.length - 1).map(([x, z]) => [x, z]), { half: 2.0, grade: 0.26, soft: 3.2, clear: 1.6, surface: 6 }), half: 2.4 });
  for (const l of BIG_PATHS) land.road(l.filter((_, i) => i % 3 === 0 || i === l.length - 1).map(([x, z]) => [x, z]), { half: 1.1, grade: 0.4, soft: 2.3, clear: 1.2, surface: 6 });
  land.each(plough);
  /* where a way runs over the salt it leaves no brown line, only trodden crust */ land.each((x, z, i) => { if (z < -100 && salt(x, z) > 0.5 && land.surf[i] !== 3) land.surf[i] = 18; });
  for (const [, x, z, , , q] of TOWN) land.pad(x, z, q, 0, 0.35); for (const [x, z] of SABATS) land.pad(x, z, 3.2, 0, 0.5); for (const [x, z] of TOWERS) land.pad(x, z, 2.6, 0, 0.4); for (const [x, z] of TOMBS) land.pad(x, z, 4.2, 0, 0.35); land.pad(116, 217.4, 3.4, 0, 0.5); /* a tank stands here */ for (const [x, z] of BREACHES) land.pad(x, z, 5, 0, 0.45); for (const [x, z] of BIG_SANGARS) land.pad(x, z, 2.0, 0, 0.6);
  { const [x, z] = far(0, 0), y = PAN.y; land.around(x, z, 34, (i, d) => { if (d < 30 && land.surf[i] !== 3) land.h[i] = lerp(y, land.h[i], smoothstep(18, 30, d)); }); const [a, b] = atGiant(-21, 0); land.around(a, b, 12, (i, d) => { if (land.surf[i] !== 3) land.h[i] = lerp(y, land.h[i], smoothstep(8, 12, d)); }); }
  for (const [x, z, a, b] of PALMERY) { const y = land.height(x, z) - 0.05; land.around(x, z, Math.hypot(a, b) + 5, (i, _d, dx, dz) => { const e = Math.max(Math.abs(dx) - a, Math.abs(dz) - b); if (toTail(x + dx, z + dz) < 7 || e > 4) return; land.h[i] = lerp(y, land.h[i], smoothstep(-0.5, 4, e)); if (e < 0.4) { land.surf[i] = 5; land.open[i] = 1; } }); }
  // ---- water: what stood in the old map, and the basins of the salt works, a hand deep between low banks
  const tide = (land.tide = new Float32Array(n * n).fill(DRY)); land.each((x, z, i) => { if (z < SEAM[0] && z > -SEAM[0] && small.land.tide) { tide[i] = small.land.tide[i]; land.wet[i] = small.land.wet[i]; } });
  for (const [x, z, a, b] of BASINS) land.around(x, z, Math.hypot(a, b) + 3, (i, _d, dx, dz) => { const e = Math.max(Math.abs(dx) - a, Math.abs(dz) - b); if (e < -0.4) { land.h[i] = BRINE - 0.12; land.wet[i] = 1; land.surf[i] = 9; } else if (e < 1.4) land.h[i] = PAN.y + 0.24 * smoothstep(1.4, 0.6, e) * smoothstep(-0.4, 0.2, e); if (e < 0.6) tide[i] = BRINE; land.open[i] = 1; });
  // ---- what the ground is made of
  land.each((x, z, i) => {
    if (z > -SEAM[0] && z < SEAM[0] + 4 * noise(x / 6, z / 6, 407)) return; const s0 = land.surf[i]; if (s0 === 3 || s0 === 6 || s0 === 9 || s0 === 5 || s0 === 18) return; const dx = land.height(x + 1, z) - land.height(x - 1, z), dz = land.height(x, z + 1) - land.height(x, z - 1), steep = Math.hypot(dx, dz) / 2; if (z < 0) { if (s0 === 4 || s0 === 16) { if (salt(x, z) > 0.4) land.surf[i] = 18; return; } land.surf[i] = salt(x, z) > 0.4 ? 18 : steep > 0.8 ? 4 : 17; return; }
    const g = palms(x, z); land.surf[i] = (inTown(x, z) ? 6 : steep > 0.80 + 0.2 * noise(x / 4, z / 4, 271) ? 4 : g > 0.55 + 0.25 * noise(x / 5, z / 5, 408) ? 5 : noise(x / 15, z / 15, 409) > 0.32 ? 16 : 17) as SurfaceId;
  });
  for (const t of small.things.items) things.items.push({ ...t }); for (const s of small.things.stones) if (Math.abs(s.z) < 108) things.stones.push({ ...s });
  dressBig(land, things); return (made = { land, things, tracks });
}
/** How green the palm gardens are: 1 in their middle. */
export const palms = (x: number, z: number) => { let g = 0; for (const [a, b, u, v] of PALMERY) g = Math.max(g, 1 - smoothstep(0, 9, Math.max(Math.abs(x - a) - u, Math.abs(z - b) - v))); return Math.max(g * 0.9, (1 - smoothstep(4, 11, toTail(x, z))) * smoothstep(108, 122, z) * 0.6) + 0.12 * noise(x / 7, z / 7, 410); };

// ------------------------------------------------------------------ for the bots
const kept = new Map<string, number[]>();
export const decks = (x: number, z: number): readonly number[] => { if (Math.abs(z) < SEAM[0]) return oldDecks(x, z); const k = `${x},${z}`; let l = kept.get(k); if (!l) { l = floorsOf(bigwadi().things.items, x, z); kept.set(k, l); } return l; };
void clamp01;
