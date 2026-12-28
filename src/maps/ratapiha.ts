import { Rng } from '../core/Rng';
import { clamp, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import { floorsOf, type Floors } from './floors';
import floors from './ratapiha_floors.json';
import { Land, Things, noise } from './Land';
import { dress } from './ratapihadress';
import { BASES, HEAPS, HOUSES, HUB, PIT, SHED, SIDINGS, SPOKES, TUNNEL, main1, main2, polar, street, toPolar } from './ratapihaplan';
export * from './ratapihaplan';
/** The railway depot of Daugavpils, July 1944: the ground and everything on it. The shape of the fan is decided in ratapihaplan.ts, what lies in the lanes in ratapihadress.ts. The Germans come from the west, the Red Army from the east. Made up: the town had such yards, but no building here is a copy. */
export const SIZE = 640, N = Math.PI, S = 0, E = Math.PI / 2, W = -Math.PI / 2;
/** Floors that lie over the ground. Written by tests/ratapiha_floors.test.ts. */ export const decks = floorsOf(floors as Floors);
/** The ground round the turntable and in the shed is as high as the ballast. */ export const APRON = 0.2;
/** Is this spot on the paved ground of turntable and shed? 0 to 1. */
export const apron = (x: number, z: number) => { const [a, r] = toPolar(x, z), t = Math.abs(a), shed = smoothstep(96, 99, t) * smoothstep(SHED.r2 + 4.5, SHED.r2 + 1.5, r); return Math.max(smoothstep(27, 23.6, r), shed); };
/** Craters: x, z, radius, depth. */
export const CRATERS: [number, number, number, number][] = [
  [-60, -36, 2.6, 1.05], [-74, -52, 2.3, 0.95], [-98, -40, 2.4, 0.95], [-126, -20, 2.2, 0.85], [-52, -58, 2.2, 0.9], [-140, 10, 2.4, 0.9], [-128, 62, 2.4, 0.9], [-104, 66, 2.0, 0.8], [-150, -60, 2.3, 0.9], [-36, -56, 2.0, 0.85], [-22, -106, 2.4, 0.95], [-112, -104, 2.0, 0.8], [-6, -118, 2.1, 0.8],
  [58, -40, 2.6, 1.05], [76, -56, 2.3, 0.95], [100, -42, 2.4, 0.95], [124, -14, 2.2, 0.85], [50, -62, 2.2, 0.9], [142, 14, 2.4, 0.9], [130, 60, 2.4, 0.9], [106, 66, 2.0, 0.8], [150, -58, 2.3, 0.9], [36, -58, 2.0, 0.85], [20, -108, 2.4, 0.95], [120, -100, 2.1, 0.8], [92, -112, 2.0, 0.8],
  [-6, 118, 2.0, 0.8], [40, 112, 2.2, 0.85], [-44, 110, 2.2, 0.85],
];
/** The land without anything on it: a yard as flat as rails need it, higher ground round about. */
export function lie(x: number, z: number) { const out = Math.max(smoothstep(140, 200, Math.abs(x)), smoothstep(108, 150, z), smoothstep(-124, -160, z)); return 1.5 * out + (0.05 + 0.4 * out) * noise(x / 34, z / 34, 1) + (0.02 + 0.14 * out) * noise(x / 11, z / 11, 2); }
/** How far from the middle of the nearest track. */
export function rails(x: number, z: number) { let d = Math.min(Math.abs(z - main1(x)), Math.abs(z - main2(x))); if (Math.abs(x) < 9 && z < HUB.z && z > -80) d = Math.min(d, Math.abs(x)); for (const { from: [a, b], to: [c, e] } of SIDINGS) { const l = Math.hypot(c - a, e - b), t = clamp(((x - a) * (c - a) + (z - b) * (e - b)) / l / l, 0, 1); d = Math.min(d, Math.hypot(x - a - t * (c - a), z - b - t * (e - b))); } const [a, r] = toPolar(x, z); for (const s of SPOKES) if (r < s.to + 2) d = Math.min(d, Math.abs(r * Math.sin(((a - s.a) * Math.PI) / 180)) + (Math.abs(a - s.a) > 90 ? 99 : 0)); return d; }
export interface Depot { land: Land; things: Things }
let made: Depot | null = null;
export function ratapiha(): Depot {
  if (made) return made; const land = new Land(SIZE, true); land.tide = new Float32Array(land.n * land.n).fill(DRY);
  land.each((x, z, i) => { land.h[i] = lerp(lie(x, z), APRON, apron(x, z)); });
  /* heaps of coal and cinders */ for (const [x, z, a, b, h, t] of HEAPS) { land.around(x, z, a + 2, (i, _d, dx, dz) => { const c = Math.cos(t), s = Math.sin(t), u = (dx * c - dz * s) / a, v = (dx * s + dz * c) / b, q = Math.sqrt(u * u + v * v); if (q < 1.12) { land.h[i] += h * smoothstep(1.08, 0.12, q + 0.06 * noise((x + dx) / 2.2, (z + dz) / 2.2, 8)); if (q < 1.03) land.surf[i] = 4; } }); }
  /* what the ground is made of */
  land.each((x, z, i) => { if (land.surf[i] === 4) return; const [a, r] = toPolar(x, z), t = rails(x, z), m = noise(x / 5, z / 5, 11), g = noise(x / 2.3, z / 2.3, 12), far = Math.max(smoothstep(92, 112, r) , smoothstep(66, 84, r) * (Math.abs(a) > 92 ? 1 : 0)); let s: SurfaceId;
    if (apron(x, z) > 0.4) s = m > 0.25 ? 4 : 6; else if (t < 2.7 + 0.4 * g) s = 7; else if (Math.abs(z - street(x)) < 3.6 + 0.3 * m) s = 10; else if (Math.hypot(x + 96, z - 6) < 34 + 6 * m) s = 4; else if (far + 0.55 * m > 0.62) s = g > 0.55 ? 10 : 5; else s = m + 0.4 * g > 0.42 ? 5 : m < -0.35 ? 4 : 6; land.surf[i] = s; });
  /* paths: from the camps to the yard, to the works, through the gardens, before the station */
  const path = (p: [number, number][], half: number, k: SurfaceId = 10) => { for (let q = 0; q + 1 < p.length; q++) { const l = Math.hypot(p[q + 1][0] - p[q][0], p[q + 1][1] - p[q][1]); for (let t = 0; t <= l; t++) land.around(lerp(p[q][0], p[q + 1][0], t / l), lerp(p[q][1], p[q + 1][1], t / l), half + 1, (i, d) => { if (d < half + 0.35 * noise(i / 7, i / 1300, 13) && land.surf[i] !== 7) land.surf[i] = k; }); } };
  for (const s of [-1, 1]) { path([[s * 190, 26], [s * 160, 24], [s * 128, 14]], 2.2); path([[s * 184, 10], [s * 166, -40], [s * 158, -96], [s * 150, -116]], 1.9); path([[s * 184, 40], [s * 150, 72], [s * 110, 84], [s * 66, 88]], 1.6); path([[s * 66, 88], [s * 40, 106], [0, 114]], 1.6, 6); }
  path([[-84, -104], [-84, -120]], 5); path([[-64, -92], [-66, -118]], 2.4); path([[68, -98], [68, -118]], 6);
  /* the floor of the wagon works */ { const [, wx, wz, wy] = HOUSES.find((h) => h[0] === 'rp_halli')!, c = Math.cos(wy), q = Math.sin(wy); land.around(wx, wz, 32, (i, _d, dx, dz) => { const u = dx * c - dz * q, v = dx * q + dz * c; if (Math.abs(u) < 24 && Math.abs(v) < 7.4 + (Math.abs(u) > 17 ? -2 : 0)) land.surf[i] = 6; }); }
  /* vegetable plots */ for (const [x0, z0, w, d] of PLOTS) land.each((x, z, i) => { const u = x - x0, v = z - z0; if (Math.abs(u) < w && Math.abs(v) < d && land.surf[i] === 5) land.surf[i] = 3; });
  for (const [x, z, r, d] of CRATERS) if (rails(x, z) > r + 2.4) land.crater(x, z, r, d);
  /* the pit of the turntable */ land.around(HUB.x, HUB.z, 15, (i, d) => { if (d < 11.5) { land.h[i] = -PIT.deep; land.surf[i] = 6; } else if (d < 14.5) land.h[i] = Math.min(land.h[i], APRON - 0.06 * smoothstep(14.4, 12.6, d)); });
  /* the ash tunnel: a narrow cut with straight sides, hidden below its cover, and a way down at both ends */ const T = TUNNEL;
  land.each((x, z, i) => { const s = Math.abs(z - T.z), e = Math.max(T.x0 - x, 0, x - T.x1); if (s > 2.6 || e > T.ramp + 0.5) return; if (e < 0.6) { land.h[i] = s < 2 ? T.floor : -0.12; land.surf[i] = 6; return; } land.h[i] = s < 2 ? T.floor * clamp((T.ramp - e) / (T.ramp - 1), 0, 1) : Math.min(land.h[i], -0.12); land.surf[i] = 6; });
  const things = new Things(land, new Rng(57)); dress(things, land); return (made = { land, things });
}
/** Vegetable plots of the railwaymen: middle, half length, half depth. */ export const PLOTS: readonly (readonly [number, number, number, number])[] = [[-146, 88, 9, 5], [-112, 100, 8, 5], [-152, 108, 8, 4.5], [-88, 104, 6, 5], [146, 88, 9, 5], [112, 104, 8, 5], [152, 108, 8, 4.5], [86, 106, 6, 4]];
/** Over the tunnel or its ramps? */ export const overTunnel = (x: number, z: number, pad = 0) => Math.abs(z - TUNNEL.z) < 2.7 + pad && x > TUNNEL.x0 - TUNNEL.ramp - pad && x < TUNNEL.x1 + TUNNEL.ramp + pad;
void BASES; void polar;
