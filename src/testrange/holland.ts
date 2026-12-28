import { DRY } from '../physics/Heightfield';
import type { Approach } from '../battle/War';
import { SPRING_AFTERNOON } from '../render/Atmosphere';
import { BASES, EDGE, FLAGS, WAYS, decks, holland } from '../maps/holland';
import { plants } from '../maps/hollandwoods';
import type { Area } from './areas';
const { uk, de } = BASES;
/** The flower fields behind the dikes. What stands where is decided in maps/holland.ts; here it is put into the world. */
export const polder: Area = {
  season: 'summer', polder: true, year: 1944, sides: ['uk', 'de'], packs: ['yard', 'war', 'village', 'army', 'forts', 'katu', 'wadileiri', 'jeep', 'molen', 'bollenschuur', 'loopbrug', 'kas_a', 'kas_b', 'panden', 'cafe', 'hoekhuis', 'waag', 'kerk', 'stolp', 'sluis', 'sluiswachter', 'ophaalbrug', 'boogbrug', 'kaden', 'waterpoort', 'heul', 'spul', 'ketelhuis', 'molentje', 'tjalk'], stuff: ['p_brick', 'clinker', 'wallbrick', 'lehti', 'lime', 'ashlar', 'checker', 'kaluste', 'koti', 'sora', 'schiefer', 'punos', 'papers', 'signs3', 'canvas', 'telo', 'hay', 'cobble', 'saarikyltit'],
  start: { x: uk.x, z: uk.z, yaw: uk.yaw }, camps: { uk: { ...uk }, de: { ...de } }, air: SPRING_AFTERNOON, edge: EDGE, rim: EDGE, decks, tanks: [],
  words: [['Ring canal', -120, -88], ['Sleeper dike', 8, -44], ['Drowned land', 52, 100], ['Dunes', -160, 30]],
  field: () => holland().land.field(), tulips: () => holland().tulips, water: (x, z) => { const { land } = holland(); return land.tide![land.index(x, z)]; }, flow: () => [0.02, 0.01], trees: () => [], plants, flora: 'polder',
  war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [75, 100], every: [50, 75], gather: 22, last: 55 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? holland().land.height(x, z), z })) })), roads: () => [] },
  build(g) { const m = holland(); for (const t of m.things.items) { const s = g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); if (s && t.hurt) g.broken.wreck(s, { x: 0, z: 5 }); } g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(uk.x - 5, uk.z - 6, 'uk', 'British camp'); g.flag(de.x + 1, de.z - 6, 'de', 'German camp'); void DRY; },
};
