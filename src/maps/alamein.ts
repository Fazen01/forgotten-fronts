import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import type { Post } from './honkajarvi';
import { Land, Things, noise, type Mark } from './Land';
import { curve, seg, type P2 } from './shapes';
import { deep, openEnds } from './Trench';
import { QUARRY, RAMP, mouthY, quarryTop, quarry, POOL, toQuarry } from './alameinclay';
import { SHELTER, SHELTERS, dress } from './alameindress';
/** El Alamein, Egypt, late October 1942. A wide stony plain between the sea and the hills, crossed by low ridges behind which tanks hide. Five places: trenches round a big gun in the west, a white railway halt in the north, a ring of a ridge in the middle, a quarry in the south, a camp of dummy tanks in the east. The plan behind it is in plans/alamein. */
export const SIZE = 896, EDGE = [-385, -240, 385, 240] as const, /** Height of the rails, the same all the way; height of the sea. */ RAIL = 10.7, SEA = 0;
export const BASES = { uk: { x: 344, z: 4, yaw: Math.PI / 2 }, de: { x: -344, z: -2, yaw: -Math.PI / 2 } } as const;
export const FLAGS: Post[] = [{ id: 'pits', name: 'The Gun Pits', x: -222, z: 46, side: 'de' }, { id: 'halt', name: 'The Halt', x: -57, z: -165.6, side: 'none' }, { id: 'kidney', name: 'Kidney Ridge', x: 6, z: 4, side: 'none' }, { id: 'quarry', name: 'The Quarry', x: QUARRY.x + 1, z: QUARRY.z + 1, side: 'none', y: QUARRY.floor, low: QUARRY.floor - 1 }, { id: 'dummies', name: 'The Dummy Camp', x: 226, z: -52, side: 'uk' }];

