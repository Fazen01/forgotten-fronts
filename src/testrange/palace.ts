import { smoothstep } from '../core/math';
import { BASES, EDGE, FLAGS, RUIN, TRACKS, beyond, palace, raked, wood } from '../maps/palace';
import { within } from '../maps/clay';
import { sculpture } from '../maps/palaceclay';
import { decks } from '../maps/palacedecks';
import { plants } from '../maps/palacewoods';
import { DRY } from '../physics/Heightfield';
import { OCTOBER } from '../render/Atmosphere';
import type { Area } from './areas';
const { su, de } = BASES;
/** Pictures of the ground, in the order of render/Terrain.ts. */
const GROUND = ['pa_grass', 'pa_road', 'pa_floor', 'pa_mud', 'g_cobble', 'pa_rubble', 'pa_bed', 'pa_dry'];
/** The palace in Courland. What stands where is decided in maps/palace.ts and its helpers; here it is put into the world. */
export const courland: Area = {
  season: 'summer', woods: true, hills: true, lake: true, sands: GROUND, year: 1944, sides: ['su', 'de'], packs: ['forts', 'village', 'army', 'palatsi', 'palatsipiha', 'puisto', 'lasitalo', 'tallit'], stuff: ['pa_parquet', 'pa_gilt', 'pa_sky', 'pa_sheet', 'pa_hedge', 'lime', 'ashlar', 'checker', 'kaluste', 'koti', 'clinker', 'limewash', 'pa_floor', 'pa_bed', 'gr_rock'], clay: ['ruin'], decks, buried: (x, y, z) => within([sculpture], x, y, z), rings: (x, y, z) => (y < 9 && sculpture.f(x, y, z) > 0 && Math.hypot(x - RUIN.x, z - RUIN.z + 11) < 7 && sculpture.f(x, y + 4.4, z) < 0 ? 0.6 : 0),
  start: { x: su.x, z: su.z, yaw: su.yaw }, camps: { su: { ...su }, de: { ...de } }, air: OCTOBER, edge: EDGE,
  ranges: { high: 60, reach: 2600, seed: 44, isle: beyond, lush: true },
  field: () => palace().land.field(), water: (x, z) => { const { land } = palace(); return land.tide?.[land.index(x, z)] ?? DRY; }, surf: () => false, flow: () => [0, 0], trees: () => [], plants, flora: 'autumn', ruts: raked, falling: (x, z) => Math.min(1, 0.25 + wood(x, z) + 0.9 * smoothstep(17, 9, Math.abs(z + 127))),
  tanks: [], war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [80, 110], every: [45, 70], gather: 22, last: 60 }, roads: () => Object.values(TRACKS).map((l) => l.map(([x, z]) => ({ x, z }))) },
  build(g) { const m = palace(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y); g.flag(su.x + 7, su.z - 6, 'su', 'Soviet camp'); g.flag(de.x - 7, de.z - 6, 'de', 'German camp'); },
};
