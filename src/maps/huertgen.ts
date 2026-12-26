import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import type { Post } from './honkajarvi';
import { Land, Things, noise, type Mark } from './Land';
import type { Bank } from './Trench';
import { dress } from './huertgendress';
import { beside, curve, even, grid, turned, type P2 } from './shapes';
export type { P2 };
/** The Hürtgen Forest, 3 November 1944. The gorge of the little river Kall between two villages: the Americans hold Vossenack on the west ridge, the Germans come from Kommerscheidt on the east ridge. Four levels like the floors of a house: the stream with its bridge and two mills, a lower ledge, an upper ledge, the open ridge. One trail runs past all five flags. The ground is the same for both when it is turned half round; the buildings differ in looks, not in worth. x = east, z = south. The plan behind it, with what was tried and why, is in plans/huertgen. */
export const SIZE = 512, EDGE = [-176, -106, 176, 106] as const;
export const FLAGS: Post[] = [{ id: 'vossenack', name: 'Vossenack', x: -102, z: -16, side: 'us' }, { id: 'ledge', name: 'The Ledge', x: -27, z: -62, side: 'none' }, { id: 'bridge', name: 'The Kall Bridge', x: 0, z: 0, side: 'none' }, { id: 'bunker', name: 'The Bunker', x: 27, z: 62, side: 'none' }, { id: 'kommerscheidt', name: 'Kommerscheidt', x: 102, z: 16, side: 'de' }];
export const BASES = { us: { x: -158, z: -24, yaw: -Math.PI / 2 }, de: { x: 158, z: 24, yaw: Math.PI / 2 } } as const;
export { seg, turned } from './shapes';

// ------------------------------------------------------------------ the gorge
/** The Kall. It bends like an S, so that nobody can shoot along the whole valley. */
const kall = (z: number) => -27 * Math.sin((Math.PI * z) / 158) * (Math.abs(z) > 158 ? 0.5 : 1);
export const KALL: P2[] = Array.from({ length: 53 }, (_, i) => { const z = -260 + i * 10; return [kall(z), z]; });
export const dKall = beside([KALL], 175);
/** 1 on the west side of the stream, -1 on the east side. */ export const west = (x: number, z: number) => (x < kall(z) ? 1 : -1);
/** Height of each level: stream bank, lower ledge, upper ledge, ridge. */ export const LEVELS = [1.3, 7.5, 16, 23] as const;
const profile = (d: number) => 0.9 * smoothstep(4.2, 6.6, d) + 0.4 * smoothstep(6.6, 12, d) + 6.2 * smoothstep(13, 28, d) + 8.5 * smoothstep(37, 61, d) + 7 * smoothstep(69, 92, d);
/** Side gullies: ways down to the stream on which one is hardly seen. */
const GULLIES_W: P2[][] = [curve([[-84, 34], [-66, 40], [-50, 36], [-36, 42], [-26, 40]]), curve([[-50, -80], [-34, -86], [-14, -84], [4, -78], [19, -69]])];
export const GULLIES = [...GULLIES_W, ...GULLIES_W.map(turned)]; const dGully = beside(GULLIES, 12);

