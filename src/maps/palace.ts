import { Rng } from '../core/Rng';
import { clamp01, lerp, smoothstep } from '../core/math';
import { DRY, type SurfaceId } from '../physics/Heightfield';
import { Land, Things, noise } from './Land';
import { beside, curve, seg, type P2 } from './shapes';
import { BASIN, BREACH, GARDEN, GLASS, HEAP, HIGH, ISLAND, LOW, MAZE, PLATEAU, POND, ROUND, RUIN, SIZE, STABLES } from './palaceplan';
import { garden, glass, house, park, yard } from './palacesites';
import { CRATERS, dress } from './palacedress';
/** The palace in Courland, October 1944. In the middle a yellow palace on its terrace; east of it a French garden of straight lines with a maze and a glasshouse, west of it an English park with a pond and a ruin. The plan behind it is in plans/palace. */
import { MOUTH, covered, sculpture } from './palaceclay';
import { mound, pond, wild } from './palaceland';
export * from './palaceplan';
export { pond };
const box = (b: { x0: number; x1: number; z0: number; z1: number }, x: number, z: number) => Math.hypot(Math.max(b.x0 - x, 0, x - b.x1), Math.max(b.z0 - z, 0, z - b.z1));
function shape(land: Land, tide: Float32Array) {
  land.each((x, z, i) => {
    let h = wild(x, z); h = Math.max(h, mound(x, z, h)); const d = pond(x, z), island = Math.hypot(x - ISLAND.x, z - ISLAND.z) < 14; if (d < 16) h = Math.min(h, d > 0 ? POND + 0.12 + (island ? 0.28 : 0.16) * d + 0.02 * d * d : POND - 0.12 - 1.5 * smoothstep(0, -7, d) - 0.5 * smoothstep(-6, -14, d)); if (island && d > 0) h = Math.min(h, ISLAND.y + 0.3 * noise(x / 3, z / 3, 714)); if (d < 1.2) tide[i] = POND; land.h[i] = h;
  });
}
// ------------------------------------------------------------------ ways
const way = (p: P2[]) => curve(p, 6);
export const TRACKS = {
  /* the old lime avenue in the north, from the stables to the glasshouse */ limes: way([[-246, -96], [-200, -112], [-150, -124], [-60, -127], [0, -127], [60, -127], [150, -124], [206, -108], [246, -84]]), drive: way([[-246, 6], [-236, -14], [-228, -40]]), yard: way([[-166, -40], [-150, -56], [-130, -92], [-112, -122]]),
  /* through the English park */ meadow: way([[-166, -40], [-138, -30], [-112, -14], [-86, -22], [-64, -34], [-48, -36]]), bridges: way([[-112, -14], [-116, -2], [-112, 6]]), isle: way([[-106, 45], [-105, 52], [-105, 58]]), shore: way([[-196, -12], [-196, 14], [-188, 44], [-180, 66], [-160, 74], [-138, 70]]), round: way([[-138, 70], [-130, 96], [-112, 112], [-88, 110], [-70, 96], [-58, 74], [-50, 56], [-42, 40]]), climb: way([[-88, 110], [-80, 98], [-84, 84], [-94, 80]]), camp: way([[-246, 6], [-232, 30], [-214, 58], [-198, 78], [-160, 74]]),
  /* the French garden */ axis: way([[0, 46], [0, 80], [0, 112], [0, 146]]), tunnel: way([[48, -36], [66, -36], [106, -36], [146, -36]]), garden: way([[42, 6], [70, 6], [110, 2], [146, -4]]), maze: way([[42, 36], [58, 46], [75, 62]]), south: way([[121, 76], [142, 66], [160, 40], [176, 14], [188, 8]]), orchard: way([[60, -127], [78, -100], [104, -80], [140, -70], [160, -66]]), camp2: way([[246, 4], [232, -10], [214, -30]]), long: way([[246, 4], [234, 40], [206, 74], [170, 100], [130, 110], [98, 108], [98, 97]]),
} as const;
export const onWay = beside(Object.values(TRACKS), 12);
/** The ha-ha: a sunken wall that keeps the cattle out of the park without spoiling the view. Good for creeping along unseen. */
export const HAHA: Record<'west' | 'east', P2[]> = { west: [[-236, 36], [-222, 76], [-196, 106], [-160, 126], [-120, 134], [-70, 132], [-36, 134]], east: [[36, 134], [70, 136], [110, 132], [152, 122], [190, 102], [220, 66], [238, 34]] };
// ------------------------------------------------------------------ the kinds of ground
const S_ = { mud: 3, grass: 5, road: 6, floor: 7, bed: 9, dry: 10, rubble: 15 } as const;
/** How thick the trees stand, 0 to 1: a park with single trees, woods only outside. */
export const wood = (x: number, z: number) => { const n = noise(x / 31, z / 31, 751) + 0.4 * noise(x / 12, z / 12, 752); return clamp01(Math.max(smoothstep(-150, -166, z + 6 * n), smoothstep(-262, -276, x + 5 * n), smoothstep(262, 276, x + 5 * n), smoothstep(146, 162, z + 6 * n) * smoothstep(26, 60, Math.abs(x)))); };
/** Gravel ways between the flower beds. */
export const alley = (x: number, z: number) => { const a = Math.abs(x); if (box(GARDEN, x, z) > 0) return false; return a < 2.8 || Math.abs(a - 21) < 1.6 || a > 39 || z < -21.5 || Math.abs(z + 1) < 1.6 || z > 43 || Math.hypot(x - ROUND.x, z - ROUND.z) < ROUND.r + 5; };
function paint(land: Land) {
  const { surf } = land; land.each((x, z, i) => {
    const n = noise(x / 9, z / 9, 761), n2 = noise(x / 26, z / 26, 762), /* the wind frays the edge of the fallen leaves and leaves bare places */ f = noise(x / 2.7, z / 2.7, 763) + 0.7 * noise(x / 5.3, z / 5.3, 764), leaves = (t: number) => t + 0.42 * f + 0.16 * n > 0.5, d = pond(x, z), w = onWay(x, z), P = box(PLATEAU, x, z), G = box(GARDEN, x, z); let s: number = S_.grass;
    if ((x < -52 || z > 60 || z < -132) && n2 + 0.35 * n > -0.08) s = S_.dry; if (Math.abs(x) < 246 && leaves(smoothstep(17, 8, Math.abs(z + 127)) * smoothstep(246, 228, Math.abs(x)))) s = S_.floor; if (z > 44 && leaves(smoothstep(12.5, 4, Math.abs(Math.abs(x) - 16)) * smoothstep(44, 56, z) * smoothstep(214, 176, z))) s = S_.floor; if (leaves(1.25 * wood(x, z))) s = S_.floor;
    { const m = Math.hypot(x - RUIN.x, z - RUIN.z); if (m > 7 && m < 27 + 3 * n) s = n2 + n > 0.5 ? S_.grass : S_.floor; } if (d < 1.6 + 0.8 * n) s = S_.bed; if (G <= 0) s = alley(x, z) ? S_.road : S_.grass; if (P < 0.2) s = z > -42 || (Math.abs(x) < 25 && z < -66 && (Math.abs(x) < 4 || Math.hypot(x, (z + 90) * 1.1) > 13)) || z < -108 ? S_.road : S_.grass;
    if (z >= HEAP.z - 0.5 && z < HEAP.z + 10 + n && Math.abs(x - HEAP.x) < 4.8 + 0.5 * n) s = S_.rubble; if (Math.abs(x - BREACH.x) < 2.2 && z >= BREACH.z && z < BREACH.z + 6) s = S_.rubble; if (box(STABLES, x, z) < 1 + n) s = S_.road; if (box({ x0: -226, x1: -200, z0: -12, z1: 18 }, x, z) < 1 + n) s = S_.mud; if (box(GLASS, x, z) < 1) s = S_.road; if (x > 152 && x < 184 && z > -58 && z < 0 && Math.abs(((x - 152) % 8) - 4) < 2.9 && Math.abs(z + 36) > 3) s = S_.mud; if (box(MAZE, x, z) < 2) s = S_.road;
    if (w < (Math.abs(z + 127) < 14 ? 2.6 : 1.7) + 0.3 * n && d > 0 && P > 0 && G > 0) s = S_.road; surf[i] = s as SurfaceId;
  });
}
export interface Palace { land: Land; things: Things }
let made: Palace | null = null;
export function palace(): Palace {
  if (made) return made; const land = new Land(SIZE, true), rng = new Rng(1944), things = new Things(land, rng, true), tide = (land.tide = new Float32Array(land.n * land.n).fill(DRY)); shape(land, tide);
  land.flat(PLATEAU.x0, PLATEAU.z0, PLATEAU.x1, PLATEAU.z1, HIGH, 13); land.flat(STABLES.x0, STABLES.z0, STABLES.x1, STABLES.z1, STABLES.y, 9); land.flat(GLASS.x0, GLASS.z0, GLASS.x1, GLASS.z1, GLASS.y, 9); land.flat(MAZE.x0, MAZE.z0, MAZE.x1, MAZE.z1, MAZE.y, 8);
  for (const k of Object.keys(TRACKS) as (keyof typeof TRACKS)[]) land.road(TRACKS[k].filter((_, i, a) => i % 6 === 0 || i === a.length - 1), { half: k === 'limes' ? 2.8 : 1.8, soft: 3.2, grade: k === 'climb' ? 0.42 : 0.14, clear: 1.6 });
  land.each((x, z, i) => { const G = box(GARDEN, x, z); if (z > PLATEAU.z1 + 0.6 && G < 9) land.h[i] = lerp(land.h[i], LOW, smoothstep(9, 0, G)); if (z > PLATEAU.z1 && z < GARDEN.z0 + 1 && Math.abs(x) < 48) land.h[i] = LOW; if (Math.abs(x - BREACH.x) < 2.6 && z >= BREACH.z && z < -20) land.h[i] = Math.max(land.h[i], HIGH - (HIGH - LOW) * clamp01((z - BREACH.z) / 5)); if (z >= HEAP.z && z < HEAP.z + 11) land.h[i] += 5.75 * clamp01(1 - (z - HEAP.z) / 9.5) * clamp01((4.6 - Math.abs(x - HEAP.x)) / 2.6); const r = Math.hypot(x - ROUND.x, z - ROUND.z); if (r < ROUND.r) { land.h[i] = LOW - 0.95 * smoothstep(ROUND.r + 0.2, ROUND.r - 0.8, r); tide[i] = BASIN; } });
  for (const p of Object.values(HAHA)) land.gully(p, 1.45, 1.2, 2.4); land.each((x, z, i) => { if (tide[i] === POND && onWay(x, z) < 1.8 && land.h[i] > POND + 0.1) tide[i] = DRY; });
  /* the ground gives way to the rock with the grotto in it, and is dug down to its mouth */ { const { lo, hi } = sculpture; land.each((x, z, i) => { if (x < lo[0] || x > hi[0] || z < lo[2] - 8 || z > hi[2]) return; if (covered(x, z)) { land.h[i] = Math.min(land.h[i], 2.3); land.open[i] = 1; return; } const u = x - RUIN.x, v = RUIN.z - z; if (v > MOUTH.v - 1 && v < MOUTH.v + 9 && Math.abs(u) < 6) land.h[i] = Math.min(land.h[i], MOUTH.y - 0.12 + Math.max(0, Math.abs(u) - 1.9) * 0.9 + 0.06 * Math.max(0, v - MOUTH.v - 2)); }); }
  paint(land); for (const [x, z, r, deep] of CRATERS) land.crater(x, z, r, deep); made = { land, things }; house(made); garden(made); park(made); yard(made); glass(made); dress(made); void seg; return made;
}
/** Raked gravel: no grass creeps into it, as it would between the tracks of carts. */
export const raked = () => { const { land } = palace(); return { n: land.n, data: Uint8Array.from(land.surf, (s, i) => { if (s !== S_.road) return 0; const x = (i % land.n) - SIZE / 2, z = Math.floor(i / land.n) - SIZE / 2; return box(PLATEAU, x, z) < 1 || box(GARDEN, x, z) < 1 || box(STABLES, x, z) < 1 || box(GLASS, x, z) < 1 || box(MAZE, x, z) < 1 ? 255 : 150; }) }; };
/** Height of the land beyond the edge of the map: fields and woods of a flat country, low blue hills, in the north-west a strip of sea. */
export const beyond = (x: number, z: number) => { const s = 319 / Math.max(Math.abs(x), Math.abs(z)), r = Math.hypot(x, z), { land } = palace(), e = land.height(x * s, z * s), out = r - r * s, n = noise(x / 210, z / 210, 771) + 0.5 * noise(x / 90, z / 90, 772); return lerp(e, 7 + 9 * n + 26 * smoothstep(500, 1900, out) * (0.8 + 0.5 * noise(x / 420, z / 420, 773)), smoothstep(0, 260, out)); };
