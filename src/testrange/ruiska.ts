import { DRY } from '../physics/Heightfield';
import { SUMMER_AFTERNOON } from '../render/Atmosphere';
import { BASES, EDGE, FLAGS, HULKS, flow, ruiskoski, riverZ } from '../maps/ruiskoski';
import { BUSHES, plants } from '../maps/ruiskawoods';
import type { Area } from './areas';
const fi = BASES.fi, su = BASES.su;
/** Ruiskoski, the summer map. What stands where is decided in maps/ruiskoski.ts; here it is put into the world. */
export const ruiska: Area = {
  season: 'summer', packs: ['talo', 'navetta', 'aitta', 'koulu', 'asema', 'makasiini', 'meijeri', 'mylly', 'vesiratas', 'paja', 'pirtti', 'muuntamo', 'kellari', 'vesitorni', 'lato', 'savusauna', 'huussi', 'torppa', 'kauppa', 'tsasouna', 'pumppu', 'rail', 'yard', 'war', 'village', 'army', 'forts', 'wrecks', 'ruins', 'woodshed'],
  start: { x: su.x, z: su.z + 2, yaw: -0.3 }, camps: { fi: { x: fi.x + 2, z: fi.z + 6, yaw: Math.PI }, su: { x: su.x, z: su.z + 2, yaw: -0.3 } }, air: SUMMER_AFTERNOON, edge: EDGE, hulks: HULKS,
  tanks: [ /* the first of each side is kept for you a while and stands off the road; the second one starts on it, ready to go */ ['t34', 7.4, 207.6, -0.75], ['t34', 20.6, 209.6, -0.43], ['zis5', 16.4, 228, -0.12], ['zis5', 5, 235, -0.2], ['stug', 1.4, -206.4, 2.75], ['stug', -10.6, -206.4, -2.95], ['sisu', -14, -228, Math.PI], ['sisu', -4, -236, Math.PI - 0.1]],
  words: [['Rapids', -40, riverZ(-40) + 1], ['Bridge', 6, 1], ['Ford', -148, 50], ['Ford', 46, -4], ['Ford', 99, -27], ['Ford', 222, -66], ['Railway', 178, -222]], flow,
  war: { flags: FLAGS, rules: { tickets: 160, limit: 30 * 60 }, roads: () => { const r = ruiskoski().roads; return [[...r.south, ...r.north], r.west, [...r.east, ...r.east2], r.ford, r.logs, r.dairy, r.farm, r.station, r.ridge, r.forest]; } },
  field: () => ruiskoski().land.field(), water: (x, z) => { const { land } = ruiskoski(); return land.tide?.[land.index(x, z)] ?? DRY; }, trees: () => [], plants, flora: 'summer', before: { trees: () => ruiskoski().trees, bits: () => ruiskoski().things.stones.filter((s) => BUSHES.has(s.n)) }, ruts: () => { const m = ruiskoski(); return m.land.ruts(Object.entries(m.roads).map(([k, marks]) => ({ marks, half: k === 'south' || k === 'north' ? 2.9 : 2.2 }))); },
  build(g) {
    const m = ruiskoski(); for (const t of m.things.items) { const s = g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); if (s && t.hurt) g.broken.wreck(s, { x: 0, z: 5 }); } for (const b of m.burnt) g.burnt(b.n, b.x, b.z, b.yaw, { char: b.char, gone: b.gone, seed: b.seed });
    for (const b of m.banks) g.bank(b); g.scatter.add(m.things.stones.filter((s) => !BUSHES.has(s.n))); for (const [n, p] of m.poles) g.poles(p, n); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(fi.x - 14, fi.z - 8, 'fi', 'Finnish camp'); g.flag(su.x + 15, su.z + 18, 'su', 'Soviet camp');
  },
};