// ------------------------------------------------------------------ ways
/** Half of the Kall trail, from the American start over the ridge and past the ledge down to the bridge. It never climbs more than about one metre in seven. */
const TRAIL_W: P2[] = [[-158, -24], [-140, -27], [-120, -22], [-102, -20], [-88, -34], [-78, -54], [-62, -68], [-44, -71], [-27, -66], [-15, -54], [-8, -40], [-9, -26], [-15, -13], [-8, -4]];
const trailW = curve(TRAIL_W); export const TRAIL: P2[][] = [trailW, turned(trailW)];
/** Across the stream: the bridge stands at right angles to it. */ export const OVER: P2 = [0.88, 0.475];
/** The village street along the ridge. */ const STREET_W = curve([[-100, -66], [-106, -44], [-102, -20], [-104, 4], [-98, 30], [-104, 56]]); export const STREETS: P2[][] = [STREET_W, turned(STREET_W)];
/** Logging paths on the ledges, sideways round everything. */
const PATHS_W: P2[][] = [curve([[-15, -54], [-20, -36], [-27, -16], [-36, 4], [-46, 22], [-52, 40], [-58, 62], [-60, 84]]), curve([[-62, -68], [-58, -46], [-60, -24], [-68, -4], [-80, 14], [-88, 34], [-90, 60]]), curve([[-27, -66], [-14, -74], [-2, -88], [2, -102]])];
export const PATHS = [...PATHS_W, ...PATHS_W.map(turned)]; export const dPath = beside(PATHS, 8), dTrail = beside(TRAIL, 9), dStreet = beside(STREETS, 9);
/** Firebreaks: bright strips down one side, over the stream and up to the flag on the other side. */
const BREAK_W = curve([[-90, 2], [-66, 14], [-42, 27], [-20, 40], [4, 51], [27, 62]]); export const BREAKS: P2[][] = [BREAK_W, turned(BREAK_W)]; export const dBreak = beside(BREAKS, 14);

// ------------------------------------------------------------------ the ledge and the bunker
/** A flat place in the middle of the slope. */ export const TERRACE = { x: -27, z: -62, y: 12.2 } as const;
/** What stands on its uphill side: in the west an old mine gallery in the rock, in the east a concrete bunker. Both have the same plan: one room of 11 by 7 metres on the level of the terrace, a wide mouth towards the flag, a door on the side of the bridge, and a stair at the back up to the upper ledge. Middle, which way the mouth looks, half width, half depth. */
export const BLOCK = { x: -40.5, z: -54.5, fx: 0.87, fz: -0.49, w: 6.6, d: 4.7 } as const;
/** Seen from the block: u across, v out of its mouth, as its model measures them. */
export const inBlock = (x: number, z: number): P2 => { const a = x - BLOCK.x, b = z - BLOCK.z; return [a * BLOCK.fz - b * BLOCK.fx, a * BLOCK.fx + b * BLOCK.fz]; };

/** The land before anything is dug or built. */
const bare = (x: number, z: number) => {
  const d0 = dKall(x, z), d = d0 + (3.6 * even(x, z, 31, 1) + 1.4 * even(x, z, 13, 2)) * smoothstep(8, 24, d0); let y = profile(d);
  y += (0.75 * even(x, z, 15, 3) + 0.22 * even(x, z, 5.5, 4)) * smoothstep(7, 16, d0) + 1.3 * even(x, z, 40, 5) * smoothstep(80, 104, d0);
  y -= 2.3 * smoothstep(7.5, 1.4, dGully(x, z)) * smoothstep(9, 20, d0);
  // beyond the border the hills go on
  const out = Math.max(smoothstep(164, 226, Math.abs(x)), 0); y += out * (3 + 4 * even(x, z, 44, 6));
  // the terrace and the rock behind it, the same for both sides
  for (const q of [1, -1]) { const X = x * q, Z = z * q; if (Math.hypot(X - TERRACE.x, Z - TERRACE.z) > 40) continue; y += (TERRACE.y + 0.12 * even(x, z, 4, 8) - y) * smoothstep(17, 10, Math.hypot(X - TERRACE.x, (Z - TERRACE.z) * 1.15)); const [u, v] = inBlock(X, Z);
    /* earth or rock up to the roof behind and beside it */ const back = Math.max(Math.abs(u) - BLOCK.w - 2.6, -v - BLOCK.d - 5, v - BLOCK.d + 1.2); y += (Math.max(y, TERRACE.y + 3.5) - y) * smoothstep(2.6, 0.4, back); }
  // the stream's bed
  const w = 3.7 + 0.8 * even(x, z, 9, 11), bed = -0.42 + 0.2 * even(x, z, 4, 12); return d0 < w + 2.6 ? lerp(Math.min(y, bed), y, smoothstep(w - 1.2, w + 2.4, d0)) : y;
};
export const height0 = grid(bare);
/** Height of the water: a small, cold, quick stream, one sinks in to the knees. */
export const level = (x: number, z: number) => (dKall(x, z) < 8 ? -0.05 : DRY);
export const flow = (x: number, z: number): P2 => { const a = kall(z - 2), b = kall(z + 2), l = Math.hypot(b - a, 4); void x; return [(-(b - a) / l) * 0.8, (-4 / l) * 0.8]; };

