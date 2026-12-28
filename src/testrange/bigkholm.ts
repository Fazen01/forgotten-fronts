import { BASES, EDGE, FLAGS, bigkholm } from '../maps/bigkholm';
import type { Area } from './areas';
import { stormTown } from './kholm';
const { de, su } = BASES;
/** Kholm, big. What stands where is decided in maps/bigkholm.ts; here it is put into the world. */
export const bigTown: Area = {
  ...stormTown, packs: [...stormTown.packs, 'torg'], stuff: [...stormTown.stuff!, 'signs3'], edge: EDGE, start: { x: de.x, z: de.z, yaw: de.yaw }, camps: { de: { ...de }, su: { ...su } },
  words: [...stormTown.words!, ['Glider Field', -128, -192], ['Timber Yard', 128, 192], ['Fire Tower', 18, -184], ['Boiler House', -14, 188]],
  field: () => { const f = bigkholm().land.field(); f.storm = true; return f; }, trees: () => bigkholm().trees,
  ruts: () => { const m = bigkholm(); return m.land.ruts(Object.entries(m.roads).map(([k, marks]) => ({ marks, half: k.startsWith('street') ? 2.7 : k.startsWith('river') ? 1.8 : 2.4 }))); },
  war: { ...stormTown.war!, flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, steady: [0.945, 1.055], roads: () => Object.values(bigkholm().roads) },
  build(g) {
    const m = bigkholm(); for (const t of m.things.items) { const s = g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); if (s && t.hurt) g.broken.wreck(s, { x: 0, z: 5 }); } for (const b of m.banks) g.bank(b); g.scatter.add(m.things.stones); for (const p of m.poles) g.poles(p);
    for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(de.x + 8, de.z - 9, 'de', 'German camp'); g.flag(su.x - 8, su.z + 9, 'su', 'Soviet camp');
  },
};