// ------------------------------------------------------------------ lines
const track = (p: P2[]) => curve(p, 6);
/** The railway along the coast. */
export const LINE = curve([[-520, -168], [-420, -172], [-300, -178], [-190, -183], [-112, -186], [-30, -187], [60, -188], [160, -193], [270, -201], [380, -207], [520, -212]], 10);
/** Tracks beaten by tanks and lorries. The first three lead from camp to camp. */
export const TRACKS = {
  middle: track([[-344, -2], [-316, 12], [-284, 18], [-254, 2], [-216, -8], [-182, -10], [-156, -6], [-132, -26], [-112, -46], [-78, -54], [-44, -60], [-10, -62], [24, -60], [58, -52], [86, -46], [110, -40], [130, -35], [160, -36], [194, -28], [226, -20], [262, -18], [292, 8], [318, 12], [344, 4]]),
  north: track([[-344, -2], [-334, -58], [-312, -112], [-262, -138], [-206, -140], [-156, -136], [-104, -134], [-60, -133], [-14, -138], [40, -146], [96, -148], [150, -154], [204, -162], [262, -156], [306, -122], [330, -62], [344, 4]]),
  south: track([[-344, -2], [-332, 58], [-314, 120], [-282, 168], [-232, 188], [-176, 178], [-124, 160], [-70, 160], [-22, 166], [22, 160], [36, 189], [62, 211], [98, 217], [134, 200], [160, 160], [206, 140], [262, 142], [312, 122], [330, 62], [344, 4]]),
  /* round the gun pits */ pits: track([[-216, -8], [-250, 8], [-268, 48], [-248, 94], [-208, 104], [-178, 78], [-172, 34], [-182, -10]]), pitsouth: track([[-208, 104], [-222, 142], [-232, 188]]),
  /* the second gap in the western mines, below Kidney Ridge, the second gap in the eastern mines */ low: track([[-178, 78], [-152, 66], [-124, 82], [-84, 90], [-50, 76], [-22, 66], [12, 68], [48, 60], [76, 68], [104, 84], [138, 84], [170, 90], [206, 104], [240, 86], [280, 42], [318, 12]]),
  /* into the ring from the north and out in the south-east */ ring: track([[-10, -62], [2, -44], [-2, -22], [6, -2], [20, 14], [36, 24], [48, 42], [48, 60]]), halt: track([[-60, -133], [-52, -110], [-50, -84], [-44, -60]]), hump: track([[24, -60], [14, -90], [10, -116], [-14, -138]]),
  ramp: track([[21.5, 157], [22.6, 149], [29.5, 147.4], [44, 149.6]]), dip: track([[12, 68], [20, 92], [18, 122], [22, 160]]),
  /* round the dummy camp */ camp: track([[194, -28], [184, -62], [204, -92], [240, -94], [266, -66], [262, -18]]), campnorth: track([[204, -92], [150, -154]]), campsouth: track([[226, -20], [232, 24], [240, 86]]),
  /* over the railway */ crossing: track([[-104, -134], [-134, -158], [-140, -184], [-138, -206]]),
} as const;
export type TrackName = keyof typeof TRACKS;
/** Low ridges: x, z, how high; and how wide. Tanks drive over them, and look over them. */
const RIDGES: readonly { w: number; p: readonly (readonly [number, number, number])[] }[] = [
  { w: 27, p: [[-304, -134, 0.5], [-286, -92, 3.7], [-292, -42, 3.1], [-283, 14, 0.9], [-287, 44, 1.8], [-280, 84, 4.0], [-262, 132, 3.6], [-256, 172, 0.8]] },
  { w: 30, p: [[-206, -124, 0.8], [-170, -100, 4.2], [-130, -86, 4.8], [-98, -92, 3.2], [-76, -102, 0.8]] },
  { w: 25, p: [[-122, -44, 0.6], [-100, -14, 3.6], [-94, 28, 3.4], [-108, 66, 1.0]] },
  /* Kidney Ridge: two lobes with a pass between them in the north and in the south-east */ { w: 21, p: [[-14, -41, 2.4], [-34, -32, 4.6], [-48, -6, 5.2], [-42, 24, 4.8], [-20, 42, 4.4], [8, 43, 3.8], [24, 38, 2.0]] }, { w: 20, p: [[20, -40, 2.4], [40, -24, 4.4], [47, 2, 3.6], [46, 12, 1.4]] },
  { w: 27, p: [[-194, 150, 1.6], [-152, 130, 4.4], [-100, 118, 4.8], [-54, 126, 3.8], [-20, 118, 3.4], [2, 108, 1.0]] },
  { w: 26, p: [[22, -122, 0.8], [58, -106, 3.9], [100, -98, 4.4], [140, -112, 1.6]] },
  { w: 24, p: [[84, -30, 0.8], [98, 0, 3.7], [94, 36, 3.6], [106, 62, 0.8]] },
  { w: 26, p: [[158, -14, 0.8], [172, 20, 3.8], [166, 56, 3.4], [176, 74, 0.6]] },
  { w: 26, p: [[168, -138, 0.4], [198, -126, 3.6], [240, -122, 3.8], [280, -128, 1.0]] },
  { w: 27, p: [[304, -92, 0.6], [296, -40, 3.6], [297, 6, 0.8], [292, 56, 3.4], [274, 106, 3.8], [262, 122, 1.0]] },
  { w: 27, p: [[166, 188, 1.2], [214, 172, 4.2], [262, 188, 3.2], [300, 178, 0.6]] },
  { w: 34, p: [[-250, 18, 1.0], [-222, 46, 2.3], [-206, 76, 1.2]] },
];
/** Shallow hollows, where salt and sand gather: x, z, radius, how deep. */
export const HOLLOWS: readonly (readonly [number, number, number, number])[] = [[-158, 26, 34, 2.0], [-190, -52, 38, 2.2], [-60, -20, 22, 1.2], [-18, 88, 30, 1.8], [72, 24, 24, 1.4], [150, -72, 38, 2.2], [232, 40, 42, 2.4], [-232, -92, 34, 1.8], [130, 130, 32, 1.8], [-130, 200, 34, 1.8], [62, -76, 24, 1.4], [-330, 180, 40, 1.6], [330, -150, 40, 1.8], [0, 4, 17, 1.3]];
/** The dry gully from the back of the quarry hill to Kidney Ridge: deep enough to stoop in. */
export const GULLY: P2[] = curve([[38, 134], [30, 116], [34, 98], [24, 82], [28, 68], [16, 56], [10, 44], [0, 34]], 6);
/** The belts of mines, with the gaps where the tracks go through: a middle line, how wide. */
export const BELTS: readonly { p: P2[]; w: number }[] = [{ p: [[-196, -84], [-172, -48], [-158, -8], [-150, 30], [-152, 66], [-164, 108]], w: 15 }, { p: [[128, -92], [134, -62], [130, -35], [128, 4], [134, 46], [138, 84], [146, 116]], w: 15 }];
/** Half the width of a gap. */ export const GAP = 5.2;

