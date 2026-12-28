import { BASES, EDGE, FLAGS, TRAILS, WAYS, decks, raate } from '../maps/raate';
import type { Approach } from '../battle/War';
import { WINTER_NOON } from '../render/Atmosphere';
import type { Area } from './areas';
const { fi, su } = BASES;
/** The road to Raate, a big winter map. What stands where is decided in maps/raate.ts; here it is put into the world. */
export const winterRoad: Area = {
  year: 1940, sides: ['fi', 'su'], packs: ['kamppa', 'paja', 'lato', 'savusauna', 'sauna', 'woodshed', 'huussi', 'laavu', 'palotorni', 'torppa', 'kalamaja', 'rajatupa', 'vartiotorni', 'navetta', 'aitta', 'cabin', 'pukkisilta', 'jaaputous', 'avanto', 'jaaluiska', 'jaapino_a', 'jaapino_b', 'jaapino_c', 'jaakasa', 'jaareki', 'kallio_a', 'kallio_b', 'kallio_c', 'rajapylvas_fi', 'rajapylvas_su', 'rajapuomi', 'ba10', 'komsomolets', 'tykki45', 'tykki76', 'esikuntabussi', 'pajaauto', 'opasteet', 'forts', 'village', 'army', 'wrecks'],
  stuff: ['jaapinta', 'jaaputous', 'graniitti', 'raatekyltit'], start: { x: fi.x, z: fi.z, yaw: fi.yaw }, camps: { fi: { ...fi }, su: { ...su } }, air: WINTER_NOON, edge: EDGE, trails: TRAILS, decks: (x, z) => decks(x, z) as number[],
  get hulks() { return raate().hulks; },
  tanks: [['vickers', -205, -47, -1.9], ['sisu', -238, -62, -1.75], ['sisu', -230, -58.6, -1.75], ['t26', 200, 60, 1.4], ['zis5', 232, 66, 1.35], ['zis5', 224, 64.4, 1.35]],
  words: [['To Suomussalmi', -222, -36], ['To Raate and Russia', 214, 40], ['Lake', -30, 170], ['Bridge', 76, -36], ['Gorge', 50, 40], ['Border', 188, -90]],
  field: () => raate().land.field(), trees: () => raate().trees, ruts: () => { const m = raate(); return m.land.ruts(Object.entries(m.roads).map(([k, marks]) => ({ marks, half: k === 'main' ? 2.9 : 2.3 }))); },
  war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, approaches: (): Approach[] => { const { land } = raate(); return WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z]) => ({ x, y: land.height(x, z), z })) })); }, roads: () => { const r = raate().roads; return [r.ice, r.hill, r.main.filter((m) => m.x < -205), r.main.filter((m) => m.x > 190)]; } },
  build(g) {
    const m = raate(); for (const t of m.things.items) { const s = g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); if (s && t.hurt) g.broken.wreck(s, { x: 0, z: 5 }); } for (const b of m.banks) g.bank(b); g.scatter.add(m.things.stones); for (const p of m.poles) g.poles(p);
    for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(fi.x + 9, fi.z + 6, 'fi', 'Finnish camp'); g.flag(su.x - 9, su.z - 4, 'su', 'Soviet camp');
  },
};
