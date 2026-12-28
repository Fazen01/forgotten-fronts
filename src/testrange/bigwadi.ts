import { BASES, BIG_PATHS, BIG_ROADS, BREACHES, EDGE, FLAGS, GATES, GIANT, INN, PAN, WADI, atGiant, bigwadi, decks } from '../maps/bigwadi';
import { plants } from '../maps/bigwadiwoods';
import { DRY } from '../physics/Heightfield';
import { DITCH, PATHS, ROADS } from '../maps/wadi';
import type { Approach } from '../battle/War';
import type { Area } from './areas';
import { sands } from './wadi';
/** The big map of the desert. What stands where is decided in maps/bigwadi.ts; here it is put into the world. */
const { uk, it } = BASES;
/** Ways into the two new places; for the old ones those of the smaller map count. */
const approaches = (): Approach[] => {
  const { land } = bigwadi(), l: Approach[] = [...sands.war!.approaches!()], g = (x: number, z: number) => ({ x, y: land.height(x, z), z }), G = (u: number, v: number) => g(...atGiant(u, v)), add = (to: string, want: number, ...way: Approach['way'][number][]) => l.push({ to, want, way });
  /* the plane: round either end of the ridge and behind heaps and drums; over the ridge by the three paths; along the aqueduct; from the far side in the furrow it ploughed itself; in at the nose and through the hold */
  add('giant', 1.2, g(-128, -126), g(-84, -146), g(-46, -150), G(-10, 9)); add('giant', 1.2, g(126, -126), g(88, -142), g(46, -158), G(-8, -9)); add('giant', 1.0, g(-40, -122), g(-22, -146), G(-4, 9)); add('giant', 1.0, g(58, -122), g(28, -148), G(12, -6)); add('giant', 1.2, g(19, -114), G(19, 0), G(11, 0)); add('giant', 0.9, g(-104, -164), g(-74, -205), g(-29, -211), G(-24, 0)); add('giant', 0.9, g(112, -180), g(60, -208), g(18, -196), G(-22, -4)); add('giant', 0.8, g(80, -170), g(38, -172), G(-6, -14));
  /* the inn: from every gate, through both gaps in the wall, down the covered market, through the yard of the dyers, in at the back */
  const [n, w, e] = GATES, y = land.height(INN.x, INN.z) + INN.floor, at = (x: number, z: number) => ({ x: INN.x + x, y, z: INN.z + z }); add('inn', 1.0, g(n[0], n[1]), g(4, 138), at(0, -8)); add('inn', 1.2, g(w[0], w[1]), g(-32.4, 164), g(-15, 160), at(0, -8)); add('inn', 1.2, g(e[0], e[1]), g(32, 143.4), g(16, 150), at(0, -8)); add('inn', 1.1, g(w[0], w[1]), g(-46, 180), g(-25.6, 187.6), g(-13, 184), at(0, 8)); add('inn', 1.2, g(66, 171), g(...BREACHES[1]), g(27, 180), g(13.4, 182.4), at(0, 8)); add('inn', 1.2, g(-36, 215), g(...BREACHES[0]), g(-13, 190), at(0, 8)); add('inn', 0.9, g(e[0], e[1]), g(32, 143.4), g(30, 156), g(28, 178), g(13.4, 182.4), at(0, 8)); add('inn', 0.8, g(n[0], n[1]), g(4, 130), g(-17, 140.6), g(-32, 142), g(-46, 150), g(-32, 164), g(-15, 167)); return l;
};
export const bigSands: Area = {
  ...sands, silt: true, packs: [...sands.packs, 'gigant', 'medina', 'hanpiha', 'wrecks'].filter((p, i, a) => a.indexOf(p) === i), stuff: [...sands.stuff!, 'd_salt', 'kone'], edge: EDGE,
  start: { x: uk.x, z: uk.z, yaw: uk.yaw }, camps: { uk: { ...uk }, it: { ...it } }, field: () => bigwadi().land.field(), water: (x, z) => { const { land } = bigwadi(); return land.tide?.[land.index(x, z)] ?? DRY; }, plants, decks: (x, z) => decks(x, z) as number[], soft: (x, z) => x < 41 || Math.abs(z) > 104,
  /* the wind has the plane to itself; under the arches of the market and the gates it echoes a little */ rings: (x, y, z) => { const o = sands.rings!(x, y, z); if (o) return o; if (Math.abs(z) < 106) return 0; if (z > 0) return (x > -41.4 && x < -23.4 && Math.abs(z - 164) < 2.4) || GATES.some(([a, b, c]) => (c ? Math.abs(z - b) < 2 && Math.abs(x - a) < 3.4 : Math.abs(x - a) < 2 && Math.abs(z - b) < 3.4)) ? (y < 11 ? 0.3 : 0) : 0; const c = Math.cos(GIANT.yaw), s = Math.sin(GIANT.yaw), u = (x - GIANT.x) * c - (z - GIANT.z) * s, v = (x - GIANT.x) * s + (z - GIANT.z) * c; return u > -8 && u < 9 && Math.abs(v) < 1.8 && y < PAN.y + 4 ? 0.3 : 0; },
  words: [['White Town', -4, 141], ['Dyers', 33, 171], ['Salt Pan', 34, -186], ['Salt Works', -60, -164], ['Aqueduct', 74, -178], ['Palm Gardens', 118, 176], ['Cactus Farms', -116, 164]],
  war: { ...sands.war!, flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, steady: [0.98, 1.02], reach: 290, approaches, roads: () => [...ROADS, ...PATHS, WADI, DITCH, ...BIG_ROADS, ...BIG_PATHS].map((p) => p.filter(([x, z]) => Math.abs(x) < 172 && z > -221 && z < 222).map(([x, z]) => ({ x, z }))) },
  build(g) { const m = bigwadi(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y, 'hiekkasalko'); g.flag(uk.x + 8, uk.z - 8, 'uk', 'British camp', undefined, 'hiekkasalko'); g.flag(it.x - 8, it.z - 8, 'it', 'Italian camp', undefined, 'hiekkasalko'); },
};
