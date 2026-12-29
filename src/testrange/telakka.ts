import type { Approach } from '../battle/War';
import { SUMMER_AFTERNOON } from '../render/Atmosphere';
import { BASES, EDGE, FLAGS, WAYS, decks, level, telakka } from '../maps/telakka';
import { plants } from '../maps/telakkawoods';
import type { Area } from './areas';
const { fi, de } = BASES;
/** Dockyard Island. What stands where is decided in maps/telakka.ts; here it is put into the world. */
export const dockyard: Area = {
  season: 'summer', swim: true, harbour: true, year: 1944, sides: ['fi', 'de'], packs: ['tk_1w', 'tk_1e', 'tk_2w', 'tk_2e', 'tk_3w', 'tk_3e', 'tk_laiva_a', 'tk_laiva_f', 'tk_silta', 'tk_sukellusvene', 'tk_ponttoni', 'tk_pumppu', 'tk_nosturi', 'tk_majakka', 'tk_runko', 'tk_tapuli_a', 'tk_tapuli_b', 'tk_lohko', 'tk_levyt', 'tk_lotja', 'tk_lattia', 'terashalli', 'piiput', 'katu', 'rail', 'yard', 'ruins', 'war', 'village', 'army', 'forts', 'eifel4', 'wrecks', 'pirtti', 'torppa', 'talo', 'aitta', 'savusauna', 'kauppa', 'lato', 'paja', 'woodshed', 'sauna', 'sawmill', 'makasiini', 'cabin', 'pyoreatorni', 'vesitorni', 'satama', 'pihateras', 'kuilu', 'shanmen'],
  stuff: ['aalto', 'ashlar', 'boulder', 'clinker', 'cobble', 'd_rubble', 'hay', 'kaluste', 'koti', 'laiva', 'lime', 'noki_a', 'rug', 'w_lime', 'wallpaper'], start: { x: fi.x, z: fi.z, yaw: fi.yaw }, camps: { fi: { ...fi }, de: { ...de } }, air: SUMMER_AFTERNOON, edge: EDGE, rim: EDGE, decks, tanks: [],
  field: () => telakka().land.field(), water: level, flow: () => [0.05, 0.03], trees: () => [], flora: 'summer', plants,
  war: { flags: FLAGS, rules: { tickets: 240, limit: 30 * 60 }, assaults: { first: [70, 95], every: [45, 70], gather: 20, last: 55 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? telakka().land.height(x, z), z })) })), roads: () => [] },
  words: [['Northern Dock', -62, -56], ['Middle Dock', -60, 0], ['Flooded Dock', -62, 57]],
  build(g) { const m = telakka(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y); g.flag(fi.x - 5, fi.z + 7, 'fi', 'Finnish camp'); g.flag(de.x + 5, de.z - 7, 'de', 'German camp'); },
};
