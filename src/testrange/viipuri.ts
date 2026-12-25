import { BASES, EDGE, FLAGS, HULKS, burnt, viipuri } from '../maps/viipuri';
import { TOWN_EVENING } from '../render/Atmosphere';
import type { Area } from './areas';
const fi = BASES.fi, su = BASES.su;
/** Viipuri, the city by the sea. What stands where is decided in maps/viipuri.ts; here it is put into the world. */
export const city: Area = {
  season: 'summer', city: true, packs: ['apteekki', 'kahvila', 'pankki', 'kino', 'kirjapaino', 'kerrostalo', 'porttitalo', 'kauppias', 'halli', 'kellotorni', 'pyoreatorni', 'tulli', 'puutalo', 'makasiini', 'linnantorni', 'linnanportti', 'linnanhalli', 'muuri', 'muuri2', 'muuriaukko', 'muurikulma', 'muuriporras', 'talo_a', 'talo_b', 'talo_c', 'talo_d', 'talo_e', 'talo_g', 'talo_h', 'talo_k', 'talo_a2', 'talo_b2', 'talo_d2', 'talo_e2', 'talo_g2', 'raunio', 'pihamuuri', 'pihamuuri2', 'pihaportti', 'puusilta', 'kojut', 'katu', 'satama', 'yard', 'army', 'forts', 'war', 'wrecks', 'rail', 'village', 'woodshed'],
  start: { x: su.x, z: su.z, yaw: 0 }, camps: { fi: { x: fi.x, z: fi.z, yaw: Math.PI }, su: { x: su.x, z: su.z, yaw: 0 } }, air: TOWN_EVENING, edge: EDGE, hulks: HULKS, tanks: [], plumes: [[318, 400, 260, 190, 1], [24, 410, 190, 140, 0.7], [118, 400, 280, 200, 0.9]],
  words: [['Castle bridge', -52, -26], ['Footbridge', -74, -57]], town: () => viipuri().town, trees: () => viipuri().trees,
  war: { flags: FLAGS, rules: { tickets: 150, limit: 25 * 60 }, roads: () => [[{ x: 8, z: 126 }, { x: 8, z: 84 }, { x: 20, z: 70 }, { x: 20, z: 24 }, { x: -9, z: -34 }, { x: 9, z: -72 }, { x: 9, z: -126 }]] },
  build(g) {
    const m = viipuri(); for (const t of m.things) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); for (const b of burnt) g.burnt(b.n, b.x, b.z, b.yaw, { char: b.char, gone: b.gone, seed: b.seed });
    for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(fi.x + 17, fi.z + 6, 'fi', 'Finnish camp'); g.flag(su.x + 17, su.z - 6, 'su', 'Soviet camp');
  },
};
