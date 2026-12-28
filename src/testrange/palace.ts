import { masts } from './masts';
import { smoothstep } from '../core/math';
import { BASES, EDGE, FLAGS, RUIN, TRACKS, beyond, palace, raked, wood } from '../maps/palace';
import { within } from '../maps/clay';
import { sculpture } from '../maps/palaceclay';
import { decks } from '../maps/palacedecks';
import { plants } from '../maps/palacewoods';
import { DRY } from '../physics/Heightfield';
import { OCTOBER } from '../render/Atmosphere';
import type { Approach } from '../battle/War';
import type { HulkAt } from '../vehicles/Hulks';
import type { Area } from './areas';
const { su, de } = BASES;
/** Good ways to attack: without them everybody would take the shortest one, and nobody would come through the grotto, over the heap of rubble or through the green tunnel. */
const approaches = (): Approach[] => {
  const { land } = palace(), g = (x: number, z: number, y = land.height(x, z)) => ({ x, y, z }), l: Approach[] = [], add = (to: string, want: number, ...way: Approach['way'][number][]) => l.push({ to, want, way });
  /* the palace: from the court, up the stairs from the garden, through the breach, over the bridge of the park, by the green tunnel */
  add('palace', 1.2, g(-60, -127), g(-4, -124), g(0, -108), g(0, -84)); add('palace', 1.2, g(-86, -22), g(-60, -36), g(-42, -36)); add('palace', 1, g(0, 60), g(0, 10), g(0, -20), g(0, -32)); add('palace', 1.2, g(42, 6), g(24, -4), g(19, -18), g(19, -30)); add('palace', 1.2, g(146, -36), g(98, -36), g(54, -36), g(40, -36));
  /* the ruin: along the shore, through the grotto, by the path from the south, through the leaves from the east */
  add('ruin', 1, g(-188, 44), g(-160, 74), g(-132, 82)); add('ruin', 1.7, g(-112, -14), g(-106, 47), g(-104, 60), g(-104, 70, 3.4), g(-108.6, 70.8, 3.4), g(-113.4, 74.2, 6.55), g(-109, 82.5, 13)); add('ruin', 1.1, g(-50, 56), g(-70, 96), g(-82, 92)); add('ruin', 1, g(-30, 134), g(-88, 110), g(-94, 92));
  /* the maze: its four gates */
  add('maze', 1.2, g(58, 46), g(70, 76), g(74, 85.5)); add('maze', 1.2, g(98, 108), g(98, 98)); add('maze', 1.2, g(142, 66), g(122, 66.5)); add('maze', 1.1, g(110, 2), g(98, 30), g(86.6, 54));
  /* the glasshouse: through the beds, by the orchard, from the drive, from the south */
  add('glass', 1.1, g(146, -36), g(160, -36), g(178, -36)); add('glass', 1.2, g(104, -80), g(140, -70), g(160, -66), g(186, -62)); add('glass', 1.1, g(110, 2), g(146, -4), g(180, 4)); add('glass', 1, g(232, -10), g(214, -20));
  /* the stables: the gate from the park, the hole in the wall, from the avenue, through the paddock */
  add('stables', 1.1, g(-112, -14), g(-138, -30), g(-164, -40)); add('stables', 1.2, g(-112, -122), g(-130, -92), g(-150, -56), g(-168, -54)); add('stables', 1.1, g(-180, 66), g(-196, 14), g(-196, -10)); add('stables', 1.1, g(-200, -112), g(-222, -76), g(-222, -52)); return l;
};
/** Pictures of the ground, in the order of render/Terrain.ts. */
const GROUND = ['pa_grass', 'pa_road', 'pa_floor', 'pa_mud', 'g_cobble', 'pa_rubble', 'pa_bed', 'pa_dry'];
/** What the tanks of the day before have left: they cost next to nothing, and one can lie behind them. */
const HULKS: HulkAt[] = [{ k: 't34', x: -36, z: -121.5, yaw: 1.25, top: 0.5, l: true, sunk: 0.12 }, { k: 't34', x: 62, z: -134, yaw: 1.9, top: 'off', r: true, sunk: 0.2, lean: 0.05 }, { k: 'stug', x: 21, z: -101, yaw: 2.6, l: true, sunk: 0.1 }, { k: 'panzer4', x: -128, z: -12, yaw: -1.9, top: -0.7, r: true, sunk: 0.18, lean: -0.06 }, { k: 't34', x: 168, z: 34, yaw: 1.0, top: 1.1, sunk: 0.15, lean: 0.04 }, { k: 'panzer4', x: 128, z: -58, yaw: -1.2, top: 2.2, l: true, sunk: 0.14 }];
/** The palace in Courland. What stands where is decided in maps/palace.ts and its helpers; here it is put into the world. */
export const courland: Area = {
  season: 'summer', woods: true, hills: true, lake: true, mirrors: /^(pl_|lt_|tl_(talli|vaunut)|pp_(raunio|kaari|paviljonki|portaat|patsas|terassi)|pu_(silta|huvimaja|aita))/, gilded: true, sands: GROUND, year: 1944, sides: ['su', 'de'], words: [['Avenue of limes', 0, -134], ['Rose garden', 0, 27], ['Grotto', -104, 58], ['Orchard', 102, -92], ['Green tunnel', 96, -29], ['Pond', -146, 34], ['Hay meadow', 44, 116]], packs: ['salko', 'forts', 'village', 'army', 'war', 'palatsi', 'palatsipiha', 'puisto', 'yard', 'lasitalo', 'tallit', 'keittio'], stuff: ['pa_parquet', 'pa_gilt', 'pa_sky', 'pa_sheet', 'pa_hedge', 'lime', 'ashlar', 'checker', 'kaluste', 'koti', 'clinker', 'limewash', 'pa_floor', 'gr_reg', 'gr_rock', 'signs3'], clay: ['ruin'], decks, buried: (x, y, z) => within([sculpture], x, y, z), rings: (x, y, z) => (y < 9 && sculpture.f(x, y, z) > 0 && Math.hypot(x - RUIN.x, z - RUIN.z + 11) < 7 && sculpture.f(x, y + 4.4, z) < 0 ? 0.6 : 0),
  start: { x: su.x, z: su.z, yaw: su.yaw }, camps: { su: { ...su }, de: { ...de } }, air: OCTOBER, edge: EDGE,
  ranges: { high: 60, reach: 2600, seed: 44, isle: beyond, lush: true, grain: 'woods', gold: 0.6 },
  field: () => palace().land.field(), water: (x, z) => { const { land } = palace(); return land.tide?.[land.index(x, z)] ?? DRY; }, surf: () => false, flow: () => [0, 0], trees: () => [], plants, flora: 'autumn', ruts: raked, falling: (x, z) => Math.min(1, 0.25 + wood(x, z) + 0.9 * smoothstep(17, 9, Math.abs(z + 127))),
  hulks: HULKS, tanks: [], war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [80, 110], every: [45, 70], gather: 22, last: 60 }, approaches, roads: () => Object.values(TRACKS).map((l) => l.map(([x, z]) => ({ x, z }))) },
  build(g) { const m = palace(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); masts(g, FLAGS, { maze: [0, 0, true] }); g.flag(su.x + 7, su.z - 6, 'su', 'Soviet camp'); g.flag(de.x - 7, de.z - 6, 'de', 'German camp'); },
};
