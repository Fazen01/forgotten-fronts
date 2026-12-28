import { BASES, EDGE, FLAGS, TRACKS, alamein, beyond } from '../maps/alamein';
import { HALL, QUARRY, WAYS, fromQuarry, quarry } from '../maps/alameinclay';
import { HULKS, PARK, mines } from '../maps/alameindress';
import { plants } from '../maps/alameinwoods';
import { floors, within } from '../maps/clay';
import { EGYPT_MORNING } from '../render/Atmosphere';
import { LIMES } from '../render/Desert';
import { DRY } from '../physics/Heightfield';
import type { Approach } from '../battle/War';
import type { Area } from './areas';
const { uk, de } = BASES;
/** Floors of the quarry that lie over the ground, worked out once per cell. */
const kept = new Map<string, number[]>(), decks = (x: number, z: number): number[] => { if (x < quarry.lo[0] || x > quarry.hi[0] || z < quarry.lo[2] || z > quarry.hi[2]) return []; const k = `${x},${z}`; let l = kept.get(k); if (!l) kept.set(k, (l = floors(quarry, x, z))); return l; };
let sown: (readonly [number, number, 'm36' | 'tm35'])[] | null = null;
/** Good ways to attack. Without them everybody walks straight over the open plain, and nobody uses the galleries of the quarry, the dunes behind the railway, the dry gully and the old crawl trench. */
const approaches = (): Approach[] => {
  const { land } = alamein(), g = (x: number, z: number) => ({ x, y: land.height(x, z), z }), q = (u: number, v: number, y: number) => { const [x, z] = fromQuarry(u, v); return { x, y, z }; }, l: Approach[] = [], F = QUARRY.floor, add = (to: string, want: number, ...way: Approach['way'][number][]) => l.push({ to, want, way });
  /* the gun pits: through the old crawl trench from the south-west, over the hill in the north, straight at the front trench between the mines, round the south */
  add('pits', 1.3, g(-256, 116), g(-244, 95), g(-236, 74)); add('pits', 1, g(-208, -34), g(-204, -8), g(-199, 9)); add('pits', 1.1, g(-146, 46), g(-178, 48), g(-194, 50)); add('pits', 0.9, g(-150, 104), g(-186, 92), g(-199, 80));
  /* the halt: behind the bank through the dunes, past the well, along the wagons from the east, over the ridge */
  add('halt', 1.4, g(-150, -212), g(-112, -205), g(-66, -200)); add('halt', 1.3, g(16, -206), g(-20, -204), g(-50, -199)); add('halt', 1.2, g(-30, -90), g(-24, -132), g(-40, -150)); add('halt', 1, g(-128, -92), g(-112, -124), g(-92, -146)); add('halt', 0.8, g(40, -158), g(4, -160), g(-30, -160));
  /* Kidney Ridge: up the dry gully, over the backs of the lobes, through the pass in the north */
  add('kidney', 1.5, g(28, 68), g(16, 56), g(8, 42)); add('kidney', 1, g(-66, 6), g(-46, 4), g(-24, 6)); add('kidney', 1, g(70, -8), g(46, -4), g(22, 0)); add('kidney', 0.9, g(-4, -66), g(-4, -36), g(0, -14)); add('kidney', 0.8, g(-34, 62), g(-20, 40), g(-8, 18));
  /* the quarry: the gallery behind the hill, the passage from the south through the hall, the ramp, the steps in the east */
  { const [w, , s] = WAYS, out = (p: (typeof WAYS)[number], d: number) => { const L = Math.hypot(p.b[0] - p.a[0], p.b[1] - p.a[1]); return q(p.b[0] + ((p.b[0] - p.a[0]) / L) * d, p.b[1] + ((p.b[1] - p.a[1]) / L) * d, p.b[2]); }, up = WAYS[1]; add('quarry', 1.7, g(out(up, 9).x, out(up, 9).z), out(up, 0), q(up.a[0], up.a[1], up.a[2]), q(w.a[0], w.a[1], w.a[2])); add('quarry', 1.7, g(out(s, 9).x, out(s, 9).z), out(s, 0), q(s.a[0], s.a[1], s.a[2]), q(14.6, 21, HALL.y), q(14.6, 13.4, F)); }
  add('quarry', 1, g(24.4, 147), g(33, 147.9), q(-34, 1.2, 12.6), q(-18, 1.2, F)); add('quarry', 0.9, g(150, 150), g(128, 146), q(33, -8, F + 2 * QUARRY.step));
  /* the dummy camp: the dip in the north, from the sea side of the ridge, along the slit trenches in the south */
  add('dummies', 1.2, g(186, -96), g(206, -88), g(219, -78)); add('dummies', 1, g(150, -40), g(182, -44), g(198, -46)); add('dummies', 1.1, g(196, 14), g(214, -14), g(220, -30)); add('dummies', 0.9, g(286, -96), g(268, -78), g(248, -66)); return l;
};
/** El Alamein. What stands where is decided in maps/alamein.ts, alameinclay.ts and alameindress.ts; here it is put into the world. */
export const coast: Area = {
  season: 'summer', woods: true, hills: true, sandy: true, sands: LIMES, year: 1942, sides: ['uk', 'de'], packs: ['alamein', 'outpost', 'rail', 'wadileiri', 'wadipiha', 'forts', 'village', 'army', 'wrecks'], stuff: ['e_rock', 'e_bed', 'e_cut', 'e_clay', 'e_reg', 'e_sand', 'e_earth', 'limewash', 'adobe', 'palmwood', 'basar', 'punos', 'aalto', 'telo', 'opus', 'sandrock', 'lehti'], clay: ['quarry'],
  start: { x: uk.x, z: uk.z, yaw: uk.yaw }, camps: { uk: { ...uk }, de: { ...de } }, tanks: PARK, hulks: HULKS, minefield: () => (sown ??= mines().map(([x, z]) => [x, z, x > 0 ? 'm36' : 'tm35'] as const)), air: EGYPT_MORNING, edge: EDGE,
  ranges: { high: 130, reach: 2600, seed: 8, smoke: [[-860, 120, 300, 70], [-720, 640, 240, 60], [880, -90, 210, 46], [120, 930, 330, 85], [560, 760, 190, 44]], coast: { land: beyond, sea: 0, z: -318 } },
  field: () => alamein().land.field(), water: (x, z) => { const { land } = alamein(); return land.tide?.[land.index(x, z)] ?? DRY; }, flow: () => [0.01, 0.006], trees: () => [], plants, flora: 'oasis', decks, buried: (x, y, z) => within([quarry], x, y, z), ruts: () => { const m = alamein(); return m.land.ruts(m.tracks); },
  words: [['Mediterranean Sea', 40, -232], ['White dunes', -270, -222], ['Mines', -170, -30], ['Mines', 137, 22], ['The Well', -34, -104], ['Salt pan', -190, -54]],
  rings: (x, y, z) => (y < QUARRY.floor + 3 && Math.hypot(x - QUARRY.x, z - QUARRY.z) < 60 && quarry.f(x, y + 3.4, z) < 0 ? 0.55 : 0),
  war: { flags: FLAGS, rules: { tickets: 220, limit: 30 * 60 }, assaults: { first: [90, 120], every: [50, 75], gather: 24, last: 60 }, approaches, roads: () => Object.values(TRACKS).map((l) => l.map(([x, z]) => ({ x, z }))) },
  build(g) { const m = alamein(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y, 'valkosalko'); g.flag(uk.x + 9, uk.z - 9, 'uk', 'British camp', undefined, 'valkosalko'); g.flag(de.x - 9, de.z - 9, 'de', 'German camp', undefined, 'valkosalko'); },
};
