import { masts } from './masts';
import type { Approach } from '../battle/War';
import { BASES, EDGE, FLAGS, TRACKS, WATER, WORDS, beyond, veerdam, worn } from '../maps/veerdam';
import { decks } from '../maps/veerdamdecks';
import { screens } from '../maps/veerdamland';
import { plants } from '../maps/veerdamwoods';
import { DRY } from '../physics/Heightfield';
import { VEERDAM_EVENING } from '../render/Atmosphere';
import type { HulkAt } from '../vehicles/Hulks';
import type { Area } from './areas';
const { us, de } = BASES;
/** Pictures of the ground, in the order of render/Terrain.ts: meadow, clinker road, field and garden earth, river clay, cobbles, brick dust, river bed, stubble. */
const GROUND = ['hl_grass', 'hl_road', 'hl_field', 'hl_clay', 'hl_cobble', 'hl_grit', 'pa_bed', 'pa_dry'];
/** Good ways to attack: without them everybody would run down the main street, and nobody would use the dyke, the foreland, the arch bridge, the lock or the orchard. */
const approaches = (): Approach[] => {
  const { land } = veerdam(), g = (x: number, z: number, y = land.height(x, z)) => ({ x, y, z }), l: Approach[] = [], add = (to: string, want: number, ...way: Approach['way'][number][]) => l.push({ to, want, way });
  /* the mill: along the top of the dyke, over the moat and up the path, through the meadow by the river, from the willow fields */
  add('mill', 1.1, g(-50, 75), g(-84, 71), g(-112, 67), g(-132, 63)); add('mill', 1.3, g(-60, 0), g(-104, 0), g(-118, 0, 0.93), g(-134, 8), g(-131, 36)); add('mill', 1.3, g(-34, 103), g(-70, 103), g(-110, 98), g(-140, 90), g(-150, 74)); add('mill', 1, g(-178, -50), g(-180, -24), g(-170, 14), g(-166, 36));
  /* the market: from the south by the church street, over the northern bridge of the moat, through the alley from the quay, over the arch bridge */
  add('market', 1.1, g(-112, 0), g(-76, 0), g(-62, -8), g(-62, -36)); add('market', 1.3, g(-166, -74), g(-146, -86), g(-118, -88, 0.93), g(-100, -88)); add('market', 1.2, g(-12, -4), g(-11, -30), g(-24, -42), g(-46, -42)); add('market', 1.3, g(40, -88), g(8, -88), g(0, -88, 2.7), g(-10, -88), g(-44, -88));
  /* the lift bridge: both streets, both quays, over the lock */
  add('bridge', 1, g(-76, 0), g(-40, 0), g(-14, 0)); add('bridge', 1, g(84, 2), g(44, 0), g(14, 0)); add('bridge', 1.2, g(-44, -88), g(-11, -80), g(-11, -44), g(-11, -12)); add('bridge', 1.2, g(60, -88), g(12, -84), g(11.4, -48), g(11.4, -12)); add('bridge', 1.2, g(-60, 50), g(-22, 50), g(-11.4, 40), g(-11.4, 10)); add('bridge', 1.2, g(50, 72), g(14, 72), g(12, 52), g(35, 36), g(26, 18), g(11.4, 8));
  /* the farm: up the lane between the poplars, under the apple trees, from the arch bridge, from the hay in the east */
  add('farm', 1, g(106, 3), g(105, -20), g(104, -44)); add('farm', 1.3, g(62, -2), g(74, -14), g(80, -26), g(84, -46), g(98.6, -63.8)); add('farm', 1.2, g(8, -88), g(40, -88), g(78, -83), g(92, -74)); add('farm', 1.2, g(210, -38), g(182, -58), g(150, -60), g(126, -62)); add('farm', 1, g(150, 8), g(150, -12), g(140, -40), g(124, -56));
  /* the brickworks: on the dyke, by the river, down the ramp, past the drying sheds */
  add('works', 1.1, g(14, 73), g(50, 72), g(92, 64), g(114, 74)); add('works', 1.4, g(12, 101), g(40, 101), g(94, 91), g(109, 88), g(118, 100)); add('works', 1.2, g(106, 3), g(131, 22), g(126, 40), g(120, 60), g(130, 74)); add('works', 1.1, g(207, 34), g(214, 64), g(208, 84), g(176, 94)); return l;
};
/** Two days of fighting along the one road that is not a dyke or a ditch. */
const HULKS: HulkAt[] = [{ k: 'sherman', x: -101, z: 1.4, yaw: 1.7, top: 0.4, l: true, sunk: 0.05 }, { k: 'panzer4', x: 72, z: 0.4, yaw: -1.4, top: 'off', r: true, sunk: 0.08 }, { k: 'stug', x: 158, z: 12, yaw: -1.9, l: true, sunk: 0.16, lean: 0.05 }, { k: 'sherman', x: -188, z: 7, yaw: 1.2, top: 1.4, r: true, sunk: 0.2, lean: -0.06 }];
/** Veerdam. What stands where is decided in maps/veerdam.ts and its helpers; here it is put into the world. */
export const veertree: Area = {
  season: 'summer', woods: true, hills: true, swim: true, lake: true, mirrors: /^hl_(talo|kahvila|leipomo|porvari|mokki|raunio|kerk|waag|sulku|kaarisilta|pikkusilta|aak|hoeve|mylly|uuni|piippu|kuivaus|muuri)/, sands: GROUND, year: 1944, sides: ['us', 'de'], words: WORDS,
  packs: ['salko', 'forts', 'village', 'army', 'war', 'yard', 'satama', 'katu', 'ruins', 'eifel4', 'hltalot', 'hltalot2', 'hlsivu', 'hlsilta', 'hlkerk', 'hlmylly', 'hltiili', 'hltila'], stuff: ['hl_brick', 'hl_tile', 'hl_reed', 'hl_signs', 'hl_road', 'hl_paint', 'kaluste', 'koti', 'signs3', 'eifelkyltit', 'ashlar', 'boulder', 'cobble', 'sora', 'clinker', 'lime', 'rooms', 'papers', 'checker', 'lehti', 'parquet', 'f_spruce', 'f_moss', 'f_leaves', 'moosbeton'],
  start: { x: us.x, z: us.z, yaw: us.yaw }, camps: { us: { ...us }, de: { ...de } }, air: VEERDAM_EVENING, edge: EDGE, ranges: { high: 20, reach: 3000, seed: 91, isle: beyond, lush: true, veertree: true },
  field: () => veerdam().land.field(), water: (x, z) => { const { land } = veerdam(); return land.tide?.[land.index(x, z)] ?? DRY; }, surf: () => false, flow: (_x, z) => (z > 104 ? [-0.35, 0.02] : [0, 0]), trees: () => [], plants, flora: 'veertree', ruts: worn, decks, hulks: HULKS,
  tanks: [], screens, war: { flags: FLAGS, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [80, 110], every: [45, 70], gather: 22, last: 60 }, approaches, roads: () => Object.values(TRACKS).map((l) => l.map(([x, z]) => ({ x, z }))) },
  build(g) { const m = veerdam(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); masts(g, FLAGS, { bridge: [5.8, -4.6, true], market: [0, 0] }); g.flag(us.x + 8, us.z - 6, 'us', 'American camp'); g.flag(de.x - 8, de.z - 6, 'de', 'German camp'); void WATER; },
};