// ------------------------------------------------------------------ what stands there
/** Houses: name, x, z, where the front looks (x, z), radius of the level ground. */
export type House = [string, number, number, number, number, number];
const HOUSES_W: House[] = [
  ['kirche', -122, -48, 1, 0.35, 14], ['haus_b', -91, -8, -1, 0.1, 7.5], ['haus_a', -116, 2, 1, -0.05, 9.5], ['scheune', -90, 24, -1, -0.2, 7.5], ['haus_a', -114, 28, 1, -0.2, 7.5], ['forsthaus', -92, -50, -0.95, -0.3, 6], ['scheune', -119, 54, 1, 0.1, 7.5],
  // the mill at the bridge
  ['muehle', -17.5, 5.5, 0.9, 0.42, 9]];
const TWIN: Partial<Record<number, string>> = { 0: 'gutshof', 7: 'saegewerk' };
export const HOUSES: House[] = [...HOUSES_W, ...HOUSES_W.map(([n, x, z, a, b, k], i): House => [TWIN[i] ?? n, -x, -z, -a, -b, k])];
/** Dugouts roofed with logs and earth: the bots and you run in here when shells burst in the trees. x, z, which way the opening looks. */
const DUGOUTS_W: [number, number, number, number][] = [[-57, -36, 1, 0.2], [-33, -10, 1, 0.1], [-46, 44, 1, 0.3], [-70, 18, 1, 0.4], [-8, -76, 0.6, 1], [-80, -86, 1, 0.4]];
export const DUGOUTS = [...DUGOUTS_W, ...DUGOUTS_W.map(([x, z, a, b]): [number, number, number, number] => [-x, -z, -a, -b])];
/** Machine gun nests. */
const NESTS_W: [number, number, number, number][] = [[-86, 4, 1, 0.5], [-24, -34, 1, 0.5], [-42, 8, 1, -0.2], [-64, -16, 1, 0.1], [-104, 14, 1, 0]];
export const NESTS = [...NESTS_W, ...NESTS_W.map(([x, z, a, b]): [number, number, number, number] => [-x, -z, -a, -b])];
/** The tank that never got further, on the outer edge of the ledge (a Sherman) and at the bunker (a Panzer IV): x, z, turn. */
export const WRECK = [-19.4, -66.6, 0.62] as const;
/** Shell holes: x, z, radius, depth. */
const HOLES_W: [number, number, number, number][] = [[-84, -20, 2.6, 1], [-94, 12, 2.4, 1], [-110, -34, 2.6, 1], [-128, -8, 2.8, 1.1], [-126, 16, 2.4, 0.9], [-76, 30, 2.4, 1], [-96, 42, 2.6, 1], [-52, 20, 2.6, 1], [-34, 32, 2.4, 1], [-46, -30, 2.4, 0.9], [-22, -46, 2.4, 0.9], [-18, 24, 2.4, 0.9], [-28, 55.4, 2.4, 1], [-70, 52, 2.6, 1], [-44, 66, 2.6, 1], [-72, -40, 2.4, 0.9], [-50, -86, 2.6, 1], [-22, -84, 2.4, 0.9], [-36, 84, 2.6, 1], [-62, 0, 2.4, 0.9], [-142, -40, 2.6, 1], [-140.4, 6, 2.6, 1], [-14, 40, 2.2, 0.8], [-24, -22, 2.2, 0.8]];
export const HOLES = [...HOLES_W, ...HOLES_W.map(([x, z, r, d]): [number, number, number, number] => [-x, -z, r, d])];
/** Low cover: name, x, z, turn. */
const COVER_W: [string, number, number, number][] = [
  // on the ridge: the rest of it is in huertgendress
  ['sandbags', -96, -28, 0.9], ['sandbags', -112.4, -10.6, 0.2], ['sandbags', -131.4, -28.7, 1.5], ['sandbags', -126, -36, 1.2], ['sandbags', -144, -12, 1.5], ['sandbags', -82, -28, 0.7],
  // terrace
  ['sandbags', -19, -57, 2.1], ['sandbags', -31, -72, 0.2],
  // slopes and ledges
  ['stapel', -46, -14, 1.5], ['stapel', -30, 12, 1.3], ['stapel', -56, 30, 1.2], ['stapel', -72, -26, 1.5], ['stapel', -20, -28, 1.2], ['stapel', -40, 46, 1.4], ['stapel', -66, 66, 1.4], ['stapel', -60, -58, 1.2], ['stapel', -14, -92, 0.3],
  // at the bridge
  ['sandbags', -9.5, -10, 1.1], ['sandbags', -8, 22, 1.4]];
