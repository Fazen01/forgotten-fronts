import { BASES, EDGE, FLAGS, SEA, TRACKS, beyond, rodos } from '../maps/rodos';
import { DRY } from '../physics/Heightfield';
import { AEGEAN_AFTERNOON } from '../render/Atmosphere';
import type { Area } from './areas';
const { it, de } = BASES;
/** Pictures of the ground, in the order of render/Desert.ts: stony ground, mule path, red soil under olives, dug earth, limestone, stone paving of the lanes, pebbles of the shore, beach. */
export const ISLE = ['gr_reg', 'gr_track', 'gr_soil', 'gr_earth', 'gr_rock', 'gr_pave', 'gr_bed', 'gr_sand'];
/** Rhodes. What stands where is decided in maps/rodos.ts, rodosclay.ts and rodosdress.ts; here it is put into the world. */
export const isle: Area = {
  season: 'summer', woods: true, hills: true, sandy: true, swim: true, sands: ISLE, year: 1942, sides: ['it', 'de'], packs: ['rodos', 'forts', 'village', 'army'], stuff: ['gr_wood', 'gr_pave', 'gr_mosaic', 'gr_wall', 'gr_block', 'gr_rock', 'gr_soil', 'limewash', 'tiles', 'ceramic', 'basar', 'punos', 'lehti', 'palmwood', 'adobe'],
  start: { x: it.x, z: it.z, yaw: it.yaw }, camps: { it: { ...it }, de: { ...de } }, air: AEGEAN_AFTERNOON, edge: EDGE,
  ranges: { high: 150, reach: 2600, seed: 12, isle: beyond },
  field: () => rodos().land.field(), water: (x, z) => { const { land } = rodos(); return land.tide?.[land.index(x, z)] ?? DRY; }, surf: (_x, z) => z > SEA + 126 || z < -90, flow: () => [0.02, 0.012], trees: () => [], flora: 'oasis',
  tanks: [], war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [80, 110], every: [45, 70], gather: 22, last: 60 }, roads: () => Object.values(TRACKS).map((l) => l.map(([x, z]) => ({ x, z }))) },
  build(g) { const m = rodos(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y, 'valkosalko'); },
};
