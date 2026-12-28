import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import { Land, Things, noise } from './Land';
import { beside, curve, seg, type P2 } from './shapes';
import { CARTS, FARMYARD, FLIGHT, HILL, HUTS, LAKE, SIZE, TEMPLES, YARD, outward, stairAt } from './burmaplan';
import { dress } from './burmadress';
import { hillside } from './burmahill';
import { SMALL } from './burmaclay';
import { mill, monastery, village } from './burmasites';
/** The golden hill, central Burma, January 1945. A wooded hill with a golden pagoda in the middle; round it, like places on the rim of a wheel, a teak monastery, a village in a lake, brick temples in the forest and a rice mill among flooded fields. The plan behind it is in plans/burma. */
export * from './burmaplan';
// ------------------------------------------------------------------ the shape of the land
const SHORE: P2[] = [[-430, 122], [-330, 120], [-262, 116], [-214, 126], [-172, 112], [-132, 90], [-92, 81], [-50, 77], [0, 77], [44, 79], [70, 80], [86, 66], [112, 60], [132, 72], [144, 96], [176, 99], [214, 103], [262, 114], [330, 120], [430, 122]];
/** Metres inland from the lake (negative: out in the water). */
export const inland = (x: number, z: number) => { for (let i = 0; i + 1 < SHORE.length; i++) if (x <= SHORE[i + 1][0]) { const [a, y] = SHORE[i], [b, w] = SHORE[i + 1], t = clamp01((x - a) / (b - a)); return (lerp(y, w, t * t * (3 - 2 * t)) - z) * 0.9 + 1.8 * noise(x / 14, z / 14, 911) + 0.7 * noise(x / 5, z / 5, 912); } return 0; };
/** The rice fields in the east: an even slope, before it was built into steps. */
export const EVEN = (x: number, z: number) => 0.85 + 0.0262 * Math.max(0, 101 - z) + 0.9 * noise(x / 62, z / 62, 921) + 0.25 * noise(x / 24, z / 24, 922);
export const MILLYARD = { x0: 118, x1: 186, z0: 12, z1: 62, y: 2.6 } as const;
/** Hills of rice husks behind the mill: middle, how wide, how high. */
export const HUSKS = [[157, 20.4, 6.8, 3.6], [147.4, 18.2, 5.6, 2.7], [166.8, 17.6, 4.6, 1.9], [138.6, 21.4, 4.2, 1.7]] as const;
const box = (b: { x0: number; x1: number; z0: number; z1: number }, x: number, z: number) => Math.hypot(Math.max(b.x0 - x, 0, x - b.x1), Math.max(b.z0 - z, 0, z - b.z1));
/** 1 = rice fields. */
export const rice = (x: number, z: number) => smoothstep(88, 96, x + 4 * noise(z / 20, 3.1, 923)) * smoothstep(-72, -60, z + 7 * noise(x / 26, 5.2, 924)) * smoothstep(5, 12, inland(x, z)) * smoothstep(5, 9, box(MILLYARD, x, z)) * smoothstep(312, 300, x) * smoothstep(56, 62, outward(x, z)) * smoothstep(13, 19, Math.hypot(x - 250, z + 12));
/** The land as it was before people came. */
const wild = (x: number, z: number) => {
  const d = inland(x, z), n = 1.1 * noise(x / 44, z / 44, 901) + 0.5 * noise(x / 16, z / 16, 902) + 0.16 * noise(x / 5.5, z / 5.5, 903), west = smoothstep(-70, -200, x), north = smoothstep(-70, -140, z); let h = 3.1 + n * (0.55 + 0.7 * Math.max(west, north)) + 1.9 * west + 2.0 * north;
  h += smoothstep(-154, -250, z) * (13 + 9 * noise(x / 60, z / 60, 904)) + smoothstep(-268, -320, x) * 9 + smoothstep(272, 320, x) * 3 * smoothstep(40, -40, z);
  { const e = smoothstep(82, 104, x); h = lerp(h, EVEN(x, z) + 0.15 * n, e * smoothstep(-84, -62, z)); }
  /* low mounds in the forest that break long views */ for (const [a, b, r, u] of [[-104, -66, 15, 3.4], [-196, -84, 20, 4.2], [-84, -116, 17, 3.2], [-206, 44, 18, 3.4], [-112, 34, 14, 2.6], [86, -92, 15, 3.4], [148, -112, 20, 4.4], [214, -74, 18, 3.0], [-60, -140, 16, 3.4], [102, -138, 15, 3.6]] as const) h += u * Math.exp(-(((x - a) ** 2 + (z - b) ** 2) / (r * r)));
  h = Math.min(h, 0.22 + Math.max(0, d) * 0.085 + 0.02 * Math.max(0, d - 8) ** 1.35); if (d < 0) h = -0.18 - 0.62 * smoothstep(0, -9, d) - 1.9 * smoothstep(152, 186, z) + 0.12 * noise(x / 6, z / 6, 905); return h;
};
/** The hill: a wall round the court, a wooded slope, the ring path, another slope. */
const hill = (e: number, h: number, n: number) => {
  const { top, ring, foot } = HILL; if (e <= 0.55) return top - 0.16; if (e < HILL.in) return lerp(ring, top - 3.5, clamp01((HILL.in - e) / (HILL.in - 1)) ** 1.12) + n * smoothstep(1, 5, e) * smoothstep(HILL.in, HILL.in - 5, e) * 0.9; if (e < HILL.out) return ring;
  const t = clamp01((e - HILL.out) / 26), y = lerp(ring, foot, t ** 0.86) + n * smoothstep(HILL.out, HILL.out + 5, e); return e > 46 ? lerp(y, h, smoothstep(46, 60, e)) : Math.max(y, Math.min(h, y + 1));
};
/** How far the four stairways reach to the side: half their width with their walls. */
const STAIRS = [{ ax: -1, az: 0, w: 3.1 }, { ax: 1, az: 0, w: 3.1 }, { ax: 0, az: 1, w: 5.2 }] as const;
function shape(land: Land) {
  land.each((x, z, i) => {
    const e = outward(x, z); let h = wild(x, z); if (e < 62) h = hill(e, h, 1.2 * noise(x / 10, z / 10, 931) + 0.5 * noise(x / 4, z / 4, 932));
    for (const s of STAIRS) { const u = (x - HILL.x) * s.ax + (z - HILL.z) * s.az, v = Math.abs((x - HILL.x) * s.az - (z - HILL.z) * s.ax); if (u > 28.4 && u < 82 && v < s.w + 3) h = lerp(h, stairAt(u) - (u < 75 && !(u > 53 && u < 57) ? 0.28 : 0.02), smoothstep(s.w + 1.6, s.w - 0.4, v) * smoothstep(82, 75, u)); }
    land.h[i] = h;
  });
}
// ------------------------------------------------------------------ the rice fields
export type Crop = 'ripe' | 'mirror' | 'young' | 'stubble' | 'lotus';
const STEP = 0.5, WIDE = 31; let plain: Float32Array | null = null;
const hash = (a: number, b: number) => { const t = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return t - Math.floor(t); };
/** Which plot: its step, its number in the row, and how many metres to the next dyke. */
export const plotAt = (x: number, z: number): [k: number, c: number, d: number] => { const N = EVEN(x, z), q = 0.6, g = Math.max(0.012, Math.hypot(EVEN(x + q, z) - EVEN(x - q, z), EVEN(x, z + q) - EVEN(x, z - q)) / (2 * q)), a = N / STEP, k = Math.floor(a), f = a - k, u = (x + 5 * noise(z / 34, k * 3.7, 941) + hash(k, 1) * WIDE) / WIDE, c = Math.floor(u), v = (u - c) * WIDE; return [k, c, Math.min((f * STEP) / g, ((1 - f) * STEP) / g, v, WIDE - v)]; };
export const cropOf = (k: number, c: number): Crop => { const q = hash(k * 1.7, c + 9.1); return q < 0.36 ? 'ripe' : q < 0.60 ? 'mirror' : q < 0.78 ? 'young' : q < 0.94 ? 'stubble' : 'lotus'; };
const wetCrop = (c: Crop) => c === 'mirror' || c === 'young' || c === 'lotus';
function fields(land: Land, tide: Float32Array) {
  plain = land.h.slice(); land.each((x, z, i) => {
    const w = rice(x, z); if (w <= 0.02) return; const [k, c, d] = plotAt(x, z), level = k * STEP + 0.1, crop = cropOf(k, c), wet = wetCrop(crop), dyke = smoothstep(1.35, 0.55, d), floor = level + (wet ? (crop === 'lotus' ? -0.42 : -0.14) * smoothstep(1.2, 2.4, d) : 0.04 * noise(x / 3, z / 3, 942));
    /* on the lower side the bank falls to the next plot */ land.h[i] = lerp(plain![i], lerp(floor, level + 0.40, dyke), w); if (wet && w > 0.985) tide[i] = level + 0.06; if (w > 0.4) land.open[i] = 1;
  });
}
// ------------------------------------------------------------------ ways
const way = (p: P2[]) => curve(p, 6);
export const TRACKS = {
  /* from the British camp to the monastery, and on to the western stairway */ camp: way([[-246, 14], [-222, 6], [-202, -10], [-186, -26], [-172, -28], [-145, -29]]), avenue: way([[-145, -29], [-122, -28], [-110, -26], [-94, -14], [-82, -8]]),
  /* the rim of the wheel, all round the foot of the hill */ rim: way([[-82, -8], [-83, 20], [-74, 48], [-52, 65], [-24, 71], [0, 72], [28, 71], [56, 62], [76, 44], [83, 18], [82, -8], [82, -36], [70, -64], [46, -84], [20, -91], [-6, -92], [-34, -88], [-62, -72], [-80, -44], [-82, -8]]),
  /* the bamboo path in the north */ bamboo: way([[-149, -62], [-147, -72], [-134, -88], [-106, -98], [-70, -106], [-36, -112], [-2, -113], [8, -113]]), grass: way([[246, -12], [232, -42], [200, -68], [156, -88], [108, -104], [72, -112], [52, -114]]),
  /* the fields */ mill: way([[82, -8], [98, -2], [114, 14], [126, 32], [135, 36.7]]), east: way([[178, 37], [198, 12], [222, -6], [246, -12]]), quay: way([[153, 58], [154, 72], [150.6, 84]]), long: way([[246, -12], [250, 24], [236, 58], [206, 82], [176, 78], [154, 76]]),
  /* the west shore */ shore: way([[-246, 14], [-238, 42], [-214, 74], [-178, 88], [-140, 78], [-104, 72], [-74, 71], [-52, 65]]), farm: way([[-246, 14], [-222, 32], [-200, 47], [-180, 52.5], [-164, 53], [-146, 47], [-130, 40]]), garden: way([[-145, -29], [-145, -8], [-142, 12], [-130, 40], [-114, 62], [-104, 72]]),
  /* up from the temples to the little gate in the north */ climb: way([[14, -91], [22, -80], [30, -70], [26, -62]]), cleft: way([[14, -61.5], [6, -57], [-4, -53], [-10, -47], [-10, -37.4]]),
} as const;
export const onWay = beside(Object.values(TRACKS), 12);
/** The sunken ox road: a second way through the forest, deep enough to hide in. */
export const OXROAD: P2[] = [[-232, -30], [-204, -58], [-176, -86], [-142, -106], [-104, -122], [-62, -126], [-24, -128], [6, -124]];
/** The ditch that brings the water from the fields to the mill. */
export const DITCH: P2[] = [[228, -40], [214, -14], [206, 14], [200, 40], [189, 52]];
// ------------------------------------------------------------------ the kinds of ground
const S_ = { mud: 3, rock: 4, grass: 5, road: 6, floor: 7, field: 8, bed: 9, dry: 10 } as const;
/** How thick the forest stands, 0 to 1. */
export const wood = (x: number, z: number) => {
  const e = outward(x, z), n = noise(x / 27, z / 27, 951) + 0.4 * noise(x / 11, z / 11, 952), west = smoothstep(-86, -112, x) * smoothstep(30, -6, z + 10 * noise(x / 30, 2.2, 953)), north = smoothstep(-84, -100, z) * smoothstep(120, 84, x + 10 * noise(z / 22, 4.4, 954)), slope = e > 1 && e < 58 ? 0.75 * smoothstep(58, 48, e) : 0;
  return clamp01(Math.max(west, north, slope, 0.8 * smoothstep(-150, -172, z), 0.8 * smoothstep(-262, -280, x)) * (0.86 + 0.5 * n));
};
/** Tall elephant grass between the fields and the temples. */
export const elephant = (x: number, z: number) => smoothstep(84, 104, x) * smoothstep(-62, -78, z + 6 * noise(x / 24, 1.4, 955)) * smoothstep(-150, -138, z) * smoothstep(262, 236, x) * smoothstep(-0.75, -0.35, noise(x / 21, z / 21, 956));
function paint(land: Land, tide: Float32Array) {
  const { surf, h } = land; land.each((x, z, i) => {
    const d = inland(x, z), e = outward(x, z), w = onWay(x, z), n = noise(x / 9, z / 9, 961), n2 = noise(x / 23, z / 23, 962); let s: number = S_.grass;
    if (n2 + 0.4 * n > 0.18) s = S_.dry; if (wood(x, z) > 0.42 + 0.15 * n) s = S_.floor; if (elephant(x, z) > 0.4) s = S_.dry; if (e < 58 && e > 1) s = n > 0.32 ? S_.floor : n + 0.8 * n2 > -0.12 ? S_.dry : S_.grass;
    if (e > 1 && e < HILL.in - 1 && n + 0.6 * n2 > 0.42) s = S_.rock; if (d < 5 + 2 * n) s = S_.bed;
    const r = rice(x, z); if (r > 0.6) { const [k, c, q] = plotAt(x, z), crop = cropOf(k, c); s = q < 1.1 + 0.2 * n ? S_.grass : crop === 'ripe' ? S_.field : crop === 'stubble' ? S_.dry : S_.mud; }
    if (box(MILLYARD, x, z) < 2 + 2 * n) s = S_.road; if (box(YARD, x, z) < 0.2 && w > 1.9 + 0.4 * n) s = n2 + 0.6 * n > 0.12 ? S_.grass : S_.road; if (box({ x0: TEMPLES.x - 22, x1: TEMPLES.x + 22, z0: TEMPLES.z - 18, z1: TEMPLES.z + 18 }, x, z) < 2 && n > -0.2) s = S_.grass;
    if (e > HILL.in + 0.3 && e < HILL.out - 0.3) s = S_.road; if (w < 1.75 + 0.35 * n && d > 0) s = S_.road; if (d < 0) s = S_.bed; if (e < 1) s = S_.rock; for (const [a, b, q] of HUSKS) if (Math.hypot(x - a, z - b) < q * 0.8 + 0.4 * n) s = S_.dry; surf[i] = s as SurfaceId; void tide; void h;
  });
}
export interface Burma { land: Land; things: Things }
let made: Burma | null = null;
export function burma(): Burma {
  if (made) return made; const land = new Land(SIZE, true), rng = new Rng(1945), things = new Things(land, rng, true); shape(land); const tide = (land.tide = new Float32Array(land.n * land.n).fill(DRY));
  land.flat(YARD.x0 - 2, YARD.z0 - 2, YARD.x1 + 2, YARD.z1 + 2, YARD.y, 9); land.flat(TEMPLES.x - 21, TEMPLES.z - 18, TEMPLES.x + 21, TEMPLES.z + 18, 4.8, 10); land.flat(FARMYARD.x0, FARMYARD.z0, FARMYARD.x1, FARMYARD.z1, FARMYARD.y, 9); fields(land, tide); land.flat(MILLYARD.x0, MILLYARD.z0, MILLYARD.x1, MILLYARD.z1, MILLYARD.y, 7); for (const s of SMALL) land.flat(s.x - 3.6, s.z - 3.6, s.x + 3.6, s.z + 3.6, s.y, 5); for (const [x, z, r, h] of HUSKS) land.bump(x, z, r, r * 0.92, h, x);
  for (const k of ['camp', 'avenue', 'bamboo', 'grass', 'mill', 'east', 'quay', 'long', 'shore', 'garden', 'farm'] as const) land.road(TRACKS[k].filter((_, i, a) => i % 6 === 0 || i === a.length - 1), { half: 1.9, soft: 3.2, grade: 0.14, clear: 1.6 }); for (const k of ['climb', 'cleft'] as const) land.road(TRACKS[k].filter((_, i, a) => i % 6 === 0 || i === a.length - 1), { half: 1.5, soft: 2.4, grade: 0.42, clear: 1.2 });
  for (const [x, z] of [...HUTS, ...CARTS]) { const y = land.pad(x, z, 2.6, 0.1, 0.7); land.around(x, z, 3, (i) => { if (land.h[i] > y - 0.3) tide[i] = DRY; }); }
  land.gully(OXROAD, 1.35, 1.6, 2.6); land.gully(DITCH, 1.2, 1.2, 2.2); land.each((x, z, i) => { if (inland(x, z) < 9 && land.h[i] < 0.5 && z > 40) tide[i] = LAKE; else if (tide[i] > DRY && (onWay(x, z) < 3.4 || seg(x, z, DITCH)[0] < 4.5)) tide[i] = DRY; });
  /* wherever the water of a field ends, an earth bank holds it: else its edge would stand in the air */ { const n = land.n, was = land.h.slice(), R = 4; for (let j = R; j < n - R; j++) for (let k = R; k < n - R; k++) { const i = j * n + k, l = tide[i]; if (l <= DRY || l === LAKE) continue; if (tide[i - 1] > DRY && tide[i + 1] > DRY && tide[i - n] > DRY && tide[i + n] > DRY && tide[i - n - 1] > DRY && tide[i - n + 1] > DRY && tide[i + n - 1] > DRY && tide[i + n + 1] > DRY) continue; for (let v = -R; v <= R; v++) for (let u = -R; u <= R; u++) { const o = i + v * n + u; if (tide[o] > DRY) continue; land.h[o] = Math.max(land.h[o], Math.min(l + 0.13 + 0.05 * noise(k + u, j + v, 947) - 0.34 * Math.max(0, Math.hypot(u, v) - 1.5), was[o] + 0.9)); } } }
  paint(land, tide); made = { land, things }; hillside(made); monastery(made); village(made); mill(made); dress(made); return made;
}
/** Height of the land beyond the edge of the map: the lake goes on in the south to blue mountains, forested hills stand in the north and west, flat fields lie in the east. */
export const beyond = (x: number, z: number) => {
  const s = 319 / Math.max(Math.abs(x), Math.abs(z)), r = Math.hypot(x, z), { land } = burma(), e = land.height(x * s, z * s), out = r - r * s, n = noise(x / 190, z / 190, 971) + 0.5 * noise(x / 80, z / 80, 972), t = Math.atan2(x, -z);
  const far = smoothstep(1300, 2000, r), lake = -6 + far * (120 + 150 * (0.5 + 0.5 * noise(t * 6, 3.3, 974)) + 50 * noise(t * 19, 1.7, 975));
  /* where shore and lake meet on the edge of the map, land passes into water softly, softer the farther away: else the hills would end as if cut with a knife */ let k = smoothstep(-0.1, 0.25, e); if (out > 40) { let sum = 0; for (let j = -6; j <= 6; j++) { const a = t + j * 0.05, u = Math.sin(a), v = -Math.cos(a), q = 319 / Math.max(Math.abs(u), Math.abs(v)); sum += smoothstep(-0.1, 0.25, land.height(u * q, v * q)); } k = lerp(k, sum / 13, smoothstep(40, 420, out)); }
  if (k <= 0) return lake; const up = smoothstep(0.75, -0.8, (x / r) * 0.75 + (z / r) * 0.7); return lerp(lake, lerp(e, 6 + (20 + 130 * smoothstep(200, 1300, out)) * up * (0.8 + 0.35 * n) + 5 * n + 90 * smoothstep(1200, 2100, out) * (0.6 + 0.4 * noise(t * 9, 2.2, 973)), smoothstep(0, 240, out)), k);
};
export { FLIGHT, clamp01 };