export const COVER = [...COVER_W, ...COVER_W.map(([n, x, z, a]): [string, number, number, number] => [n, -x, -z, a + Math.PI])];
/** Tall clipped beech hedges round the farms, against the west wind, as they stand in the villages of the high Eifel to this day. They make yards and lanes out of the open ridge: one cannot see through them, but bullets fly through. From x, z to x, z; the gaps between the rows are the gates. */
const HEDGES_W: [number, number, number, number][] = [
  // the farm at the square: yard with four corners open
  [-125, -9.5, -125, -1.5], [-125, 2.8, -125, 10.8], [-122.6, -11, -114.6, -11.4], [-122, 13, -114, 12.6],
  // the farm further down the street
  [-123.6, 21.4, -123.6, 33.4], [-121.5, 38.6, -109.6, 39.4],
  // the forester's garden
  [-99.4, -41.6, -91.4, -39.9], [-100.6, -57.5, -100.8, -49.5],
  // the lane from the camp to the square
  [-129, -30.4, -117.2, -28.6], [-128, -14.6, -120, -14.2], [-148.5, -31.5, -140.6, -32.6],
  // behind the house at the square, and the garden between it and the barn
  [-97.4, -18.8, -93.4, -18.5], [-93, 13.2, -85, 13.4]];
