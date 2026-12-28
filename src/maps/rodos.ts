import { Rng } from '../core/Rng';
import { clamp, clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import { Land, Things, noise } from './Land';
import { beside, curve, seg, type P2 } from './shapes';
import { INNER, OUTER, along, castleRock, covered } from './rodosclay';
import { dress } from './rodosdress';
import { kindOf, plotAt, tilled, walls, type Lie } from './rodosfields';
import { ABBEY, BAY, QUAY, RISERS, SEA, SIZE, beyondWall, level, toBay } from './rodosplan';
/** The island of Rhodes, September 1943. A white town climbs up round its bay like the seats of an old theatre; a castle rock above it, a ridge with windmills in the west, a monastery in the east, the sea on two sides. The plan behind it is in plans/rodos. */
export * from './rodosplan';
// ------------------------------------------------------------------ the shape of the land
/** The coast, once round. The round bay is taken out of it afterwards. */
const COAST: P2[] = [[-420, 158], [-320, 146], [-292, 132], [-256, 130], [-232, 138], [-204, 128], [-176, 133], [-150, 126], [-124, 134], [-100, 128], [-84, 120], [-70, 128], [10, 128], [24, 116], [40, 122], [66, 126], [92, 118], [118, 121], [146, 108], [172, 97], [204, 94], [236, 99], [262, 113], [292, 118], [330, 108], [420, 110], [420, -150], [330, -134], [296, -120], [262, -124], [232, -112], [200, -106], [176, -88], [158, -72], [146, -70], [138, -80], [128, -96], [108, -104], [84, -106], [64, -103], [52, -112], [46, -124], [34, -132], [22, -146], [12, -166], [-10, -196], [-24, -240], [-30, -300], [-30, -420], [-420, -420]];
/** How steep the shore is here: a beach below the monastery and in the two coves, cliffs under the castle and in the west. */
const steep = (x: number, z: number) => { const b = Math.max(smoothstep(62, 30, Math.hypot(x - 196, z - 92)), smoothstep(30, 14, Math.hypot(x - 38, z + 128)), smoothstep(32, 16, Math.hypot(x - 152, z + 72))), c = Math.max(smoothstep(70, 48, Math.hypot(x - 92, z + 92)), 0.62 * smoothstep(-118, -170, x) * smoothstep(60, 100, z), 0.55 * smoothstep(230, 262, x), 0.7 * smoothstep(185, 215, x) * smoothstep(-70, -95, z)); return lerp(lerp(0.30, 1.5, c), 0.085, b); };
/** Metres inland from the sea (negative: out at sea). */
const inside = (x: number, z: number) => { let inn = false; for (let a = 0, b = COAST.length - 1; a < COAST.length; b = a++) if (COAST[a][1] > z !== COAST[b][1] > z && x < ((COAST[b][0] - COAST[a][0]) * (z - COAST[a][1])) / (COAST[b][1] - COAST[a][1]) + COAST[a][0]) inn = !inn; const d = seg(x, z, [...COAST, COAST[0]])[0]; return (inn ? d : -d) + 2.6 * noise(x / 17, z / 17, 811) + 1.1 * noise(x / 6, z / 6, 812); };
export const RIDGE: P2[] = [[-232, -260], [-226, -150], [-214, -80], [-205, -20], [-196, 30], [-190, 78], [-196, 120]], VALLEY: P2[] = [[-196, -92], [-150, -88], [-104, -92], [-60, -100], [-20, -112], [18, -124], [44, -136]], DIP: P2[] = [[112, 96], [124, 58], [134, 16], [142, -28], [152, -76]];
const smin = (a: number, b: number, k: number) => { const h = clamp01(0.5 + (0.5 * (b - a)) / k); return lerp(b, a, h) - k * h * (1 - h); };
/** The land as it was before people came. */
const wild = (x: number, z: number) => {
  const [rd] = seg(x, z, RIDGE), [vd, vs] = seg(x, z, VALLEY), [dd] = seg(x, z, DIP), n = 1.3 * noise(x / 46, z / 46, 821) + 0.5 * noise(x / 15, z / 15, 822) + 0.16 * noise(x / 5, z / 5, 823); let h = lerp(13.4, 9.6, smoothstep(92, 128, x)) + n;
  h += 13 * Math.exp(-((rd / 40) ** 2)) * smoothstep(150, 96, z) + 26 * smoothstep(-150, -300, z) * smoothstep(20, -60, x) /* the mountains behind the town */ + 6 * smoothstep(-250, -310, x);
  h = lerp(h, Math.min(h, lerp(12.4, 1.4, smoothstep(30, 236, vs)) + 0.6 * n), smoothstep(34, 8, vd)); h = lerp(h, Math.min(h, 6.2 + 0.5 * n), smoothstep(34, 6, dd));
  h = lerp(h, 16.6 + 0.35 * n, smoothstep(76, 34, Math.hypot(x - ABBEY.x, (z - ABBEY.z) * 0.92))); h += 5.5 * smoothstep(60, 20, Math.hypot(x - 88, z + 60)); return h;
};
/** How steps and natural ground share the slope round the bay: 1 = steps. */
const stepped = (r: number, a: number) => { let from = -84, to = 74; for (let i = 0; i < RISERS.length; i++) { const p = RISERS[i], q = RISERS[i + 1]; if (r > p.r - 9) { const t = q ? smoothstep(p.r + 3, q.r - 3, r) : 0; from = q ? lerp(p.from, q.from, t) : p.from; to = q ? lerp(p.to, q.to, t) : p.to; } } const out = Math.max(from - a, a - to) * (r / 57.3); return smoothstep(7, 1, out) * smoothstep(112, 107, r); };
export const DECK = 0.05;
function shape(land: Land) {
  land.each((x, z, i) => {
    const d = inside(x, z), g = steep(x, z), [r, a] = toBay(x, z); let h = wild(x, z);
    { const bowl = QUAY + Math.max(0, r - 56) * 0.232, open = smoothstep(150, 104, Math.abs(a)); h = lerp(h, smin(h, bowl, 3), open * smoothstep(150, 100, r)); }
    h = smin(h, 0.35 + d * g + (g > 0.6 ? 2.2 * smoothstep(0, 4, d) : 0), 1.6);
    if (d < 0) h = Math.min(h, -0.28 - 1.35 * smoothstep(0, -14, d) - 5 * smoothstep(-22, -90, d) + 0.25 * noise(x / 7, z / 7, 831));
    // the steps of the town; under the lanes, which are made of stone, the earth lies a little deeper
    const w = stepped(r, a); if (w > 0 && r > 40) { let k = 0; RISERS.forEach((s, j) => { if (a > s.from - 9 && a < s.to + 9) k += lerp(r > s.r + 1.45 ? 1 : 0, smoothstep(s.r - 4.4, s.r + 2, r), smoothstep(0.1, 1.6, beyondWall(j, r, a))); /* beyond the end of a wall the step is a bank of earth */ }); h = lerp(h, level(k) - DECK, w); }
    { const u = Math.abs(x - BAY.x), q = z > BAY.z - 4 && z < 116 ? smoothstep(60, 57, u) * smoothstep(117, 113.5, z) * smoothstep(BAY.z - 4, BAY.z, z) : 0; if (q > 0 && u > 40) h = lerp(h, QUAY - DECK, q); }
    // the bay: level sand one can wade through, deeper in the middle, open to the south
    if (r < BAY.r + 1.45 || (Math.abs(x - BAY.x) < BAY.r + 1.45 && z > BAY.z && z < 150)) { const mouth = z > BAY.z ? smoothstep(118, 150, z) : 0; h = Math.min(h, -0.95 - 0.9 * smoothstep(34, 8, r) - 2.4 * mouth + 0.10 * noise(x / 5, z / 5, 832)); }
    land.h[i] = h;
  });
}
/** Heights of the walls between the olive terraces, and where they lie. */
export const GROVE = { x0: -188, x1: -98, z0: -58, z1: 92, step: 1.9 } as const;
const grove = (x: number, z: number) => smoothstep(GROVE.x0 - 4, GROVE.x0 + 6, x) * smoothstep(GROVE.x1 + 6, GROVE.x1 - 6, x) * smoothstep(GROVE.z0 - 8, GROVE.z0 + 4, z) * smoothstep(GROVE.z1 + 10, GROVE.z1 - 2, z);
/** Gaps in the terrace walls, where one can walk up: 1 = gap. */
export const gapAt = (k: number, z: number) => { const t = (((z + k * 11.7) % 26) + 26) % 26; return smoothstep(4.4, 2.6, Math.abs(t - 13)); };
/** The even slope under the olives, before it was built into steps. */
let slope: Float32Array | null = null;
function terraces(land: Land) {
  slope = land.h.slice(); const s = GROVE.step, h0 = slope, n = land.n; land.each((x, z, i) => { const w = grove(x, z); if (w <= 0.01 || x < -300 || x > 300) return; const N = h0[i], gx = (h0[i + 1] - h0[i - 1]) / 2, gz = (h0[i + n] - h0[i - n]) / 2, g = Math.max(0.05, Math.hypot(gx, gz)), q = N / s, k = Math.floor(q), f = q - k, wide = clamp((g * 1.15) / s, 0.03, 0.6), up = (k + clamp01((f - (1 - wide)) / wide)) * s + f * 0.12, o = gapAt(k + 1, z); land.h[i] = lerp(N, lerp(up, N, o), w); });
}
export const slopeAt = (land: Land, x: number, z: number) => land.height(x, z, slope!);
export const groveAt = grove;

// ------------------------------------------------------------------ ways
const way = (p: P2[]) => curve(p, 6);
export const TRACKS = {
  /* from the German camp up to the mills and along the ridge */ ridge: way([[-266, 6], [-244, -2], [-226, -14], [-209, -22], [-204, -44], [-206, -70], [-196, -92]]), south: way([[-209, -22], [-200, 8], [-193, 40], [-184, 72], [-160, 96], [-132, 100], [-104, 92], [-92, 82]]),
  /* the mule path through the vineyard to the northern cove, and up to the town and the castle */ mule: way([[-196, -92], [-160, -86], [-118, -82], [-84, -74], [-46, -70], [-6, -62], [14, -55], [29, -51]]), cove: way([[-84, -74], [-56, -92], [-22, -106], [12, -118], [36, -126]]),
  /* down through the olives into the town */ olives: way([[-204, -44], [-178, -40], [-150, -32], [-122, -14], [-104, 8], [-96, 30]]), tunnel: way([[30, -8], [40, -18], [51, -26]]), town: way([[-46, -70], [-40, -46], [-32, -24], [-30, -8]]),
  /* from the castle down into the dip and up to the monastery */ gate: way([[29, -51], [38, -38], [54, -25], [76, -15], [100, -11], [124, -6], [142, -8], [160, -2], [174, 3]]), east: way([[36, 62], [58, 66], [88, 62], [112, 52], [128, 34], [142, 16], [160, -2]]),
  /* along the shore to the beach */ shore: way([[20, 96], [38, 100], [64, 102], [96, 98], [122, 92], [150, 84], [178, 80], [204, 70], [212, 48], [208, 34]]), camp: way([[232, -2], [246, -12], [264, -26]]), north: way([[142, -8], [148, -34], [152, -62]]), breach: way([[134, -22], [137, -14], [142, -8]]), back: way([[176, 0], [178, -26], [196, -44], [222, -42], [246, -34], [264, -26]]),
} as const;
export const onWay = beside(Object.values(TRACKS), 12);

/** Vineyard, terraces and lemon grove: 1 = one of them. */
export const special = (x: number, z: number) => Math.max(grove(x, z), x < -4 && x > -172 ? smoothstep(31, 25, seg(x, z, VALLEY)[0]) : 0, smoothstep(5, 0, Math.max(111 - x, x - 169, 13 - z, z - 67)));
export const LIE: Lie = { inside, other: special, way: onWay, ridge: (x, z) => seg(x, z, RIDGE)[0] };
// ------------------------------------------------------------------ the kinds of ground
const S_ = { reg: 0, earth: 3, rock: 4, soil: 5, track: 6, bed: 9, sand: 16, pave: 18 } as const;
function paint(land: Land) {
  const { surf, h } = land, k = (v: number) => v as SurfaceId;
  land.each((x, z, i) => {
    const d = inside(x, z), g = steep(x, z), [r, a] = toBay(x, z), w = onWay(x, z), n = noise(x / 9, z / 9, 841), /* frayed edges between one ground and the next */ fx = 2.6 * noise(x / 3.4, z / 3.4, 846), fz = 2.6 * noise(x / 3.4, z / 3.4, 847); let s: number = S_.reg;
    if (h[i] < 0.9 && d < 14) s = g < 0.2 ? S_.sand : S_.bed; else if (d < 7 + 3 * n) s = g < 0.2 ? S_.sand : g > 0.6 ? S_.rock : S_.bed;
    if (h[i] < 0.1) s = g < 0.2 || d > -30 ? S_.sand : S_.bed;
    if (r < BAY.r + 1) s = r > 30 + 5 * n ? S_.bed : S_.sand;
    const gr = grove(x + fx, z + fz); if (gr > 0.4 && s === 0) s = S_.soil; if (s === 0 && seg(x, z, VALLEY)[0] < 24 + 5 * n && x < -6 && x > -168) s = S_.soil; if (s === 0 && x > 112 && x < 168 && z > 14 && z < 66 && w > 2) s = S_.earth;
    if (s === 0 && tilled(LIE, x + 1.4 * n + fx, z + fz) > 0.5) { const q = kindOf(...plotAt(x + 0.5 * n + fx, z + fz)); s = q === 'stubble' ? S_.earth : q === 'fallow' ? S_.reg : S_.soil; }
    if (s === 0 && n + 0.4 * noise(x / 31, z / 31, 842) + 0.11 * fx > 0.62) s = S_.rock; /* the hill of the windmills: old threshing ground, red earth and bare stone in turn */ if (s === 0 && x < -168) { const q = noise(x / 13, z / 13, 843) + 0.5 * noise(x / 3.6, z / 3.6, 844); s = q > 0.34 ? S_.earth : q < -0.42 ? S_.soil : s; }
    if (w < 1.7 + 0.3 * n) s = S_.track;
    if (stepped(r, a) > 0.55 && r > BAY.r + 1 && r < 109) { s = S_.pave; RISERS.forEach((q, j) => { const o = beyondWall(j, r, a); if (o > 0.25 + 0.15 * fx && r > q.r - 4.6 + 0.3 * fz && r < q.r + 2.6 + 0.3 * fx && o < 12) s = fx + fz > 1.4 ? S_.reg : S_.earth; }); }
    surf[i] = k(s);
  });
}

/** The ground gives way to the rock, and is dug down to the mouth of the tunnel and up to the foot of the ways. */
function castle(land: Land) {
  const { lo, hi } = castleRock; land.each((x, z, i) => {
    if (x < lo[0] - 8 || x > hi[0] || z < lo[2] || z > hi[2] + 8) return; if (covered(x, z)) { land.h[i] = Math.min(land.h[i], 14.2); land.open[i] = 1; }
    const w = INNER.tunnel, [s, o, , , over] = along(w, x, z), y = w.p[0][2]; if (s < 15) { const m = y - 0.16 - (s > 4 ? 0.5 : 0) + Math.max(0, o - w.half - (s > 9 ? 1.1 : 0.4)) * 1.15 + over * 0.05; if (over < 7 && m < land.h[i]) { land.h[i] = m; land.open[i] = 1; } }
    for (const q of [OUTER.stairs, OUTER.goat]) { const [a, d, f] = along(q, x, z); if (a < 3 && d < 6) land.h[i] = lerp(land.h[i], f - 0.12, smoothstep(6, 2.4, d) * smoothstep(3, 0, a)); }
  });
}
/** Where a small house, a threshing floor or tents need level ground: x, z, metres. */
const LEVEL: readonly (readonly [number, number, number])[] = [[-221, -14.5, 5.4], [-214, 10, 6.6], [-221.6, 15, 2.6], [-72, -97, 3.6], [98, 24, 3.6], [128, 77.5, 5], [-118.6, -92.6, 5], [-267, 4, 13], [266, -26, 14]];
export interface Rodos { land: Land; things: Things }
let made: Rodos | null = null;
export function rodos(): Rodos {
  if (made) return made; const land = new Land(SIZE, true), rng = new Rng(1943), things = new Things(land, rng, true); shape(land); terraces(land); for (const [x, z, r] of LEVEL) land.pad(x, z, r); land.flat(-99, 79, -84, 96, QUAY - DECK, 7); castle(land);
  const tide = (land.tide = new Float32Array(land.n * land.n)); land.each((x, z, i) => { tide[i] = land.h[i] < 0.6 && (inside(x, z) < 9 || toBay(x, z)[0] < 50) ? SEA : DRY; });
  paint(land); made = { land, things }; dress(made); walls(things, land, LIE); return made;
}
/** Height of the land beyond the edge of the map: open sea in the south and east, the mountains of the island in the north-west, and far away in the north-east the coast of the mainland. */
export const beyond = (x: number, z: number) => {
  const s = 319 / Math.max(Math.abs(x), Math.abs(z)), r = Math.hypot(x, z), { land } = rodos(), e = land.height(x * s, z * s), out = r - r * s, n = noise(x / 190, z / 190, 851) + 0.5 * noise(x / 80, z / 80, 852), /* ravines that run down between sharp backs */ cut = (1 - 2 * Math.abs(noise(x / 230 + 0.3 * n, z / 230, 855))) * 0.6 + (1 - 2 * Math.abs(noise(x / 96, z / 96, 856))) * 0.4;
  if (e > 0.4) { const w = smoothstep(0.6, -0.9, (x / r) * 0.6 + (z / r) * 0.55); return lerp(e, 26 + 150 * w * smoothstep(0, 700, out) * (0.62 + 0.30 * n + 0.42 * cut) + 14 * n + 9 * cut, smoothstep(0, 260, out) * smoothstep(0, 10, e)) ; }
  const t = Math.atan2(x, -z), far = smoothstep(1500, 2100, r) * smoothstep(0.1, 0.45, t) * smoothstep(1.75, 1.1, t); return -6 + far * (90 + 120 * (0.55 + 0.45 * noise(t * 7, 3.3, 853)) + 40 * noise(t * 23, 1.7, 854));
};
