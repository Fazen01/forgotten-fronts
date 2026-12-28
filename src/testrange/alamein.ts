import { BASES, EDGE, FLAGS, TRACKS, alamein, beyond } from '../maps/alamein';
import { QUARRY, quarry } from '../maps/alameinclay';
import { HULKS, PARK, mines } from '../maps/alameindress';
import { plants } from '../maps/alameinwoods';
import { floors, within } from '../maps/clay';
import { EGYPT_MORNING } from '../render/Atmosphere';
import { LIMES } from '../render/Desert';
import { DRY } from '../physics/Heightfield';
import type { Area } from './areas';
const { uk, de } = BASES;
/** Floors of the quarry that lie over the ground, worked out once per cell. */
const kept = new Map<string, number[]>(), decks = (x: number, z: number): number[] => { if (x < quarry.lo[0] || x > quarry.hi[0] || z < quarry.lo[2] || z > quarry.hi[2]) return []; const k = `${x},${z}`; let l = kept.get(k); if (!l) kept.set(k, (l = floors(quarry, x, z))); return l; };
let sown: (readonly [number, number, 'm36' | 'tm35'])[] | null = null;
/** El Alamein. What stands where is decided in maps/alamein.ts, alameinclay.ts and alameindress.ts; here it is put into the world. */
export const coast: Area = {
  season: 'summer', woods: true, hills: true, sandy: true, sands: LIMES, year: 1942, sides: ['uk', 'de'], packs: ['alamein', 'rail', 'wadileiri', 'wadipiha', 'forts', 'village', 'army', 'wrecks'], stuff: ['e_rock', 'e_bed', 'e_cut', 'e_clay', 'e_reg', 'e_sand', 'e_earth', 'limewash', 'adobe', 'palmwood', 'basar', 'punos', 'aalto', 'telo', 'opus', 'sandrock'], clay: ['quarry'],
  start: { x: uk.x, z: uk.z, yaw: uk.yaw }, camps: { uk: { ...uk }, de: { ...de } }, tanks: PARK, hulks: HULKS, minefield: () => (sown ??= mines().map(([x, z]) => [x, z, x > 0 ? 'm36' : 'tm35'] as const)), air: EGYPT_MORNING, edge: EDGE,
  ranges: { high: 130, reach: 2600, seed: 8, coast: { land: beyond, sea: 0, z: -318 } },
  field: () => alamein().land.field(), water: (x, z) => { const { land } = alamein(); return land.tide?.[land.index(x, z)] ?? DRY; }, flow: () => [0.01, 0.006], trees: () => [], plants, flora: 'oasis', decks, buried: (x, y, z) => within([quarry], x, y, z), ruts: () => { const m = alamein(); return m.land.ruts(m.tracks); },
  rings: (x, y, z) => (y < QUARRY.floor + 3 && Math.hypot(x - QUARRY.x, z - QUARRY.z) < 60 && quarry.f(x, y + 3.4, z) < 0 ? 0.55 : 0),
  war: { flags: FLAGS, rules: { tickets: 220, limit: 30 * 60 }, roads: () => Object.values(TRACKS).map((l) => l.map(([x, z]) => ({ x, z }))) },
  build(g) { const m = alamein(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y, 'valkosalko'); g.flag(uk.x + 9, uk.z - 9, 'uk', 'British camp', undefined, 'valkosalko'); g.flag(de.x - 9, de.z - 9, 'de', 'German camp', undefined, 'valkosalko'); },
};
