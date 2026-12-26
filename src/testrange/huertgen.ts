import { BASES, DUGOUTS, EDGE, FLAGS, HOUSES, PATHS, STREETS, TRAIL, flow, huertgen, level, muddy, spruce, wood } from '../maps/huertgen';
import { plants } from '../maps/huertgenwoods';
import { NOVEMBER_GORGE } from '../render/Atmosphere';
import type { Area } from './areas';
const { us, de } = BASES;
/** The Hürtgen Forest. What stands where is decided in maps/huertgen.ts; here it is put into the world. */
export const gorge: Area = {
  season: 'summer', woods: true, year: 1944, sides: ['us', 'de'], packs: ['kirche', 'gutshof', 'eifel4', 'eifel6', 'haus_a', 'haus_b', 'scheune', 'forsthaus', 'regelbau', 'stollen', 'unterstand', 'kallbruecke', 'muehle', 'saegewerk', 'forts', 'village', 'army', 'yard', 'ruins', 'jeep', 'sherman', 'panzer'], stuff: ['schiefer', 'moosbeton', 'fels', 'eifelkyltit', 'f_moss', 'f_leaves', 'f_spruce', 'f_wood', 'lime', 'sora', 'kaluste', 'koti', 'hay' /* dry straw instead of the green hay of summer */],
  start: { x: us.x, z: us.z, yaw: us.yaw }, camps: { us: { ...us }, de: { ...de } }, tanks: [], air: NOVEMBER_GORGE, edge: EDGE,
  field: () => huertgen().land.field(), water: level, flow, trees: () => [], plants, ruts: muddy, dots: 0.9, falling: (x, z) => 0.12 * wood(x, z) + 0.88 * wood(x, z) * (1 - spruce(x, z)),
  war: { flags: FLAGS, rules: { tickets: 160, limit: 30 * 60 }, assaults: { first: [70, 95], every: [45, 65], gather: 22, last: 50 }, shells: { every: [55, 90], r: 16, count: [5, 6], warn: 4.4, off: 46, roofs: [...DUGOUTS, ...HOUSES.filter((h) => !/kirche|gutshof/.test(h[0])).map((h) => [h[1], h[2]] as const)].map(([x, z]) => [x, z] as const) }, roads: () => [...TRAIL, ...STREETS, ...PATHS].map((p) => p.map(([x, z]) => ({ x, z }))) },
  build(g) {
    const m = huertgen(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); for (const b of m.banks) g.bank(b);
    for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(us.x + 7, us.z - 8, 'us', 'American camp'); g.flag(de.x - 7, de.z + 8, 'de', 'German camp');
  },
};
