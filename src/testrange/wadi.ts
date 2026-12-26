import { BASES, EDGE, FLAGS, PATHS, ROADS, WADI, DITCH, buried, decks, wadi } from '../maps/wadi';
import { DESERT_AFTERNOON } from '../render/Atmosphere';
import { CISTERN, FORUM, HILL, KSAR, WELLS, cistern, pits } from '../maps/wadiclay';
import { plants } from '../maps/wadiwoods';
import { DRY } from '../physics/Heightfield';
import type { Area } from './areas';
import type { Approach } from '../battle/War';
const lid = (x: number, y: number, z: number) => cistern.f(x, y + 3, z) < 0 || cistern.f(x, y + 2.4, z) < 0 || cistern.f(x, y + 1.6, z) < 0, roof = (x: number, y: number, z: number) => pits.f(x, y + 0.7, z) < 0 || pits.f(x, y + 1.3, z) < 0;
const { uk, it } = BASES;
/** Good ways to attack. Without them everybody takes the shortest way over the open plain, and nobody uses the dark passages, the water channel, the dry river and the back of the ridge. */
const approaches = (): Approach[] => {
  const { land } = wadi(), g = (x: number, z: number) => ({ x, y: land.height(x, z), z }), at = (x: number, y: number, z: number) => ({ x, y, z }), H = HILL.floor, C = CISTERN.floor, K = KSAR.floor, l: Approach[] = [];
  const add = (to: string, want: number, ...way: Approach['way'][number][]) => l.push({ to, want, way });
  /* through the hill: the eastern passage, the western one, the southern one; and over the top and down the stair */
  add('pits', 1.6, at(-53, H, -7.4), at(-74.5, H, -9)); add('pits', 1.4, at(-123, H, -5.3), at(-101, H, -8.5)); add('pits', 1.6, at(-74.4, H, 33.5), at(-76, H, 11.5)); add('pits', 1, g(-79, 14), g(-87.6, 8.4));
  /* the ridge: along its crest, and behind it where nobody looks */
  add('arch', 1, g(-36, -86), g(-18, -79), g(0, -76)); add('arch', 0.9, g(-46, -108), g(-20, -102), g(4, -92)); add('arch', 1, g(54, -87), g(34, -79)); add('arch', 0.9, g(66, -106), g(40, -100), g(22, -88)); add('arch', 0.8, g(-24, -16), g(-12, -30), g(2, -44), g(12, -58));
  /* the storehouse: gate, breach, over the fallen corner onto the roof, and up out of the dry river */
  add('ksar', 1, g(-30, -2), at(-19.5, K, 0)); add('ksar', 1, g(28, 6), at(19.5, K, 0.4)); add('ksar', 1.5, g(24, 13), at(10, K + 2 * KSAR.storey - 0.6, 9.6), at(4, K + 2 * KSAR.storey, 9)); add('ksar', 1.1, g(-45, 6), g(-30, 8), at(-19.5, K, 0));
  /* the oasis: down the bed of the river, through the market lane, along the western gardens, from the ditch in the east */
  add('oasis', 1.2, g(-43, 34), g(-31, 47), g(-23, 60)); add('oasis', 1.5, g(13, 27), g(17.2, 45), g(14.5, 57), g(5, 64)); add('oasis', 0.8, g(-80, 64), g(-54, 70)); add('oasis', 1, g(45, 60), g(36, 68), g(14, 69));
  /* the Roman town: from the ditch through the water channel, the cistern and up the stair; past the theatre; from the south along the ditch */
  add('rome', 2.2, at(43.6, C, -21.4), at(60, C, -11.9), at(80, C, -9), at(93.4, FORUM.y, -6.4)); add('rome', 0.9, g(58, -58), g(80, -54), g(84, -38)); add('rome', 1, g(45, 38), g(60, 36), g(84, 20)); return l;
};
/** Wadi Akarit. What stands where is decided in maps/wadi.ts and maps/wadiclay.ts; here it is put into the world. */
export const sands: Area = {
  season: 'summer', woods: true, hills: true, sandy: true, year: 1942, sides: ['uk', 'it'], packs: ['menzel', 'souk', 'dar', 'ghorfa', 'kubba', 'wadipiha', 'wrecks', 'wadileiri', 'jeep', 'forts', 'village', 'army'], stuff: ['adobe', 'limewash', 'sandrock', 'forumslab', 'romanstone', 'opus', 'palmwood', 'mosaik', 'basar', 'd_reg', 'd_track', 'd_floor', 'd_rubble', 'd_earth', 'canvas', 'telo', 'punos', 'lehti', 'koti', 'kaluste', 'j_bamboo', 'lime'], clay: ['pits', 'ksar', 'arch', 'cistern'],
  start: { x: uk.x, z: uk.z, yaw: uk.yaw }, camps: { uk: { ...uk }, it: { ...it } }, tanks: [], air: DESERT_AFTERNOON, edge: EDGE,
  /* one near the middle of the battle, one near the end if it is still open */ dust: { speed: 14, calm: 72, gust: 36, when: [[0.42, 0.55], [0.74, 0.84]], last: [112, 135], idle: [150, 240], seed: 6, clear: [[CISTERN.x0 - 1, CISTERN.z0 - 1, CISTERN.x1 + 1, CISTERN.z1 + 1, 6.4]] },
  ranges: { high: 150, reach: 1340, seed: 5, desert: 640 }, soft: (x) => x < 41, cellar: { x0: CISTERN.x0, x1: CISTERN.x1, z0: CISTERN.z0, z1: CISTERN.z1, y: CISTERN.water, floor: CISTERN.floor, spring: CISTERN.spring, bay: CISTERN.bay, post: 0.4, wells: WELLS },
  /* it echoes in the cistern most, in the passages of the pit houses a little */ rings: (x, y, z) => { const d = Math.max(CISTERN.x0 - x, x - CISTERN.x1, CISTERN.z0 - z, z - CISTERN.z1, 0); return y < 5.6 && x > 42 && x < 94 && z < -1 && z > -25 && lid(x, y, z) ? Math.max(0.35, 1 - d * 0.05) : x < -52 && x > -124 && y < 8.4 && roof(x, y, z) ? 0.3 : 0; },
  field: () => wadi().land.field(), water: (x, z) => { const { land } = wadi(); return land.tide?.[land.index(x, z)] ?? DRY; }, flow: (x, z) => (z < 60 && x < -18 ? [0.03, 0.08] : [0.02, 0.01]), trees: () => [], plants, flora: 'oasis', decks: (x, z) => decks(x, z) as number[], buried,
  war: { flags: FLAGS, rules: { tickets: 220, limit: 30 * 60 }, assaults: { first: [70, 95], every: [45, 65], gather: 22, last: 50 }, approaches, roads: () => [...ROADS, ...PATHS, WADI, DITCH].map((p) => p.filter(([x, z]) => Math.abs(x) < 172 && Math.abs(z) < 114).map(([x, z]) => ({ x, z }))) },
  build(g) { const m = wadi(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y, 'hiekkasalko'); g.flag(uk.x + 8, uk.z - 8, 'uk', 'British camp', undefined, 'hiekkasalko'); g.flag(it.x - 8, it.z - 8, 'it', 'Italian camp', undefined, 'hiekkasalko'); },
};
