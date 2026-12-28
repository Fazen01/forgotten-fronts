import { BASES, EDGE, FLAGS, SEA, TRACKS, beyond, rodos } from '../maps/rodos';
import { CISTERN, castleRock } from '../maps/rodosclay';
import { floors, within } from '../maps/clay';
import { plants } from '../maps/rodoswoods';
import { DRY } from '../physics/Heightfield';
import { AEGEAN_AFTERNOON } from '../render/Atmosphere';
import type { Area } from './areas';
const { it, de } = BASES;
/** Pictures of the ground, in the order of render/Desert.ts: stony ground, mule path, red soil under olives, dug earth, limestone, stone paving of the lanes, pebbles of the shore, beach. */
export const ISLE = ['gr_reg', 'gr_track', 'gr_soil', 'gr_earth', 'gr_rock', 'gr_pave', 'gr_bed', 'gr_sand'];
/** Floors on and in the castle rock, worked out once per cell. */
const kept = new Map<string, number[]>(), decks = (x: number, z: number): number[] => { const c = castleRock; if (x < c.lo[0] || x > c.hi[0] || z < c.lo[2] || z > c.hi[2]) return []; const k = `${x},${z}`; let l = kept.get(k); if (!l) kept.set(k, (l = floors(c, x, z))); return l; };
/** Rhodes. What stands where is decided in maps/rodos.ts, rodosclay.ts and rodosdress.ts; here it is put into the world. */
export const isle: Area = {
  season: 'summer', woods: true, hills: true, sandy: true, swim: true, sands: ISLE, year: 1942, sides: ['it', 'de'], packs: ['rodos', 'rodoslinna', 'forts', 'village', 'army'], stuff: ['gr_wood', 'gr_pave', 'gr_mosaic', 'gr_wall', 'gr_block', 'gr_rock', 'gr_soil', 'gr_reg', 'gr_bed', 'limewash', 'tiles', 'ceramic', 'basar', 'punos', 'telo', 'aalto', 'lehti', 'palmwood', 'adobe'],
  start: { x: it.x, z: it.z, yaw: it.yaw }, camps: { it: { ...it }, de: { ...de } }, air: AEGEAN_AFTERNOON, edge: EDGE,
  ranges: { high: 150, reach: 2600, seed: 12, isle: beyond },
  field: () => rodos().land.field(), water: (x, z) => { const { land } = rodos(); return land.tide?.[land.index(x, z)] ?? DRY; }, surf: (_x, z) => z > SEA + 126 || z < -90, flow: () => [0.02, 0.012], trees: () => [], plants, flora: 'oasis', clay: ['castle'], decks, buried: (x, y, z) => within([castleRock], x, y, z), rings: (x, y, z) => (y < CISTERN.y + 7 && castleRock.f(x, y + 4, z) < 0 && castleRock.f(x, y, z) > 0 && Math.hypot(x - CISTERN.x, z - CISTERN.z) < 40 ? 0.6 : 0),
  tanks: [], war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [80, 110], every: [45, 70], gather: 22, last: 60 }, roads: () => Object.values(TRACKS).map((l) => l.map(([x, z]) => ({ x, z }))) },
  build(g) { const m = rodos(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y, 'lipputanko'); },
};
