import type { Approach } from '../battle/War';
import { SPRING_AFTERNOON } from '../render/Atmosphere';
import { BASES, EDGE, FLAGS, WAYS, decks, ratapiha } from '../maps/ratapiha';
import { plants } from '../maps/ratapihawoods';
import type { Area } from './areas';
const { de, su } = BASES;
/** The railway depot round a turntable. What stands where is decided in maps/ratapihaplan.ts (tracks, wagons, train, shed) and maps/ratapihadress.ts (the rest); here it is put into the world. */
export const turntable: Area = {
  season: 'summer', woods: true, hills: true, works: true, year: 1944, sides: ['de', 'su'],
  packs: ['ratapiha44', 'rail', 'kuilu', 'pihateras', 'piiput', 'savukanava', 'ylikulku', 'asema', 'makasiini', 'vesitorni', 'muuntamo', 'puutalo', 'haus_a', 'koulu', 'raunio', 'lato', 'eifel4', 'huussi', 'pihamuuri', 'katu', 'yard', 'ruins', 'war', 'village', 'army', 'forts', 'wrecks'],
  stuff: ['noki_a', 'w_lime', 'd_rubble', 'clinker', 'laiva', 'lime', 'sora', 'cobble', 'kaluste', 'koti', 'paperj', 'papers', 'signs3', 'schiefer', 'eifelkyltit', 'f_spruce', 'f_moss'],
  words: [['Station street', -128, -124], ['Cart road', 128, -118], ['Round shed', 0, 98], ['Back alley', 0, 114], ['Footbridge', 0, -56], ['Ash tunnel', 4, -4], ['Gardens', -128, 92], ['Gardens', 128, 92]],
  start: { x: de.x, z: de.z, yaw: -Math.PI / 2 }, camps: { de: { ...de, yaw: -Math.PI / 2 }, su: { ...su, yaw: Math.PI / 2 } }, air: SPRING_AFTERNOON, edge: [...EDGE], rim: [...EDGE], decks, tanks: [],
  field: () => ratapiha().land.field(), trees: () => [], plants, flora: 'summer',
  war: { flags: FLAGS, steady: [0.965, 1.035], rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [75, 100], every: [50, 75], gather: 22, last: 55 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? ratapiha().land.height(x, z), z })) })), roads: () => [] },
  build(g) { const m = ratapiha(); for (const t of m.things.items) { const s = g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); if (s && t.hurt) g.broken.wreck(s, { x: 0, z: 5 }); } g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(de.x - 4, de.z - 6, 'de', 'German camp'); g.flag(su.x + 4, su.z - 6, 'su', 'Soviet camp'); },
};
