import type { Approach } from '../battle/War';
import { SPRING_AFTERNOON } from '../render/Atmosphere';
import { within } from '../maps/clay';
import { BASES, EDGE, FLAGS, WAYS, decks, level, provence } from '../maps/provence';
import { CLAYS } from '../maps/provenceclay';
import { plants } from '../maps/provencewoods';
import type { Area } from './areas';
const { uk, de } = BASES;
/** The Red Gorge. What stands where is decided in maps/provence.ts and maps/provenceclay.ts; here it is put into the world. */
export const redGorge: Area = {
  season: 'summer', woods: true, hills: true, ochre: true, year: 1944, sides: ['uk', 'de'], packs: ['yard', 'war', 'village', 'army', 'forts', 'katu', 'apuane', 'casa_a', 'casa_b', 'lato', 'pr_mylly', 'pr_uuni', 'hanpiha', 'jeep', 'eifel4'], stuff: ['h_cliff', 'romanstone', 'bruchstein', 'd_floor', 'limewash', 'lime', 'kaluste', 'koti', 'drystone', 'hay', 'saarikyltit', 'marmocut', 'marmofloor', 'marmorough', 'f_spruce', 'f_moss'], clay: CLAYS.map((c) => c.key),
  start: { x: uk.x, z: uk.z, yaw: uk.yaw }, camps: { uk: { ...uk }, de: { ...de } }, air: SPRING_AFTERNOON, edge: EDGE, rim: EDGE, decks, buried: (x, y, z) => within(CLAYS, x, y, z), tanks: [],
  field: () => provence().land.field(), water: level, flow: () => [0.2, -0.5], trees: () => [], plants, flora: 'provence',
  war: { flags: FLAGS, bend: 1.9, rules: { tickets: 260, limit: 30 * 60 }, assaults: { first: [60, 85], every: [45, 70], gather: 20, last: 55 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? provence().land.height(x, z), z })) })), roads: () => [] },
  words: [['The Red Gorge', 0, 12], ['Settling Basins', 51, -42], ['Lavender', 92, 37], ['The Vines', -78, 28], ['The Cistern', -55, -57]],
  build(g) { const m = provence(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y, f.id === 'caves' ? 'tornisalko' : 'flagpole'); g.flag(uk.x - 5, uk.z - 7, 'uk', 'British camp'); g.flag(de.x + 5, de.z - 7, 'de', 'German camp'); },
};
