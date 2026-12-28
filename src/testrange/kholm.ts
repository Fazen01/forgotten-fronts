import { BASES, EDGE, FLAGS, kholm } from '../maps/kholm';
import { SNOWSTORM } from '../render/Atmosphere';
import type { Area } from './areas';
const { de, su } = BASES;
const MYRSKY = ['zabor', 'zabor_b', 'zabor_c', 'lumimuuri', 'lumimuuri_b', 'lumimuuri_c', 'jaat', 'jaat_b', 'viitta', 'opaste_a', 'opaste_b', 'opaste_c', 'opaste_d', 'opaste_e', 'portti', 'pylvas', 'sailio', 'sailio_b', 'proomu', 'junkers_a', 'junkers_b', 'liitokone', 'silta', 'paalut'];
/** Kholm, the winter storm map. What stands where is decided in maps/kholm.ts; here it is put into the world. */
export const stormTown: Area = {
  year: 1942, sides: ['su', 'de'], packs: [...new Set(kholmHouses())], stuff: ['tiles', 'seam', 'ceramic', 'damask', 'kone', 'junkers', 'holmkyltit', 'lime', 'sora', 'kaluste', 'koti'],
  start: { x: de.x, z: de.z, yaw: de.yaw }, camps: { de: { ...de }, su: { ...su } }, tanks: [], air: SNOWSTORM, edge: EDGE,
  storm: { wind: [0.92, -0.38], calm: 105, gust: 36, rest: [34, 58], last: [14, 24], seed: 42, bell: [15, 11, 84] },
  words: [['Lovat', -88, 6], ['Lovat', 88, -6], ['Street of the Prison', 34, -86], ['Street of the Church', -34, 86]],
  field: () => { const f = kholm().land.field(); f.storm = true; return f; }, trees: () => kholm().trees,
  ruts: () => { const m = kholm(); return m.land.ruts(Object.entries(m.roads).map(([k, marks]) => ({ marks, half: k.startsWith('street') ? 2.7 : k.startsWith('river') ? 1.8 : 2.4 }))); },
  war: { flags: FLAGS, rules: { tickets: 160, limit: 30 * 60 }, roads: () => Object.values(kholm().roads) },
  build(g) {
    const m = kholm(); for (const t of m.things.items) { const s = g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); if (s && t.hurt) g.broken.wreck(s, { x: 0, z: 5 }); } for (const b of m.banks) g.bank(b); g.scatter.add(m.things.stones); for (const p of m.poles) g.poles(p);
    for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(de.x + 8, de.z - 9, 'de', 'German camp'); g.flag(su.x - 8, su.z + 9, 'su', 'Soviet camp');
  },
};
function kholmHouses() { return ['farmhouse', 'barn', 'woodshed', 'cabin', 'sauna', 'talo', 'kauppa', 'pirtti', 'torppa', 'aitta', 'makasiini', 'paja', 'savusauna', 'lato', 'koulu', 'navetta', 'vankila', 'kirkko', ...MYRSKY, 'forts', 'village', 'army', 'wrecks']; }
