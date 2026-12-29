import { masts } from './masts';
import { BASES, EDGE, FLAGS, TRACKS, beyond, burma, inland } from '../maps/burma';
import { plants } from '../maps/burmawoods';
import { temples } from '../maps/burmaclay';
import { decks } from '../maps/burmadecks';
import { within } from '../maps/clay';
import type { Approach } from '../battle/War';
import { DRY } from '../physics/Heightfield';
import { BURMA_MORNING } from '../render/Atmosphere';
import type { Area } from './areas';
const { uk, jp } = BASES;
/** Pictures of the ground, in the order of render/Terrain.ts. */
const GROUND = ['bu_grass', 'bu_road', 'bu_floor', 'bu_mud', 'bu_rock', 'bu_field', 'bu_bed', 'bu_dry'];
/** Good ways to attack. Without them everybody would climb the hill by the nearest stairway, and nobody would come through the sunken ox road, over the long bridge or up the cleft in the north. */
const approaches = (): Approach[] => {
  const { land } = burma(), g = (x: number, z: number, y = land.height(x, z)) => ({ x, y, z }), l: Approach[] = [], add = (to: string, want: number, ...way: Approach['way'][number][]) => l.push({ to, want, way });
  /* the monastery: four gates, and the hole in the northern wall that one reaches by the ox road */
  add('monastery', 1, g(-82, -8), g(-110, -26)); add('monastery', 1.2, g(-104, 72), g(-130, 40), g(-142, 12)); add('monastery', 1.3, g(-104, -122), g(-134, -106), g(-147, -74)); add('monastery', 1, g(-202, -10), g(-186, -26));
  /* the village: down the pier, the western pier, and the long bridge from the mill */
  add('village', 1.2, g(-24, 71), g(-24, 88, 1.6)); add('village', 1.1, g(-104, 72), g(-82, 74), g(-80, 90, 1.6), g(-66, 104, 1.6)); add('village', 1.6, g(154, 76), g(140, 89.4, 2.5), g(100, 95, 2.5), g(44, 102.8, 2.5), g(20, 104, 1.6));
  /* the pagoda: the three stairways and the cleft */
  add('pagoda', 1, g(-82, -8), g(-55, -8), g(-31, -8)); add('pagoda', 1, g(82, -8), g(55, -8), g(31, -8)); add('pagoda', 1.1, g(0, 72), g(0, 47), g(0, 24)); add('pagoda', 1.5, g(14, -91), g(30, -70), g(6, -57), g(-10, -43));
  /* the temples: along both forest paths, by the ox road, down from the hill */
  add('temples', 1.1, g(-70, -106), g(-36, -112), g(-6, -113)); add('temples', 1.2, g(-104, -122), g(-62, -126), g(-24, -128), g(4, -124)); add('temples', 1.1, g(156, -88), g(108, -104), g(72, -112)); add('temples', 1, g(20, -91));
  /* the mill: from the hill, from the camp, from the south along the shore, and through the rice */
  add('mill', 1, g(98, -2), g(114, 14), g(126, 32)); add('mill', 1, g(222, -6), g(198, 12), g(181, 34)); add('mill', 1.2, g(236, 58), g(206, 82), g(154, 74)); add('mill', 1.3, g(-24, 100, 1.6), g(44, 102.8, 2.5), g(100, 95, 2.5), g(140, 89.4, 2.5), g(154, 76)); return l;
};
/** The golden hill in Burma. What stands where is decided in maps/burma.ts and its helpers; here it is put into the world. */
export const golden: Area = {
  season: 'summer', tropic: true, lake: true, mirrors: /^b_(talo_|lankku_|tasku|vesiportaat|silta|vene_|paalut|pagoda|stupa|tazaung|portti|avoporras|muuri|saareke)/, sands: GROUND, year: 1944, sides: ['uk', 'jp'], words: [['Teak bridge', 92, 104], ['Temple field', 34, -132], ['Elephant grass', 170, -108], ['Rice terraces', 196, 12], ['Bamboo wood', -120, -104], ['Fisherman\'s Lake', -130, 128]], packs: ['salko', 'forts', 'village', 'army', 'burma', 'burmaluostari', 'burmakyla', 'burmamylly', 'burmaleiri', 'jeep', 'kuorma_jp'], clay: ['temples'], stuff: ['bu_rock', 'bu_floor', 'bu_gold', 'bu_carve', 'bu_teak', 'bu_lacquer', 'bu_tile', 'bu_brick', 'limewash', 'lehti', 'punos', 'aalto', 'j_bamboo', 'palmwood', 'saarikyltit'],
  start: { x: uk.x, z: uk.z, yaw: uk.yaw }, camps: { uk: { ...uk }, jp: { ...jp } }, air: BURMA_MORNING, edge: EDGE,
  ranges: { high: 150, reach: 2600, seed: 31, isle: beyond, lush: true, grain: 'woods', gold: 0.12 },
  field: () => burma().land.field(), water: (x, z) => { const { land } = burma(); return land.tide?.[land.index(x, z)] ?? DRY; }, surf: () => false, flow: (x, z) => (inland(x, z) < 9 ? [0.03, 0.01] : [0, 0]), trees: () => [], plants, flora: 'monsoon', decks, buried: (x, y, z) => within(temples, x, y, z),
  tanks: [], war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [80, 110], every: [45, 70], gather: 22, last: 60 }, approaches, roads: () => Object.values(TRACKS).map((l) => l.map(([x, z]) => ({ x, z }))) },
  build(g) { const m = burma(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); masts(g, FLAGS, { temples: [0, 0, true] }); g.flag(uk.x + 7, uk.z - 6, 'uk', 'British camp'); g.flag(jp.x - 7, jp.z - 6, 'jp', 'Japanese camp'); },
};
