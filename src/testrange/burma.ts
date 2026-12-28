import { BASES, EDGE, FLAGS, TRACKS, beyond, burma, inland } from '../maps/burma';
import { plants } from '../maps/burmawoods';
import { DRY } from '../physics/Heightfield';
import { BURMA_MORNING } from '../render/Atmosphere';
import type { Area } from './areas';
const { uk, jp } = BASES;
/** Pictures of the ground, in the order of render/Terrain.ts. */
const GROUND = ['bu_grass', 'bu_road', 'bu_floor', 'bu_mud', 'bu_rock', 'bu_field', 'bu_bed', 'bu_dry'];
/** The golden hill in Burma. What stands where is decided in maps/burma.ts and its helpers; here it is put into the world. */
export const golden: Area = {
  season: 'summer', tropic: true, lake: true, sands: GROUND, year: 1944, sides: ['uk', 'jp'], packs: ['forts', 'village', 'army', 'burma', 'burmaluostari', 'burmakyla', 'burmamylly'], clay: ['temples'], stuff: ['bu_rock', 'bu_floor', 'bu_gold', 'bu_carve', 'bu_teak', 'bu_lacquer', 'bu_tile', 'bu_brick', 'limewash', 'lehti', 'punos', 'aalto', 'j_bamboo', 'palmwood'],
  start: { x: uk.x, z: uk.z, yaw: uk.yaw }, camps: { uk: { ...uk }, jp: { ...jp } }, air: BURMA_MORNING, edge: EDGE,
  ranges: { high: 150, reach: 2600, seed: 31, isle: beyond, lush: true },
  field: () => burma().land.field(), water: (x, z) => { const { land } = burma(); return land.tide?.[land.index(x, z)] ?? DRY; }, surf: () => false, flow: (x, z) => (inland(x, z) < 9 ? [0.03, 0.01] : [0, 0]), trees: () => [], plants, flora: 'monsoon',
  tanks: [], war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [80, 110], every: [45, 70], gather: 22, last: 60 }, roads: () => Object.values(TRACKS).map((l) => l.map(([x, z]) => ({ x, z }))) },
  build(g) { const m = burma(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y); },
};
