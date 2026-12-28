import type { Approach } from '../battle/War';
import { SPRING_AFTERNOON } from '../render/Atmosphere';
import { within } from '../maps/clay';
import { BASES, EDGE, FLAGS, WAYS, decks, level, marmo } from '../maps/marmo';
import { CLAYS } from '../maps/marmoclay';
import { plants } from '../maps/marmowoods';
import type { Area } from './areas';
const { us, de } = BASES;
/** The Marble Mountain. What stands where is decided in maps/marmo.ts and maps/marmoclay.ts; here it is put into the world. */
export const marble: Area = {
  season: 'summer', woods: true, hills: true, year: 1944, sides: ['us', 'de'], packs: ['yard', 'war', 'village', 'army', 'forts', 'katu', 'apuane', 'viadotto', 'segheria', 'casa_a', 'casa_b', 'casa_t', 'pieve', 'lato', 'aitta', 'teltta_us', 'kuorma_us', 'jeep', 'eifel4'], stuff: ['marmocut', 'marmofloor', 'marmorough', 'h_cliff', 'lime', 'kaluste', 'koti', 'drystone', 'hay'], clay: CLAYS.map((c) => c.key),
  start: { x: us.x, z: us.z, yaw: us.yaw }, camps: { us: { ...us }, de: { ...de } }, air: SPRING_AFTERNOON, edge: EDGE, rim: EDGE, decks, buried: (x, y, z) => within(CLAYS, x, y, z), tanks: [],
  field: () => marmo().land.field(), water: level, flow: () => [-0.5, 0.1], trees: () => [], plants, flora: 'apuan',
  war: { flags: FLAGS, rules: { tickets: 240, limit: 30 * 60 }, assaults: { first: [70, 95], every: [45, 70], gather: 20, last: 55 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? marmo().land.height(x, z), z })) })), roads: () => [] },
  build(g) { const m = marmo(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y); g.flag(us.x - 5, us.z - 7, 'us', 'American camp'); g.flag(de.x + 5, de.z - 7, 'de', 'German camp'); },
};
