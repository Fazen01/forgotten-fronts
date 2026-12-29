import type { Approach } from '../battle/War';
import { SUMMER_AFTERNOON } from '../render/Atmosphere';
import { BASES, EDGE, FLAGS, HULKS, WAYS, decks, flow, suosaaret } from '../maps/suosaaret';
import { plants } from '../maps/suosaaretwoods';
import type { Area } from './areas';
const { fi, su } = BASES;
/** Islands in the bog. Where islands, ways and water lie is decided in maps/suosaaretplan.ts, what stands there in maps/suosaaretdress.ts; here it is put into the world. */
export const bogIslands: Area = {
  season: 'summer', year: 1944, sides: ['fi', 'su'], packs: ['suo44', 'pirtti', 'aitta', 'lato', 'savusauna', 'sauna', 'woodshed', 'huussi', 'tsasouna', 'katu', 'yard', 'war', 'village', 'army', 'forts', 'wrecks', 'ruins'],
  words: [['Log road', -52, -26], ['Log road', 52, -24], ['Tramway', -130, 56], ['Tramway', 130, 56], ['Brook', -44, 22], ['Brook', 46, 22], ['Sunken tank', 52, -101], ['Smoke sauna', 2, 101]],
  start: { x: fi.x, z: fi.z, yaw: -Math.PI / 2 }, camps: { fi: { ...fi, yaw: -Math.PI / 2 }, su: { ...su, yaw: Math.PI / 2 } }, air: SUMMER_AFTERNOON, edge: [...EDGE], rim: [...EDGE], decks, tanks: [], hulks: HULKS,
  field: () => suosaaret().land.field(), water: (x, z) => { const { land } = suosaaret(); return land.tide![land.index(x, z)]; }, flow, trees: () => [], plants, flora: 'summer',
  war: { flags: FLAGS, steady: [1.2, 0.86], rules: { tickets: 170, limit: 30 * 60 }, assaults: { first: [75, 100], every: [50, 75], gather: 22, last: 55 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? suosaaret().land.height(x, z), z })) })), roads: () => [] },
  build(g) { const m = suosaaret(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(fi.x - 4, fi.z - 6, 'fi', 'Finnish camp'); g.flag(su.x + 4, su.z - 6, 'su', 'Soviet camp'); },
};