export const HEDGES = [...HEDGES_W, ...turnedRows(HEDGES_W)];
function turnedRows(l: readonly [number, number, number, number][]) { return l.map(([a, b, c, d]): [number, number, number, number] => [-a, -b, -c, -d]); }
export interface Gorge { /** Middle lines of everything that wheels have rolled on, and half their width. */ tracks: { marks: Mark[]; half: number }[]; land: Land; things: Things; banks: Bank[] }
let made: Gorge | null = null;
export function huertgen(): Gorge {
  if (made) return made; const land = new Land(SIZE, true), r = new Rng(1944), things = new Things(land, r), F = Things.face, T = things.add.bind(things);
  land.each((x, z, i) => { land.h[i] = height0(x, z); });
  const tracks: Gorge['tracks'] = [], road = (l: readonly P2[], half: number, grade: number) => land.road(l.filter((_, i) => i % 3 === 0 || i === l.length - 1).map(([x, z]) => [x, z]), { half, grade, soft: 3.6, clear: 2, surface: 6 });
  for (const l of STREETS) tracks.push({ marks: road(l, 2.4, 0.12), half: 2.7 }); for (const l of TRAIL) tracks.push({ marks: road(l, 1.9, 0.17), half: 2.3 }); for (const l of PATHS) road(l, 1.1, 0.3);
  for (const [, x, z, , , k] of HOUSES) land.pad(x, z, k, 0, 0.6); for (const [x, z] of NESTS) land.pad(x, z, 2.4, 0, 0.7); for (const [x, z] of DUGOUTS) land.pad(x, z, 2.7, -0.85, 0.55); land.each((x, z, i) => { for (const q of [1, -1]) { const [u, v] = inBlock(x * q, z * q); if (Math.abs(u) > 12 || Math.abs(v) > 16) continue; /* the stair at the back, the room, and the yard before the side door. The ground is dug one metre wider than the walls stand, because it only knows whole metres; roof and copings of the model cover that */ if (Math.abs(u - 3.4) < 2.2 && v <= -4.3 && v > -11.2) land.h[i] = Math.min(land.h[i], TERRACE.y + (-4.3 - v) * 0.56 - 0.06); else if (Math.abs(u) < BLOCK.w + 0.5 && v > -5.3 && v < BLOCK.d + 3) land.h[i] = TERRACE.y; else if (u <= -BLOCK.w && u > -BLOCK.w - 5.4 && v > -2 && v < BLOCK.d + 3) land.h[i] = Math.min(land.h[i], TERRACE.y); } }); for (const b of [BASES.us, BASES.de]) land.pad(b.x, b.z, 15, 0, 0.8);
  /* both banks come up to the ends of the bridge */ for (const q of [1, -1]) land.pad(-8.6 * q * OVER[0] - 0.4 * q, -8.6 * q * OVER[1], 3.2, 0.4, 0.8);
  for (const q of [1, -1]) land.pad(WRECK[0] * q, WRECK[1] * q, 3.6, 0, 0.7);
  for (const [n, x, z] of COVER) if (n !== 'sandbags') land.pad(x, z, 1.9, 0, 0.8); for (const h of HOLES) land.crater(...h);
  // what the ground is made of
  land.each((x, z, i) => {
    if (land.surf[i] === 3) return; for (const q of [1, -1]) { const [u, v] = inBlock(x * q, z * q); if (Math.abs(u) < BLOCK.w + 1 && Math.abs(v) < BLOCK.d + 0.6) { land.surf[i] = 3; return; } } const d = dKall(x, z), y = land.h[i], n = noise(x / 6, z / 6, 11), m = noise(x / 3.1, z / 3.1, 12), dx = land.height(x + 1, z) - land.height(x - 1, z), dz = land.height(x, z + 1) - land.height(x, z - 1), steep = Math.hypot(dx, dz) / 2; let s: SurfaceId = 5; const w = wood(x, z);
    if (d < 9 && y < 0.35 + 0.2 * n) s = 9; else if (land.paved(i) || dStreet(x, z) < 2.6 + 0.4 * m || churned(x, z) > 0.46 + 0.16 * m + 0.14 * n || dTrail(x, z) < 1.9 + 0.35 * m || dPath(x, z) < 0.9 + 0.4 * m) s = 6; else if (steep > 0.95) s = 3; else if (w > 0.25) { const k = spruce(x, z) + 0.16 * n; s = k < 0.5 ? 14 : 7; if (noise(x / 7, z / 7, 15) > (d < 16 ? 0.05 : k < 0.5 ? 0.42 : 0.24)) s = 10; /* cushions of moss */ } land.surf[i] = s;
  });
  T('stollen', BLOCK.x, BLOCK.z, F(BLOCK.fx, BLOCK.fz), { y: TERRACE.y }); T('regelbau', -BLOCK.x, -BLOCK.z, F(-BLOCK.fx, -BLOCK.fz), { y: TERRACE.y });
  T('kallbruecke', 0, 0, F(-OVER[1], OVER[0]), { y: 1.7 });
  for (const [n, x, z, a, b] of HOUSES) T(n, x, z, F(a, b)); for (const [x, z, a, b] of DUGOUTS) T('unterstand', x, z, F(a, b)); for (const [x, z, a, b] of NESTS) T('nest', x, z, F(a, b)); for (const [n, x, z, a] of COVER) T(n, x, z, a); dress(land, things);
  return (made = { tracks, land, things, banks: [] });
}

