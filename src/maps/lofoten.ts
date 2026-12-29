import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import { Land, Things, noise } from './Land';
import { covered, mouth, tunnel } from './lofotenclay';
import { dress } from './lofotendress';
import { crest, foot, inside, islet, peaks, spur, wild } from './lofotenland';
import { BASES, CABINS, CHURCH, DECK, FARM, GUNS, LANDS, SEA, SIZE, WORKS } from './lofotenplan';
import { beside, curve, type P2 } from './shapes';
/** An island in the far north, May 1944: red cabins on stilts, a steamer at the quay, a white church, a battery on the headland, and a wall of peaks behind it all. The plan behind it is in plans/lofoten. */
export * from './lofotenplan';
export { inside, islet };
const way = (p: P2[]) => curve(p, 6);
export const TRACKS = {
  /* from the beach to the farm, along the shore to the works, round the spur and over the headland to the German camp */
  west: way([[-246, 58], [-226, 44], [-208, 22], [-196, 0], [-184, -14], [-170, -20]]), shore: way([[-170, -20], [-146, -12], [-120, -14], [-96, -19], [-72, -22], [-42, -24], [-8, -22], [24, -21], [50, -17], [66, -6], [78, 5], [98, 7]]), point: way([[98, 7], [116, 16], [124, 32], [132, 48], [142, 62], [154, 62], [166, 54], [178, 44]]), head: way([[178, 44], [190, 34], [204, 18], [212, -4], [222, -30], [236, -48], [246, -58]]),
  road: way([[98, 7], [106, -1], [113, -5.4], [118.5, -6.5]]), road2: way([[166.5, -5.6], [176, -3], [190, 0], [206, 2]]),
  church: way([[-96, -19], [-92, -40], [-82, -58], [-73, -72], [-71, -79]]), back: way([[-170, -20], [-158, -58], [-138, -78], [-114, -92], [-94, -92]]), shelf: way([[-73, -72], [-52, -76], [-28, -72], [-4, -66], [22, -60], [48, -50], [64, -30], [66, -6]]),
  saddle: way([[48, -50], [72, -58], [98, -64], [120, -70], [139, -73.5], [158, -72], [184, -62], [214, -58], [246, -58]]), over: way([[116, 16], [126, 21], [136, 27], [145, 30], [154, 33], [166, 38], [178, 44]]), naust: way([[-120, -14], [-124, 6], [-134, 24], [-142, 40], [-168, 58], [-206, 72], [-232, 74]]), light: way([[190, 34], [206, 40], [220, 50], [230, 60]]),
} as const;
export const onWay = beside(Object.values(TRACKS), 12);
const S_ = { mud: 3, rock: 4, grass: 5, road: 6, heath: 7, sand: 9, dry: 10, snow: 15 } as const;
/** The meadow of the farm: green and mown; everywhere else sheep and wind keep it short. */
export const meadow = (x: number, z: number) => smoothstep(66, 52, Math.hypot((x + 172) * 0.86, (z + 10) * 0.92) + 6 * noise(x / 17, z / 17, 941));
/** Snow that is left in May: high up, and in the gullies that never see the sun. */
export const snowy = (x: number, y: number, z: number, ny: number) => { const n = noise(x / 34, z / 34, 942) + 0.5 * noise(x / 11, z / 11, 943); return smoothstep(34, 92, y + 26 * n + 60 * (0.42 - crest(x, z, 931)) * smoothstep(20, 40, y)) * smoothstep(0.42, 0.62, ny + 0.07 * n); };
function paint(land: Land) {
  const { surf } = land; land.each((x, z, i) => {
    const d = inside(x, z), q = islet(x, z), n = noise(x / 9, z / 9, 951), n2 = noise(x / 27, z / 27, 952), /* frayed edges between one ground and the next */ f = noise(x / 3.1, z / 3.1, 955) + 0.6 * noise(x / 1.7, z / 1.7, 956), w = onWay(x, z), h = land.h[i], gx = (land.height(x + 1, z) - land.height(x - 1, z)) / 2, gz = (land.height(x, z + 1) - land.height(x, z - 1)) / 2, ny = 1 / Math.sqrt(1 + gx * gx + gz * gz), wall = foot(x) - z; let s: number = S_.grass;
    if (n2 + 0.5 * n + 0.34 * f > 0.12) s = S_.heath; else if (n2 * 0.6 - 0.7 * n + 0.26 * f > 0.22) s = S_.dry; if (meadow(x, z) + 0.12 * f > 0.45) s = n2 - 0.6 * n + 0.26 * f > 0.42 ? S_.dry : S_.grass; if (Math.hypot(x - CHURCH.x, z - CHURCH.z) < 26) s = S_.grass;
    if (ny < 0.80 + 0.05 * n || (wall > 3 && ny < 0.9)) s = S_.rock; if (wall < 3 && n + 0.5 * noise(x / 31, z / 31, 953) + 0.16 * f > 0.62 && meadow(x, z) < 0.3) s = S_.rock;
    if (d < 5 + 2.4 * n && q < 0) s = x < -168 || (x > -112 && x < 118 && d < -2) || n2 > 0.1 ? S_.sand : S_.rock; if (d < -0.5 && q < 0.5) s = S_.sand; if (q > 0.5) s = q < 3 + n ? S_.rock : S_.road; if (h < 0.35 && q > -4) s = S_.sand; if (x < -150 && d < 17 + 4 * n && z > 40) s = S_.sand;
    if (d < -3 && q < -1 && h < -0.7 && n + 0.7 * noise(x / 4, z / 4, 954) > 0.42) s = S_.rock; if (snowy(x, h, z, ny) > 0.5) s = S_.snow; if (w < 1.9 + 0.3 * n) s = S_.road; if (Math.max(Math.abs(x - 96) - 19, Math.abs(z - 20) - 10.5) < 0) s = S_.road; if (Math.hypot(x - FARM.x, z - FARM.z) < 9 + 2 * n) s = S_.road; surf[i] = s as SurfaceId;
  });
}
export interface Lofoten { land: Land; things: Things }
let made: Lofoten | null = null;
export function lofoten(): Lofoten {
  if (made) return made; const land = new Land(SIZE, true), rng = new Rng(1944), things = new Things(land, rng, true), tide = (land.tide = new Float32Array(land.n * land.n).fill(DRY)); land.each((x, z, i) => { land.h[i] = wild(x, z); });
  for (const [x, z, r] of [[-176, -40, 8.5], [-146, -30, 11.5], [-163, -52, 5], [-165, -34, 9], [CHURCH.x, CHURCH.z, 13], [BASES.uk.x, BASES.uk.z, 13], [BASES.de.x, BASES.de.z, 14], [GUNS.x - 12, GUNS.z + 9, 6.5], [GUNS.x + 13, GUNS.z + 13, 6.5], [GUNS.x, GUNS.z - 2, 8], [180, 15, 9], [212, 34, 7.5], [230, 64, 4.5]] as const) land.pad(x, z, r);
  for (const k of Object.keys(TRACKS) as (keyof typeof TRACKS)[]) land.road(TRACKS[k].filter((_, i, a) => i % 6 === 0 || i === a.length - 1), { half: k === 'west' || k === 'shore' || k === 'point' || k === 'head' || k === 'road' || k === 'road2' ? 1.9 : 1.1, soft: 2.6, grade: k === 'over' || k === 'saddle' ? 0.40 : 0.17, clear: 1.4 });
  for (const [, x, z] of CABINS) if (z < -20) land.pad(x, z, 6.2, 0, 0.5);
  /* where planks meet the land it lies just as high */ for (const [x, z, r] of LANDS) land.flat(x - r * 0.6, z - r * 0.6, x + r * 0.6, z + r * 0.6, DECK - 0.06, r + 1); land.flat(-22, 64, 38, 76, DECK - 0.08, 2.4);
  land.flat(WORKS.x - 14.5, 9, WORKS.x + 20, 31, DECK - 0.08, 7); land.each((x, z, i) => { if (x > 76 && x < 114 && z > 31 && z < 42) land.h[i] = Math.min(land.h[i], lerp(DECK - 0.08, -1.2, smoothstep(31, 34, z))); if (x > -26 && x < 42 && z > 76 && z < 92) land.h[i] = Math.min(land.h[i], lerp(DECK - 0.08, -4.6, smoothstep(76.4, 79.4, z))); });
  /* the ground gives way to the rock with the road in it, and is dug down to both mouths */ { const { lo, hi } = tunnel; land.each((x, z, i) => { if (x < lo[0] - 14 || x > hi[0] + 14 || z < lo[2] - 4 || z > hi[2] + 4) return; if (covered(x, z)) { land.h[i] = Math.min(land.h[i], 3.9); land.open[i] = 1; return; } const m = mouth(x, z); if (m < land.h[i]) { land.h[i] = m; land.open[i] = 1; } }); }
  land.each((x, z, i) => { if (land.h[i] < 0.5 && (inside(x, z) < 8 || islet(x, z) > -12)) tide[i] = SEA; }); paint(land); made = { land, things }; dress(made); return made;
}
/** Height of the land beyond the edge of the map. */
export const beyond = (x: number, z: number) => { const s = 319 / Math.max(Math.abs(x), Math.abs(z)), r = Math.hypot(x, z); return peaks(x, z, lofoten().land.height(x * s, z * s), r - r * s); };
void clamp01; void spur;
