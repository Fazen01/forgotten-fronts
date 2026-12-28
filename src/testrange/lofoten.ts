import { masts } from './masts';
import type { Approach } from '../battle/War';
import { BASES, DECK, EDGE, FLAGS, SHIP, TRACKS, WORDS, beyond, lofoten } from '../maps/lofoten';
import { along, tunnel } from '../maps/lofotenclay';
import { decks } from '../maps/lofotendecks';
import { plants } from '../maps/lofotenwoods';
import { within } from '../maps/clay';
import { DRY } from '../physics/Heightfield';
import { NORTH_MORNING } from '../render/Atmosphere';
import type { Area } from './areas';
const { uk, de } = BASES;
/** Pictures of the ground, in the order of render/Terrain.ts: turf, gravel road, heath, earth, gneiss, old snow, shell sand, dry grass. */
const GROUND = ['nf_grass', 'nf_road', 'nf_heath', 'nf_mud', 'nf_rock', 'snow', 'nf_beach', 'nf_dry'];
/** Good ways to attack: without them everybody would run along the road, and nobody would use the walks over the water, the gate behind the church, the hold of the steamer or the tunnel. */
const approaches = (): Approach[] => {
  const { land } = lofoten(), g = (x: number, z: number, y = land.height(x, z)) => ({ x, y, z }), d = (x: number, z: number, up = 0) => ({ x, y: DECK + up, z }), t = (x: number, z: number) => ({ x, y: along(x, z)[2], z }), l: Approach[] = [], add = (to: string, want: number, ...way: Approach['way'][number][]) => l.push({ to, want, way });
  /* the farm: up from the beach, along the shore road, from the church through the birches, by the boathouses */
  add('farm', 1.2, g(-226, 44), g(-208, 22), g(-196, 0)); add('farm', 1.2, g(-96, -19), g(-120, -14), g(-146, -12)); add('farm', 1.2, g(-94, -92), g(-138, -78), g(-158, -58)); add('farm', 1.1, g(-124, 6), g(-134, 24), g(-160, 16), g(-168, -4));
  /* the church: the gate, from behind through the birches, over the shelf, from the racks */
  add('church', 1.2, g(-96, -19), g(-92, -40), g(-82, -58)); add('church', 1.2, g(-158, -58), g(-138, -78), g(-114, -92), g(-94, -92)); add('church', 1.2, g(22, -60), g(-28, -72), g(-52, -76)); add('church', 1, g(-42, -24), g(-46, -44), g(-54, -64));
  /* the steamer: down the long walk, over the western walk, along the eastern one, over the gangways */
  add('steamer', 1.3, d(6, -8), d(6, 14), d(6, 30), g(6, 44), d(5, 76)); add('steamer', 1.7, d(-38, -6), d(-38, 14), d(-38, 46), g(-22, 46), d(-14, 77)); add('steamer', 1.1, d(42, -4), d(42, 14), d(42, 46), g(36, 48), d(30, 77)); add('steamer', 0.6, d(78, 34), d(78, 46), d(60, 46), d(42, 46), g(34, 56));
  /* the works: the road from both sides, the quay, the walk over the bay */
  add('works', 1.2, g(24, -21), g(50, -17), g(66, -6), g(78, 5)); add('works', 1.6, d(42, 14), d(42, 46), d(60, 46), d(78, 46), d(78, 34)); add('works', 1.2, g(142, 62), g(132, 48), g(124, 32), g(116, 16)); add('works', 1.3, t(154, -7.6), t(130, -8), g(113, -5.4), g(104, 2));
  /* the battery: round the spur, over it, through the tunnel, by the saddle in the north */
  add('guns', 1.2, g(116, 16), g(124, 32), g(132, 48), g(142, 62), g(154, 62)); add('guns', 1.2, g(116, 16), g(126, 21), g(145, 30), g(166, 38)); add('guns', 1.6, g(106, -1), t(130, -8), t(154, -7.6), g(176, -3), g(190, 6)); add('guns', 1.1, g(98, -64), g(139, -73.5), g(184, -62), g(212, -4), g(204, 18)); return l;
};
/** Lofoten. What stands where is decided in maps/lofoten.ts and its helpers; here it is put into the world. */
export const north: Area = {
  season: 'summer', woods: true, hills: true, swim: true, cold: true, sands: GROUND, year: 1944, sides: ['uk', 'de'], packs: ['salko', 'forts', 'village', 'army', 'war', 'nororbu', 'nomaa', 'nolaiva', 'notyo', 'eifel4', 'regelbau', 'satama', 'lcvp', 'ruins'], stuff: ['nf_rock', 'nf_road', 'nf_grass', 'moosbeton', 'eifelkyltit', 'kaluste', 'koti', 'laiva', 'schiefer', 'signs2', 'signs3', 'damask', 'stock', 'masonry', 'olive', 'shingle', 'seam', 'siding', 'gr_wood'],
  start: { x: uk.x, z: uk.z, yaw: uk.yaw }, camps: { uk: { ...uk }, de: { ...de } }, air: NORTH_MORNING, edge: EDGE, words: [...WORDS, ['Vestfjord', 150, 108]],
  ranges: { high: 420, reach: 3400, seed: 68, isle: beyond, snowy: true },
  field: () => lofoten().land.field(), water: (x, z) => { const { land } = lofoten(); return land.tide?.[land.index(x, z)] ?? DRY; }, surf: (x, z) => z > 86 && x < -150, flow: () => [0.015, 0.01], trees: () => [], plants, flora: 'summer', clay: ['tunnel'], decks, buried: (x, y, z) => within([tunnel], x, y, z), rings: (x, y, z) => (tunnel.f(x, y, z) > 0 && x > 118 && x < 166 && Math.abs(z + 7) < 11 && tunnel.f(x, y + 5, z) < 0 ? 0.6 : 0),
  tanks: [], war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [80, 110], every: [45, 70], gather: 22, last: 60 }, approaches, roads: () => Object.values(TRACKS).map((l) => l.map(([x, z]) => ({ x, z }))) },
  build(g) { const m = lofoten(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); masts(g, FLAGS, { steamer: [-0.4, 2.4], works: [0, 0.4, true] }); g.flag(uk.x + 9, uk.z - 5, 'uk', 'British camp'); g.flag(de.x - 9, de.z - 5, 'de', 'German camp'); void SHIP; },
};
