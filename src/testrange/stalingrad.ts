import { DRY } from '../physics/Heightfield';
import { WORKS_EVENING } from '../render/Atmosphere';
import type { Approach } from '../battle/War';
import { BASES, EDGE, FLAGS, FOOTBRIDGE, HALL, PIPES, WAYS, decks, stalingrad } from '../maps/stalingrad';
import { plants } from '../maps/stalingradwoods';
import type { Area } from './areas';
const { de, su } = BASES;
/** The steel works on the Volga. What stands where is decided in maps/stalingrad.ts; here it is put into the world. */
export const steelWorks: Area = {
  season: 'summer', woods: true, hills: true, works: true, year: 1942, sides: ['su', 'de'],
  packs: ['terashalli', 'savukanava', 'piiput', 'pihateras', 'ylikulku', 'palotalot', 'voimala', 'kuilu', 'makasiini', 'muuntamo', 'rail', 'satama', 'katu', 'yard', 'ruins', 'war', 'village', 'army', 'forts', 'wrecks'],
  stuff: ['noki_a', 'noki_b', 'noki_c', 'noki_d', 'w_lime', 'aalto', 'd_rubble', 'clinker', 'laiva', 'lime', 'checker', 'parquet', 'sora'], start: { x: su.x, z: su.z, yaw: su.yaw }, camps: { su: { ...su }, de: { ...de } }, air: WORKS_EVENING, edge: EDGE, tanks: [], decks, plumes: [[338, 400, 270, 210, 1], [286, 410, 230, 170, 0.85], [214, 405, 250, 180, 0.9], [12, 415, 170, 120, 0.7]], skyline: 'ruins',
  words: [['Volga', 172, -60], ['Footbridge', FOOTBRIDGE.x, FOOTBRIDGE.z + 14], ['Flues', 2, -57], ['Charging floor', HALL.x + 26, HALL.z - 8], ['Rolling mill', 65, 48], ['Pipe bridge', PIPES.x, PIPES.z1 + 6], ['Gate', -101, 38], ['Drain', -37, 82], ['Gardens', -96, 150]],
  field: () => stalingrad().land.field(), water: (x, z) => { const { land } = stalingrad(); return land.tide?.[land.index(x, z)] ?? DRY; }, flow: () => [0.05, 0.42], trees: () => [], plants, flora: 'forest',
  rings: (x, y, z) => (y < 14.4 && Math.abs(z + 52.5) < 1.6 && x > -9 && x < 64 ? 1 : y < 14.4 && z > 44 && z < 87 && Math.abs(x + 37.5) < 1.6 ? 1 : Math.abs(x - HALL.x) < HALL.half && Math.abs(z - HALL.z) < HALL.wide ? 0.45 : 0),
  war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, approaches: (): Approach[] => { const { land } = stalingrad(); return WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? land.height(x, z), z })) })); }, roads: () => [] },
  build(g) {
    const m = stalingrad(); for (const t of m.things.items) { const s = g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); if (s && t.hurt) g.broken.wreck(s, { x: 0, z: 5 }); } for (const b of m.banks) g.bank(b); g.scatter.add(m.things.stones);
    for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(de.x + 5, de.z - 7, 'de', 'German camp'); g.flag(su.x - 5, su.z - 9, 'su', 'Soviet camp');
  },
};
