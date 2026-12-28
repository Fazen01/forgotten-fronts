import { BASES, BIG_PATHS, BIG_ROADS, EDGE, FLAGS, INCLINE, PIT, WILD, bigwall } from '../maps/bigwall';
import { CLAYS, MINE, bigFloors, mineRoof } from '../maps/bigwallclay';
import { plants } from '../maps/bigwallwoods';
import { within } from '../maps/clay';
import { FACE, NORTH, PATHS, ROADS, beyond, crest, way } from '../maps/greatwall';
import { LANE } from '../maps/greatwallfields';
import { decks as oldDecks, solids } from '../maps/rampart';
import { curve, turned } from '../maps/shapes';
import type { Approach } from '../battle/War';
import type { Area } from './areas';
import { wall } from './greatwall';
/** The big map of the Great Wall. What stands where is decided in maps/bigwall.ts; here it is put into the world. */
const { cn, jp } = BASES;
const approaches = (): Approach[] => {
  const { land } = bigwall(), g = (x: number, z: number) => ({ x, y: land.height(x, z), z }), l: Approach[] = [...(wall.war!.approaches!() as Approach[])], add = (to: string, want: number, ...way: Approach['way'][number][]) => l.push({ to, want, way }), at = (x: number, y: number, z: number) => ({ x, y, z }), F = PIT.floor;
  const west = [at(6, F + 5, -177.5), at(MINE.room.x, MINE.room.y, MINE.room.z), at(46, F + 0.1, -179)], south = [at(27, F + 4.2, -160), at(MINE.room.x, MINE.room.y, MINE.room.z + 2), at(46, F + 0.1, -179)];
  /* the pit: through both galleries, down the slope of the waggons, down the winding road, over the steps from behind */
  add('mine', 1.6, g(-13, -170), ...west); add('mine', 1.5, g(8, -118), g(23.4, -131), ...south); add('mine', 1, g(58, -134), g(62, -150)); add('mine', 1.1, g(106, -128), g(103, -172), g(74, -205)); add('mine', 1, g(-10, -190), g(26, -211), g(52, -207), g(56, -198)); add('mine', 0.9, g(-104, -136.5), g(-70, -158), g(-30, -166), g(20, -190));
  /* the monastery: up the great stairs, past the graves, from the valley in the east, and down from the summit */
  add('temple', 1, g(-62, 129), g(-62, 148), g(-79, 170)); add('temple', 1.3, g(-118, 158), g(-104, 166), g(-96, 184), g(-83, 190)); add('temple', 1.3, g(4, 124), g(8, 166), g(-14, 186), g(-41, 192)); add('temple', 1.1, g(8, 188), g(-22, 212), g(-49, 217), g(-62, 209)); add('temple', 1, g(-10, 116), g(-24, 152), g(-39, 156), g(-45, 172)); add('temple', 0.9, g(104, 136.5), g(70, 158), g(28, 164), g(-14, 186));
  return l;
};
const inWild = (x: number, z: number) => { if (Math.abs(z) < 118) return false; const q = x * 0.6 + z * 0.8 > 0 ? -1 : 1, X = x * q, Z = z * q; let b = 1e9, s = 0; for (const m of NORTH) { const d = (m.x - X) ** 2 + (m.z - Z) ** 2; if (d < b) { b = d; s = m.s; } } return s > WILD.from + 0.4 && s < WILD.to - 0.6; };
/** The Wall behind the broken stretch belongs to nobody any more: it only has to be solid. */
const rest = () => { const o: Float32Array[] = []; for (const q of [1, -1]) for (let s = WILD.to - 1; s < 290; s += 5) { const p: number[] = []; for (const t of [s, s + 5.2]) for (const v of [-FACE, FACE]) { const a = beyond(t, v), b = beyond(t, v * 1.2); p.push(a.x * q, way(t) + 1.4, a.z * q, b.x * q, crest(t) - 3, b.z * q); } o.push(Float32Array.from(p)); } return o; };
export const bigWall: Area = {
  ...wall, packs: [...wall.packs, 'shanmen'], stuff: [...wall.stuff!, 'h_cliff', 'h_coal', 'h_earth', 'h_rubble'], clay: CLAYS.map((c) => c.key), stands: (x, z) => !inWild(x, z), edge: EDGE,
  rings: (x, y, z) => { if (Math.abs(z) < 118) return wall.rings!(x, y, z); if (z > 0 || x < -16 || x > 50) return 0; const k = mineRoof(x, z); return k > 3.4 && y < bigwall().land.height(x, z, bigwall().roof) - 2.6 ? 0.9 : 0; },
  start: { x: cn.x, z: cn.z, yaw: cn.yaw }, camps: { cn: { ...cn }, jp: { ...jp } }, field: () => bigwall().land.field(), plants, decks: (x, z) => (Math.abs(z) < 122 ? [...oldDecks(x, z), ...bigFloors(x, z)] : [...bigFloors(x, z)]), buried: (x, y, z) => within(CLAYS, x, y, z), solids: () => [...solids().map((s) => s.p), ...rest()],
  words: [['Wood of Pagodas', -108, 176], ['Broken Wall', -101, -136], ['Broken Wall', 101, 136], ['Galleries', 14, -165], ['The Inn', -101, 101], ['Miners’ Houses', 120, -112]],
  war: { ...wall.war!, flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, reach: 290, camo: [0.72, 0.18], approaches, roads: () => [...ROADS, ...PATHS, ...LANE.flatMap((l) => [curve(l), turned(curve(l))]), ...BIG_ROADS, ...BIG_PATHS.map((l) => curve(l)), INCLINE].map((p) => p.map(([x, z]) => ({ x, z }))) },
  build(g) {
    const m = bigwall(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll);
    g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y, f.r === 12 ? 'tornisalko' : undefined); g.flag(cn.x + 7, cn.z - 8, 'cn', 'Chinese camp'); g.flag(jp.x - 7, jp.z + 8, 'jp', 'Japanese camp');
  },
};