// ------------------------------------------------------------------ trenches
export const NETS: P2[][] = [
  /* the gun pits: the line in front, the line behind, three ways between them, the old crawl trench in the south-west */
  [[-205, 6], [-200, 14], [-203, 23], [-196, 31], [-199, 41], [-194, 50], [-198, 60], [-194, 69], [-201, 78], [-199, 87]],
  [[-236, 16], [-233, 26], [-239, 36], [-235, 46], [-239, 56], [-233, 66], [-236, 76]],
  [[-203, 23], [-212, 21], [-221, 27], [-233, 26]], [[-198, 60], [-208, 63], [-219, 60], [-228, 65], [-233, 66]], [[-236, 76], [-243, 83], [-242, 92]],
  /* the dummy camp: short slit trenches */ [[196, -52], [199, -45], [196, -37]], [[212, -77], [219, -80], [227, -78]], [[246, -66], [249, -58], [246, -50]], [[212, -34], [220, -31], [228, -34]],
  /* the halt: one along the yard, one behind the bank */ [[-98, -150], [-94, -142], [-85, -141]], [[-36, -146], [-28, -143], [-22, -147]], [[-30, -203], [-20, -206], [-10, -203]], [[-120, -203], [-110, -206], [-101, -203]],
  /* what earlier fighting has left between the places */ [[-128, 12], [-124, 20], [-128, 28]], [[-70, 40], [-66, 48], [-70, 56]], [[66, -16], [70, -8], [66, 0]], [[118, 22], [114, 30], [118, 38]], [[-140, -62], [-132, -66], [-124, -62]], [[84, -76], [92, -72], [100, -76]], [[-46, 148], [-38, 144], [-30, 148]], [[186, 6], [190, 14], [186, 22]], [[-14, -96], [-8, -90], [-14, -84]], [[148, 118], [152, 126], [148, 134]], [[-262, -60], [-258, -52], [-262, -44]], [[264, -74], [270, -80], [278, -78]],
];
/** Pits for the big gun and the smaller ones: x, z, which way the gun looks, radius, how deep. */
export const PITS: readonly (readonly [number, number, number, number, number])[] = [[-214, 43, -Math.PI / 2, 5.0, 1.15], [-190, 20, -Math.PI / 2, 3.4, 0.8], [-187, 72, -1.35, 3.4, 0.8], [201, -58, Math.PI / 2, 3.4, 0.8], [208, -26, 1.9, 3.4, 0.8], [-78, -140, -2.6, 3.2, 0.7]];
/** Breastworks of loose stone: x, z, which way they look. */
export const SANGARS: readonly (readonly [number, number, number])[] = [[-44, -14, -1.7], [-36, 26, -2.2], [-14, 38, 3.0], [-30, -26, -0.9], [36, -18, 1.0], [42, 6, 1.6], [30, -30, 0.5], [-98, -4, 1.6], [-90, 22, 1.5], [-104, 40, -1.6], [96, 6, -1.6], [92, 28, -1.4], [100, 44, 1.5], [168, 30, -1.6], [172, 46, 1.6], [-166, -96, 0.4], [-128, -82, -0.5], [-104, -92, 2.8], [62, -104, 2.9], [102, -96, 0.3], [-148, 126, 0.2], [-98, 114, 0.1], [-58, 122, 3.0], [212, 168, -0.6], [240, -118, 3.0], [204, -122, 0.2], [-284, 78, 1.6], [-286, -70, 1.6], [292, -30, -1.6], [288, 66, -1.7], [-10, 150, 1.4], [150, 14, -1.5], [-181, -22, 1.6], [-176, 54, 1.7], [62, 34, -0.8], [-66, -44, 1.2]];

