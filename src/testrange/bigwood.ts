import { BASES, BIG_PATHS, BIG_ROADS, DUGOUTS, EDGE, FLAGS, HOUSES, bigwood, flow, level, mud, spruce, wood } from '../maps/bigwood';
import { CLAYS, FLUME, HALL, STAIR, woodFloors } from '../maps/bigwoodclay';
import { CHAPEL, DAM, DOORS, SPAN, damAt, onDam, valleyFace } from '../maps/bigwoodplan';
import { plants } from '../maps/bigwoodwoods';
import { within } from '../maps/clay';
import { DUGOUTS as OLD_DUGOUTS, HOUSES as OLD_HOUSES, PATHS, STREETS, TRAIL } from '../maps/huertgen';
import { curve } from '../maps/shapes';
import type { Approach } from '../battle/War';
import type { Area } from './areas';
import { gorge } from './huertgen';
/** The big map of the Hürtgen Forest. What stands where is decided in maps/bigwood.ts; here it is put into the world. */
const { us, de } = BASES;
const approaches = (): Approach[] => {
  const { land } = bigwood(), l: Approach[] = [], g = (x: number, z: number) => ({ x, y: land.height(x, z), z }), d = (u: number, v: number, y: number) => { const [x, z] = damAt(u, v); return { x, y, z }; }, add = (to: string, want: number, ...way: Approach['way'][number][]) => l.push({ to, want, way });
  for (const q of [-1, 1]) { const m = (x: number, z: number, c: number) => g(q < 0 ? x : 2 * c - x, z);
    /* the lake: through the gallery, through the tunnel, over the dam and round by the shore */ add('lake', 1.2, d(DOORS.valley * q, -8.6, DAM.hall), d(DOORS.valley * q, HALL.v, DAM.hall), d(DOORS.lake * q, HALL.v, DAM.hall), d(DOORS.lake * q, 5.4, DAM.hall)); add('lake', 0.9, d(DOORS.valley * q, -8.6, DAM.hall), d(26 * q, HALL.v, DAM.hall), d((STAIR.top + 0.8) * q, STAIR.v, DAM.hall), d(3 * q, STAIR.v, STAIR.low), d(0, 5.6, DAM.high)); add('lake', 0.9, d(1.2 * q, -10, 0.2), d(0, 5.6, DAM.high)); add('lake', 1.1, d(66 * q, 0, DAM.crest), m(-77, 162, -9), m(-47, 176, -9)); add('lake', 0.9, d(66 * q, 0, DAM.crest), m(-74, 180, -7), m(-58, 210, -7), g(-8, 217)); add('lake', 0.8, m(-119, 138, -8), m(-77, 162, -9), m(-47, 176, -9));
    /* the teeth: along the stream, down through the dead wood, round behind over the farms, along the road */ add('teeth', 1.2, m(-16, -132, 8), m(-30, -164, -4)); add('teeth', 1.1, m(-50, -110, 12), m(-41, -132, 8), m(-30, -148, 0)); add('teeth', 1.2, m(-88, -121, 10), m(-76, -176, 0), m(-40, -171, -4)); add('teeth', 0.9, m(-119, -140, 0), m(-80, -198, 0), m(-34, -194, 0)); }
  return l;
};
export const bigGorge: Area = {
  ...gorge, silt: true, packs: [...gorge.packs, 'talsperre', 'hanpiha'], stuff: [...gorge.stuff!, 'bruchstein', 'f_silt'], clay: CLAYS.map((c) => c.key), edge: EDGE,
  start: { x: us.x, z: us.z, yaw: us.yaw }, camps: { us: { ...us }, de: { ...de } }, field: () => bigwood().land.field(), water: level, flow, plants, decks: (x, z) => [...woodFloors(x, z)], buried: (x, y, z) => within(CLAYS, x, y, z), ruts: mud, falling: (x, z) => 0.12 * wood(x, z) + 0.88 * wood(x, z) * (1 - spruce(x, z)),
  rings: (x, y, z) => { if (z < 118 || z > 166) return 0; const [u, v] = onDam(x, z), U = Math.abs(u); if (v < valleyFace(y) || v > 3.4 || U > HALL.end) return 0; return (Math.abs(v - HALL.v) < HALL.half + 0.4 && y > DAM.hall - 0.6 && y < DAM.hall + 3) || U < FLUME.half + 0.4 || (U < STAIR.top + 2 && Math.abs(v - STAIR.v) < 1.4) ? (y < DAM.crest - 5 ? 1 : 0) : 0; },
  words: [['Old Dam', -12, 137], ['The Inn', -98, 146], ['Dam Keeper', 84, 146], ['Dead Wood', -66, -146], ['Dead Wood', 58, -146]],
  war: { ...gorge.war!, flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, reach: 290, camo: [0.3, 0.5], steady: [0.94, 1.08], approaches, shells: { ...gorge.war!.shells!, roofs: [...OLD_DUGOUTS, ...DUGOUTS, ...[...OLD_HOUSES, ...HOUSES].filter((h) => !/kirche|gutshof/.test(h[0])).map((h) => [h[1], h[2]] as const)].map(([x, z]) => [x, z] as const) }, roads: () => [...TRAIL, ...STREETS, ...PATHS, ...BIG_ROADS, ...BIG_PATHS.map((l) => curve(l))].map((p) => p.map(([x, z]) => ({ x, z }))) },
  build(g) {
    const m = bigwood(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); for (const b of m.banks) g.bank(b); g.scatter.add(m.things.stones);
    for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y); g.flag(us.x + 7, us.z - 8, 'us', 'American camp'); g.flag(de.x - 7, de.z + 8, 'de', 'German camp');
  },
}; void CHAPEL; void SPAN;
