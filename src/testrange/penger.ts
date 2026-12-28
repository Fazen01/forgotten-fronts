import type { Approach } from '../battle/War';
import { BASES, EDGE, FLAGS, ROADS, TRAILS, WAYS, decks, penger } from '../maps/penger';
import { WINTER_NOON } from '../render/Atmosphere';
import type { Area } from './areas';
const { us, de } = BASES;
/** The Railway Bank. What stands where is decided in maps/penger.ts; here it is put into the world. */
export const bankLine: Area = {
  year: 1944, sides: ['us', 'de'], packs: ['pe_holvi', 'pe_kaari', 'pe_rumpu', 'pe_portaat', 'pe_kappeli', 'pe_muuri', 'pe_kiskot', 'sherman', 'panzer', 'wrecks', 'pe_sakit', 'rail', 'village', 'army', 'forts', 'haus_a', 'haus_b', 'scheune', 'muehle', 'saegewerk', 'sawmill', 'forsthaus', 'unterstand', 'cabin', 'woodshed', 'outhouse'],
  stuff: ['cobble', 'opus', 'noki_a', 'koti', 'kaluste', 'lime', 'schiefer', 'kyltit', 'eifelkyltit', 'f_leaves', 'f_moss', 'f_spruce'], start: { x: us.x, z: us.z, yaw: us.yaw }, camps: { us: { ...us }, de: { ...de } }, air: WINTER_NOON, edge: EDGE, trails: TRAILS, decks, tanks: [],
  field: () => penger().land.field(), trees: () => penger().trees, ruts: () => { const m = penger(); return m.land.ruts(Object.entries(m.roads).map(([k, marks]) => ({ marks, half: k === 'north' || k === 'south' ? 2.1 : 1.9 }))); },
  war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [60, 85], every: [45, 70], gather: 18, last: 50 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? penger().land.height(x, z), z })) })), roads: () => [] },
  build(g) {
    const m = penger(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); for (const b of m.banks) g.bank(b); g.scatter.add(m.things.stones); for (const p of m.poles) g.poles(p);
    for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y); g.flag(us.x - 6, us.z - 6, 'us', 'American camp'); g.flag(de.x + 6, de.z + 6, 'de', 'German camp');
  },
};
export { ROADS };