/** What breaks the longest open runs, so that nobody has to cross sixty metres with nothing to lie down behind: breastworks, blocks of white stone lost on the way from the quarry, lorries, drums. Put down after mounds and shell holes, which go on lying where they are. */
/** The guns that held Kidney Ridge for a night, and the carriers that brought their shells: they stand on ground made level. */
export const OUTPOST: readonly (readonly [string, number, number, number])[] = [['al_tykki', -11.4, 11.6, 3.0], ['al_tykki_r', -10.4, -11.4, 3.5], ['al_tykki', 14.4, -13.4, 2.2], ['al_tykki_r', 25, 5.4, -2.6], ['al_carrier', 17.6, 18.6, 0.7], ['al_carrier', -46, -34, 2.5], ['al_carrier', 34.4, 1.2, -0.4]];
export const HALTS: readonly (readonly [string, number, number, number])[] = [['sangar_al', -178, 29, 1.6], ['kivikasa', -168.4, 10.6, 0.4], ['sangar_al', -140.4, -7.4, -1.5], ['tynnyrit_al', -128, -23.4, 0.8], ['sangar_al', -103, -60, 2.4], ['truck_burnt', -93.6, -76, 0.6], ['sangar_al', -77, -103, -0.5], ['lohkot_a', -64.6, -113, 0.6], ['sangar_al', -33, -122, 0.4], ['lohkot_b', -18, -110, 1.2], ['truck_shot', -2.6, -101, 2.7], ['sangar_al', 11.4, -76, 3.0], ['tynnyrit_al', 1.4, -62, 0.3], ['sangar_al', 0.6, -47, 0.1], ['kivikasa', 10.6, -34, 0.4], ['sangar_al', 184, -24.6, 1.5], ['lohkot_c', 171, -15, 0.8], ['sangar_al', 159, 3.4, -1.7], ['sangar_al', -334, 10.6, -1.5], ['tynnyrit_al', -321, 13.6, 0.9], ['sangar_al', -306, 26, 1.5], ['kivikasa', -291, 47, 0.3], /* inside the ring of Kidney Ridge */ ['sangar_al', 1.6, -4.6, 0.3], ['sangar_al', 13.6, 5.4, 1.6], ['sangar_al', -4, 8.6, -2.0], ['lohkot_a', 8.6, 16.2, 0.4], /* at the gun pits */ ['sangar_al', -227.6, 39.6, 1.5], ['sangar_al', -226.4, 53.4, 1.7], ['sandbags', -219.6, 35.4, 0.3], ['sandbags', -213.4, 55, 2.9]];
/** Small places between the big ones. Stone huts without roofs: x, z, which way the front looks, which of the two. */
export const HUTS: readonly (readonly [number, number, number, 'kivitupa_a' | 'kivitupa_b'])[] = [[-180, -121, -0.5, 'kivitupa_a'], [172, 112, 2.7, 'kivitupa_a'], [44, -90, 1.9, 'kivitupa_b'], [-42, 105, -1.2, 'kivitupa_b']];
/** The well with the wind pump; the two lookouts. */
export const WELL = { x: -34, z: -96, yaw: 0.5 } as const, LOOKOUTS: readonly (readonly [number, number, number])[] = [[-283, 92, -1.75], [297, -54, 1.6]];
/** Mounds of sand that the wind has piled up round a bush: x, z, half the width, how high. */
export interface Mound { x: number; z: number; r: number; h: number }