/** Where so many boots and wheels have gone that nothing but mud is left: round the flags, in the camps, before the doors. 0 to 1. */
const churned = (x: number, z: number) => { let v = 0; const at = (cx: number, cz: number, r: number) => { v = Math.max(v, 1 - Math.hypot(x - cx, z - cz) / (2 * r)); }; for (const f of FLAGS) if (f.id !== 'bridge') at(f.x, f.z, f.side === 'none' ? 6.5 : 9); for (const b of [BASES.us, BASES.de]) at(b.x, b.z, 11); for (const [n, hx, hz, a, b, k] of HOUSES) { const l = Math.hypot(a, b), d = k * (n === 'kirche' || n === 'gutshof' ? 0.55 : 0.72) + 1.4; at(hx + (a / l) * d, hz + (b / l) * d, 3.4); } return v; };
/** What the ground looks like where men and wheels have been: 0 to 1 deep, four times a metre. */
export function muddy() {
  const { land, tracks } = huertgen(), k = 4, o = land.ruts(tracks, k), S = SIZE / 2, { n, data } = o; for (let b = 0; b < land.n - 1; b++) for (let a = 0; a < land.n - 1; a++) { if (land.surf[b * land.n + a] !== 6) continue; const x0 = a - S, z0 = b - S; for (let j = 0; j < k; j++) for (let i = 0; i < k; i++) { const x = x0 + (i + 0.5) / k - 0.5, z = z0 + (j + 0.5) / k - 0.5, q = Math.round((z + S) * k - 0.5) * n + Math.round((x + S) * k - 0.5); if (q < 0 || q >= data.length) continue; const v = 0.34 + 0.16 * noise(x / 1.3, z / 1.3, 91) + 0.16 * noise(x / 0.5, z / 0.5, 92) + 0.12 * Math.min(1, churned(x, z) * 2); data[q] = Math.max(data[q], Math.round(255 * clamp01(v))); } } return o;
}

// ------------------------------------------------------------------ the forest
/** 0 = open, 1 = deep in the forest. */
const wood_ = (x: number, z: number) => {
  const d = dKall(x, z); if (d < 6.5) return 0; const rag = 5 * even(x, z, 14, 21) + 2.4 * even(x, z, 6, 22); let w = smoothstep(92, 82, d + rag) * smoothstep(6.5, 11, d); // the slopes are forest, the ridges are open
  w = Math.max(w, smoothstep(98, 112, Math.abs(z) + rag * 0.8 + 14), smoothstep(158, 174, Math.abs(x) + rag) * smoothstep(20, 34, Math.hypot(Math.abs(x) - 160, z - Math.sign(x) * 24)));
  for (const q of [1, -1]) for (const [cx, cz, rx, rz] of [[-136, -78, 26, 14], [-142, 40, 18, 14], [-140, 76, 26, 16]]) w = Math.max(w, smoothstep(1.15, 0.8, Math.hypot((x * q - cx) / rx, (z * q - cz) / rz) + 0.03 * rag));
  w *= smoothstep(4.6, 7.4, dBreak(x, z) + 0.18 * rag); w *= smoothstep(13, 17, Math.hypot(Math.abs(x) - 27, z * Math.sign(x) - 62)); return w;
};
export const wood = grid(wood_);
/** 1 = black spruce, 0 = golden beech. Spruce grows round the ledge and the bunker, beech on the slopes opposite. */
export const spruce = (x: number, z: number) => smoothstep(-0.35, 0.35, (west(x, z) > 0 ? -1 : 1) * (z / 40 + 0.12) + 0.5 * even(x, z, 17, 23) * 1);
