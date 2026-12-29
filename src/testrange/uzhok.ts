import type { Approach } from '../battle/War';
import { SUMMER_AFTERNOON, type AtmosphereDef } from '../render/Atmosphere';
import { BASES, EDGE, FLAGS, WAYS, decks, flow, uzhok } from '../maps/uzhok';
import { plants } from '../maps/uzhokwoods';
import type { Area } from './areas';
const { de, su } = BASES, /** A clear day in October: the sun stands in the south and lights the whole mountainside. */ OCTOBER: AtmosphereDef = { ...SUMMER_AFTERNOON, sunElevation: 29, sunAzimuth: 204, sun: '#ffe2b4', horizon: '#c4d0dc', glow: '#ffe0ae', ground: '#5c5a44', fogDensity: 0.0024 };
/** The pass of Uzhok. Where shelves, ways and rock lie is decided in maps/uzhokplan.ts, the ground is made in maps/uzhok.ts, what stands there in maps/uzhokdress.ts; here it is put into the world. */
export const mountainPass: Area = {
  season: 'summer', woods: true, slate: true, year: 1944, sides: ['de', 'su'], packs: ['uzhok44', 'ratapiha44', 'rail', 'asema', 'talo', 'navetta', 'aitta', 'saegewerk', 'tsasouna', 'pirtti', 'lato', 'torppa', 'vesitorni', 'forsthaus', 'katu', 'yard', 'war', 'village', 'army', 'forts', 'wrecks', 'ruins', 'eifel4'],
  stuff: ['schiefer', 'moosbeton', 'fels', 'eifelkyltit', 'f_moss', 'f_leaves', 'f_spruce', 'f_wood', 'bruchstein', 'lime', 'sora', 'kaluste', 'koti', 'hay', 'signs3', 'd_rubble', 'w_lime', 'shingle'],
  words: [['The road', -10, -78], ['Side valley', 9, -48], ['Tunnel', 92, -20], ['Tunnel', 42, -20], ['River path', -100, 32], ['River path', 100, 32], ['Meadow', -40, 74], ['Meadow', 56, 74], ['Side tunnel', 60, 2]],
  start: { x: de.x, z: de.z, yaw: -Math.PI / 2 }, camps: { de: { ...de, yaw: -Math.PI / 2 }, su: { ...su, yaw: Math.PI / 2 } }, air: OCTOBER, edge: [...EDGE], rim: [...EDGE], decks, tanks: [],
  field: () => uzhok().land.field(), water: (x, z) => { const { land } = uzhok(); return land.tide![land.index(x, z)]; }, flow, trees: () => [], plants,
  war: { flags: FLAGS, bend: 2.2, rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [75, 100], every: [50, 75], gather: 22, last: 55 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? uzhok().land.height(x, z), z })) })), roads: () => [] },
  build(g) { const m = uzhok(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(de.x - 4, de.z - 6, 'de', 'German camp'); g.flag(su.x + 4, su.z - 6, 'su', 'Soviet camp'); },
};
