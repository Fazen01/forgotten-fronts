import type { Approach } from '../battle/War';
import { SUMMER_AFTERNOON } from '../render/Atmosphere';
import { BASES, EDGE, FLAGS, WAYS, decks, level, telakka } from '../maps/telakka';
import type { Area } from './areas';
const { fi, de } = BASES;
/** Dockyard Island. What stands where is decided in maps/telakka.ts; here it is put into the world. */
export const dockyard: Area = {
  season: 'summer', sea: true, year: 1944, sides: ['fi', 'de'], packs: ['telakka', 'terashalli', 'piiput', 'satama', 'katu', 'rail', 'yard', 'ruins', 'war', 'village', 'army', 'forts', 'eifel4', 'wrecks', 'pirtti', 'torppa', 'talo', 'aitta', 'puutalo', 'savusauna', 'kauppa', 'lato', 'paja', 'woodshed', 'sauna', 'sawmill', 'makasiini', 'cabin', 'pyoreatorni', 'vesitorni'],
  start: { x: fi.x, z: fi.z, yaw: fi.yaw }, camps: { fi: { ...fi }, de: { ...de } }, air: SUMMER_AFTERNOON, edge: EDGE, rim: EDGE, decks, tanks: [],
  field: () => telakka().land.field(), water: level, flow: () => [0.05, 0.03], trees: () => [], flora: 'summer',
  war: { flags: FLAGS, rules: { tickets: 240, limit: 30 * 60 }, assaults: { first: [70, 95], every: [45, 70], gather: 20, last: 55 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? telakka().land.height(x, z), z })) })), roads: () => [] },
  words: [['Northern Dock', -34, -52], ['Middle Dock', -60, 0], ['Flooded Dock', -34, 52]],
  build(g) { const m = telakka(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y); g.flag(fi.x - 5, fi.z + 7, 'fi', 'Finnish camp'); g.flag(de.x + 5, de.z - 7, 'de', 'German camp'); },
};
