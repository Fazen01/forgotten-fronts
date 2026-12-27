import { BASES, EDGE, FLAGS, PATHS, flow, guadalcanal, inland, level, plants, trodden } from '../maps/guadalcanal';
import { ISLAND_MORNING } from '../render/Atmosphere';
import type { Area } from './areas';
const { us, jp } = BASES;
/** Guadalcanal, the jungle map. What stands where is decided in maps/guadalcanal.ts; here it is put into the world. */
export const guadal: Area = {
  season: 'summer', tropic: true, sides: ['us', 'jp'], packs: ['laiva_a', 'laiva_b', 'laiva_c', 'maja_a', 'maja_b', 'maja_c', 'teltta_us', 'teltta_jp', 'bunkkeri', 'silta_a', 'silta_b', 'lava', 'pagoda', 'hangaari', 'valli', 'jyra', 'jeep', 'kuorma_us', 'kuorma_jp', 'lcvp', 'daihatsu', 'wildcat', 'wildcat_b', 'zero_b', 'rihkama', 'forts', 'army'],
  start: { x: us.x, z: us.z, yaw: us.yaw }, camps: { us: { ...us }, jp: { ...jp } }, tanks: [], air: ISLAND_MORNING, edge: EDGE,
  plumes: [[303, 410, 150, 105, 1], [318, 415, 90, 70, 0.6]],
  birds: [{ x: 8, z: -20, r: 46, h: 40 }, { x: -96, z: 4, r: 38, h: 30 }, { x: 60, z: 70, r: 42, h: 36 }],
  words: [['Fallen tree', -35, 20], ['Footbridge', 37, 1], ['Lookout', -47, -34]],
  field: () => guadalcanal().land.field(), water: level, surf: (x, z) => inland(x, z) < 6, flow, trees: () => [], plants, ruts: trodden,
  war: { flags: FLAGS, rules: { tickets: 160, limit: 30 * 60 }, roads: () => PATHS.map((p) => p.map(([x, z]) => ({ x, z }))) },
  build(g) {
    const m = guadalcanal(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); for (const b of m.banks) g.bank(b);
    for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(us.x + 7, us.z - 8, 'us', 'American camp'); g.flag(jp.x - 7, jp.z - 8, 'jp', 'Japanese camp');
  },
};