// ------------------------------------------------------------------ the land
/** A shape worked out once per metre over the whole map. */
const wide = (f: (x: number, z: number) => number) => { const H = SIZE / 2, N = SIZE + 1; let g: Float32Array | null = null; return (x: number, z: number) => { if (!g) { g = new Float32Array(N * N); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) g[j * N + i] = f(i - H, j - H); } const a = Math.min(N - 1.001, Math.max(0, x + H)), b = Math.min(N - 1.001, Math.max(0, z + H)), i = a | 0, j = b | 0, u = a - i, v = b - j, k = j * N + i; return (g[k] * (1 - u) + g[k + 1] * u) * (1 - v) + (g[k + N] * (1 - u) + g[k + N + 1] * u) * v; }; };
/** Distance to lines, up to reach metres, else reach. */
const near = (lines: readonly (readonly P2[])[], reach: number) => { const H = SIZE / 2, N = SIZE + 1; let g: Float32Array | null = null; return (x: number, z: number) => { if (!g) { g = new Float32Array(N * N).fill(reach * reach); for (const l of lines) for (let k = 0; k + 1 < l.length; k++) { const [ax, az] = l[k], [bx, bz] = l[k + 1], dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz || 1e-9; for (let j = Math.max(-H, Math.floor(Math.min(az, bz) - reach)); j <= Math.min(H, Math.max(az, bz) + reach); j++) for (let i = Math.max(-H, Math.floor(Math.min(ax, bx) - reach)); i <= Math.min(H, Math.max(ax, bx) + reach); i++) { const t = clamp01(((i - ax) * dx + (j - az) * dz) / L), d = (i - ax - dx * t) ** 2 + (j - az - dz * t) ** 2, o = (j + H) * N + i + H; if (d < g[o]) g[o] = d; } } for (let i = 0; i < g.length; i++) g[i] = Math.sqrt(g[i]); } return g[Math.min(N - 1, Math.max(0, Math.round(z + H))) * N + Math.min(N - 1, Math.max(0, Math.round(x + H)))]; }; };
/** The plain without anything on it: it falls slowly from the south to the sea. Also used for the land beyond the map. */
export const plain = (x: number, z: number) => { const s = z < 260 ? z : 260 + 150 * (1 - Math.exp(-(z - 260) / 150)); return 12.4 + 0.0170 * s + 0.75 * noise(x / 92, z / 92, 401) + 0.32 * noise(x / 31, z / 31, 402); };
const crest = wide((x, z) => { let y = 0; for (const { w, p } of RIDGES) for (let i = 0; i + 1 < p.length; i++) { const [ax, az, ah] = p[i], [bx, bz, bh] = p[i + 1], dx = bx - ax, dz = bz - az, t = clamp01(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)), R = w * (0.92 + 0.16 * noise(x / 19, z / 19, 411)), d = Math.hypot(x - ax - dx * t, z - az - dz * t) / R; if (d < 1) { const h = lerp(ah, bh, t) * (1 - smoothstep(0.06, 1, d)); y = Math.max(y, h) + Math.min(y, h) * 0.12; } } return y; });
export const ridge = crest;
/** White dunes between the railway and the beach. */
export const dune = (x: number, z: number) => { const e = smoothstep(-206, -262, z) * smoothstep(-352, -306, z); if (e <= 0) return 0; const w = 14 * noise(x / 60, z / 40, 421), a = 1 - Math.abs(noise((x + w) / 58, (z - w * 0.6) / 24, 422)) * 2.1, b = 1 - Math.abs(noise((x - w) / 25, z / 13, 423)) * 2; return e * (1.1 + 5.6 * Math.max(0, a) ** 1.5 + 1.1 * Math.max(0, b) * (0.3 + 0.7 * Math.max(0, a))); };
/** Down over the beach into the sea. */
const shore = (x: number, z: number) => smoothstep(-300, -346, z + 7 * noise(x / 70, 3, 425) + 2.5 * noise(x / 19, 5, 426));
/** The land as it goes on for ever, without ridges: what one sees behind the edge of the map. */
export const beyond = (x: number, z: number) => { const s = shore(x, z), y = plain(x, z) + dune(x, z); return s <= 0 ? y : lerp(y, z < -352 ? SEA - 5.5 : SEA - 1.6 - (-z - 338) * 0.12, s); };
/** Waves of sand a man can lie behind, in the soft places. */
const wave = (x: number, z: number) => { const u = 0.95 * x + 0.32 * z + 10 * noise(x / 37, z / 37, 431) + 3 * noise(x / 13, z / 13, 432), q = u / 24 - Math.floor(u / 24), w = q < 0.64 ? smoothstep(0, 0.64, q) : 1 - smoothstep(0.64, 1, q); return w * (0.45 + 0.75 * Math.max(0, noise(x / 33, z / 33, 433) + 0.35)); };
export const height0 = wide((x, z) => {
  const r = crest(x, z); let y = beyond(x, z) + 0.13 * noise(x / 8, z / 8, 403) + wave(x, z) * smoothstep(3.2, 0.5, r) * smoothstep(-215, -190, z) + r + 0.35 * noise(x / 7.5, z / 7.5, 404) * smoothstep(1.5, 4, r);
  for (const [a, b, R, d] of HOLLOWS) { const k = Math.hypot(x - a, z - b) / R + 0.12 * noise(x / 11, z / 11, 405); if (k < 1) y -= d * (1 - smoothstep(0.25, 1, k)); }
  /* white rock comes out in steps along the crests */ if (r > 2.2) { const h = y / 0.55, k = Math.floor(h), t = h - k; y = lerp(y, (k + smoothstep(0.55, 1, t)) * 0.55, 0.62 * smoothstep(2.2, 3.4, r) * smoothstep(-0.15, 0.25, noise(x / 15, z / 15, 406))); }
  return y;
});
export interface Pass { land: Land; things: Things; tracks: { marks: Mark[]; half: number }[]; mounds: Mound[]; /** The ground before the trenches were dug. */ top: Float32Array }
let made: Pass | null = null;
/** How far the ends of the trenches run out, like Trench.ts wants it. */
export const ENDS = openEnds(NETS);
export function alamein(): Pass {
  if (made) return made; const land = new Land(SIZE, true), r = new Rng(1942), things = new Things(land, r, true), tracks: Pass['tracks'] = [], H = SIZE / 2;
  land.each((x, z, i) => { land.h[i] = height0(x, z); });
  // the white hill of the quarry; where stone was cut, the ground gives way to the shape of alameinclay.ts
  land.each((x, z, i) => { const t = quarryTop(x, z); if (t > -90) land.h[i] = Math.max(land.h[i], t); });
  // the bank of the railway
  { const d = near([LINE], 12); land.each((x, z, i) => { const e = d(x, z); if (e >= 12) return; const y = land.h[i], b = RAIL - 0.42; land.h[i] = e < 2.6 ? b : y < b ? Math.max(y, b - (e - 2.6) * 0.62) : Math.min(y, b + Math.max(0, e - 3.4) * 0.5); if (e < 2.4) { land.surf[i] = 9; land.open[i] = 1; } }); }
  // the halt stands on level ground a little lower than the rails, with a yard in front
  land.each((x, z, i) => { const e = Math.hypot(Math.max(-122 - x, 0, x + 18), Math.max(-184 - z, 0, z + 138)); if (e < 16 && land.surf[i] !== 9) land.h[i] = lerp(10.18 + 0.07 * noise(x / 6, z / 6, 441) * smoothstep(-172, -166, z), land.h[i], smoothstep(0, 16, e)); });
  for (const b of Object.values(BASES)) land.pad(b.x, b.z, 22, 0, 0.8);
  // level crossing: the track climbs to the rails
  const add = (l: P2[], half: number, grade = 0.2, soft = 3.4) => tracks.push({ marks: land.road(l.filter((_, i) => i % 3 === 0 || i === l.length - 1).map(([x, z]) => [x, z]), { half, grade, soft, clear: 2, surface: 6 }), half: half + 0.3 });
  for (const [k, l] of Object.entries(TRACKS)) if (k !== 'crossing' && k !== 'ramp') add(l, k === 'middle' || k === 'north' || k === 'south' ? 2.8 : 2.4);
  { const l = TRACKS.crossing, at = l.reduce((b, p, i) => (Math.abs(p[1] + 185.6) < Math.abs(l[b][1] + 185.6) ? i : b), 0); tracks.push({ marks: land.road(l.filter((_, i) => i % 3 === at % 3 || i === l.length - 1).map(([x, z], i) => [x, z, i === Math.floor(at / 3) ? { y: RAIL - 0.06 } : undefined] as [number, number, { y?: number }?]), { half: 2.4, grade: 0.14, soft: 3, clear: 2, surface: 6 }), half: 2.7 }); }
  land.gully(GULLY.filter((_, i) => i % 3 === 0 || i === GULLY.length - 1), 1.35, 1.2, 3.0);
  // the ramp down into the quarry and the ditches in front of its passages
  land.each((x, z, i) => { if (Math.hypot(x - QUARRY.x, z - QUARRY.z) > 74) return; const m = mouthY(x, z); if (m > land.h[i] - 0.02) return; land.h[i] = m; land.open[i] = 1; const [u, v] = toQuarry(x, z); if (u < RAMP.clay + 3 && Math.abs(v - RAMP.v) < RAMP.half) land.surf[i] = 9; });
  // shell holes: thick round the gun pits and Kidney Ridge, a few everywhere
  { const roads = near(Object.values(TRACKS), 14), c = new Rng(23), free = (x: number, z: number, q: number) => roads(x, z) > q * 1.7 + 3 && !NETS.some((n) => seg(x, z, n)[0] < q * 1.7 + 2) && !PITS.some((p) => Math.hypot(p[0] - x, p[1] - z) < p[3] + q * 1.7) && !SANGARS.some((p) => Math.hypot(p[0] - x, p[1] - z) < 3 + q) && Math.hypot(x - QUARRY.x, z - QUARRY.z) > 58 && z > -170 && z < 236 && !(x > -112 && x < -26 && z < -138) && !Object.values(BASES).some((b) => Math.hypot(b.x - x, b.z - z) < 34), done: [number, number, number][] = [];
    for (const [cx, cz, R, n] of [[-222, 46, 62, 26], [0, 4, 60, 24], [-66, -140, 50, 9], [226, -52, 60, 9], [-150, 10, 70, 14], [130, 0, 80, 12], [0, 0, 380, 74]] as const) for (let k = 0; k < n * 3 && done.length < 200; k++) { const a = c.range(0, 6.283), d = R * Math.sqrt(c.next()), x = cx + Math.cos(a) * d, z = R > 200 ? c.range(-165, 232) : cz + Math.sin(a) * d, q = c.range(1.2, 2.7); if (k % 3 && n < 40) continue; if (Math.abs(x) > 378 || !free(x, z, q) || done.some((p) => Math.hypot(p[0] - x, p[1] - z) < (p[2] + q) * 1.5)) continue; done.push([x, z, q]); land.crater(x, z, q, q * 0.42); } }
  for (const [x, z] of SANGARS) land.pad(x, z, 2.4, 0.04, 1.0);
  for (const [x, z] of HUTS) land.pad(x, z, 5.4, 0.05, 0.9); land.pad(WELL.x + 1, WELL.z - 1, 5.2, 0, 0.9); for (const [x, z] of LOOKOUTS) land.pad(x, z, 2.2, 0, 0.9);
  // mounds of sand in groups, the steep side against the wind from the north-west, a tail behind: something to lie behind on the open plain
  const mounds: Mound[] = []; { const c = new Rng(88), roads = near(Object.values(TRACKS), 16), dug = near(NETS, 12), free = (x: number, z: number, q: number) => Math.abs(x) < 392 && z > -164 && z < 246 && roads(x, z) > q + 2.6 && dug(x, z) > q + 3.4 && !PITS.some((p) => Math.hypot(p[0] - x, p[1] - z) < p[3] + q + 3) && !SANGARS.some((p) => Math.hypot(p[0] - x, p[1] - z) < q + 3) && ![...HUTS, ...LOOKOUTS, [WELL.x, WELL.z]].some((p) => Math.hypot((p[0] as number) - x, (p[1] as number) - z) < q + 8) && Math.hypot(x - QUARRY.x, z - QUARRY.z) > 56 + q && !(x > -124 && x < -14 && z < -136) && !Object.values(BASES).some((b) => Math.hypot(b.x - x, b.z - z) < 32) && !BELTS.some(({ p, w }) => seg(x, z, p)[0] < w / 2 + q) && seg(x, z, GULLY)[0] > q + 4 && Math.hypot(x, z - 4) > 15 && crest(x, z) < 2.6;
    for (let k = 0; k < 700 && mounds.length < 330; k++) { const cx = c.range(-385, 385), cz = c.range(-150, 240), n = c.int(3, 6); if (noise(cx / 66, cz / 66, 455) < -0.3) continue; for (let i = 0; i < n; i++) { const a = c.range(0, 6.283), d = c.range(2, 15), r = c.range(1.9, 3.7), x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d; if (!free(x, z, r) || mounds.some((m) => Math.hypot(m.x - x, m.z - z) < (m.r + r) * 1.15)) continue; mounds.push({ x, z, r, h: r * c.range(0.30, 0.42) }); } }
    const X = 0.8, Z = 0.6; for (const m of mounds) land.around(m.x, m.z, m.r * 2.1, (i, _, dx, dz) => { const u = dx * X + dz * Z, v = -dx * Z + dz * X, d = Math.hypot(u / (m.r * (u > 0 ? 1.95 : 0.95)), v / (m.r * (u > 0 ? 0.85 : 1))); if (d >= 1) return; land.h[i] += m.h * (1 - smoothstep(0.05, 1, d)); if (d < 0.86) { land.surf[i] = 16; land.open[i] = 1; } }); }
  // round pits for the guns, with a low bank in front and a way in behind
  for (const [x, z, yaw, R, d] of PITS) { const y = land.height(x, z), fx = -Math.sin(yaw), fz = -Math.cos(yaw); land.around(x, z, R + 4.5, (i, e, dx, dz) => { const front = (dx * fx + dz * fz) / (e || 1), g = land.h[i], back = smoothstep(-0.70, -0.90, front); if (e < R) { land.h[i] = Math.min(g, lerp(y - d, g, smoothstep(R - 1.1, R, e) * (1 - back))); land.surf[i] = 3; } else land.h[i] = back > 0.5 ? Math.min(g, lerp(y - d, g, smoothstep(R - 0.5, R + 4.4, e))) : g + 0.42 * smoothstep(R + 3.2, R + 1.0, e) * smoothstep(R, R + 0.8, e) * smoothstep(-0.75, -0.4, front); land.open[i] = 1; if (e < R + 2.6) land.surf[i] = 3; }); }
  for (const [n, x, z] of OUTPOST) land.pad(x, z, n === 'al_carrier' ? 2.7 : 2.4, 0.03, 1.2);
  for (const [n, x, z] of HALTS) land.pad(x, z, n.startsWith('truck') ? 3.4 : 2.3, 0.03, 1.0);
  // the dug earth thrown out of the trenches of the gun pits lies all about them: the only red place on the map
  { const d = near(NETS.slice(0, 5), 12); land.each((x, z, i) => { const e = d(x, z) + 2.2 * noise(x / 5, z / 5, 451); if (e < 6 && !land.paved(i)) land.surf[i] = 3; }); }
  { const d = near(NETS.slice(5), 8); land.each((x, z, i) => { const e = d(x, z) + 1.2 * noise(x / 4, z / 4, 452); if (e < 3.4 && !land.paved(i)) land.surf[i] = 3; }); }
  const top = land.trenches(NETS, 1.45, (x, z) => deep(ENDS, x, z), true);
  // holes for the shelters beside them
  for (const [x, z, yaw] of SHELTERS) { const X = x - Math.sin(yaw) * SHELTER, Z = z - Math.cos(yaw) * SHELTER, y = land.height(X + 3.4, Z, top); land.around(X, Z, 4.5, (i, _, dx, dz) => { const a = Math.abs(dx), b = Math.abs(dz); if (dx < 1.55 && dx > -2.6 && b < 2.0) land.h[i] = Math.min(land.h[i], y - 1.5); else if (a < 3.6 && b < 3.9 && dx > -1.7) land.h[i] = lerp(y, land.h[i], smoothstep(2.4, 3.8, Math.max(a, b - 0.3))); land.surf[i] = 3; land.open[i] = 1; }); }
  // what the ground is made of
  land.each((x, z, i) => {
    if (land.surf[i] === 3 || land.surf[i] === 6 || land.surf[i] === 9 || land.surf[i] === 16) return; const j = i % land.n, k = Math.floor(i / land.n), dx = land.h[i + (j < land.n - 1 ? 1 : 0)] - land.h[i - (j ? 1 : 0)], dz = land.h[i + (k < land.n - 1 ? land.n : 0)] - land.h[i - (k ? land.n : 0)], steep = Math.hypot(dx, dz) / 2, c = crest(x, z), n = noise(x / 14, z / 14, 461), m = noise(x / 46, z / 46, 462), white = Math.hypot(x - QUARRY.x, z - QUARRY.z);
    let s: SurfaceId = 17; if (steep > 0.62 + 0.15 * noise(x / 4, z / 4, 463)) s = 4; else if (z < -204 + 9 * n) s = 16; else if (white < 62 + 9 * n || (c > 2.5 + 1.1 * n && noise(x / 9, z / 9, 464) > -0.25)) s = 9; else { let low = 0; for (const [a, b, R] of HOLLOWS) low = Math.max(low, 1 - Math.hypot(x - a, z - b) / R); if (low > 0.45 + 0.25 * n && low < 0.98) s = m > 0.1 ? 18 : 16; else if (wave(x, z) + 0.55 * noise(x / 64, z / 52, 465) > 0.62 + 0.3 * n && c < 2) s = 16; else if (Math.hypot(x, z - 4) < 58 && n > -0.45) s = 16; else if (m + 0.5 * n + 0.42 * noise(x / 3.7, z / 3.7, 466) + 0.3 * noise(x / 1.7, z / 1.7, 467) > 0.72) s = 5; }
    /* Kidney Ridge: trodden hard, stony, dug over; sand lies only where the wind left it */ { const kid = Math.hypot(x - 4, z + 2) + 9 * m; if (kid < 58 && s !== 4 && s !== 9) { const p = 0.7 * n + 0.6 * noise(x / 6, z / 6, 466); s = p > 0.34 ? 3 : p > -0.14 ? 17 : p < -0.52 ? 0 : s; } }
    if (steep < 0.5 && Math.hypot(x + 66, z + 160) < 60 && z > -184 && z < -136 && s !== 4) s = n > 0.3 ? 17 : n < -0.34 ? 0 : 6 as SurfaceId; land.surf[i] = s;
  });
  // under the sculpted quarry the ground gives way
  land.each((x, z, i) => { const c = quarry; if (x < c.lo[0] || x > c.hi[0] || z < c.lo[2] || z > c.hi[2]) return; if (c.hollow!(x, z)) { land.h[i] = Math.min(land.h[i], QUARRY.floor - 0.8); land.open[i] = 1; } });
  { const tide = (land.tide = new Float32Array(land.n * land.n).fill(DRY)); land.around(POOL.x, POOL.z, POOL.r + 3, (i) => { tide[i] = POOL.y; }); }
  void H; dress(land, things, top); return (made = { land, things, tracks, mounds, top });
}
