import type { Approach } from '../battle/War';
import { SPRING_AFTERNOON } from '../render/Atmosphere';
import { BASES, EDGE, FLAGS, NAMES, WAYS, decks, saline } from '../maps/saline';
import { plants } from '../maps/salinewoods';
import type { Area } from './areas';
const { us, de } = BASES;
/** The thorn walls of an old salt works. Where walls, gates and bridges are is decided in maps/salineplan.ts, the ground is made in maps/saline.ts, what stands there in maps/salinedress.ts; here it is put into the world. */
export const thornWalls: Area = {
  season: 'summer', hedged: true, year: 1944, sides: ['us', 'de'], packs: ['saline45', 'ratapiha44', 'rail', 'bocage44', 'haus_a', 'haus_b', 'scheune', 'forsthaus', 'kirche', 'gutshof', 'eifel4', 'forts', 'village', 'army', 'yard', 'war', 'katu', 'jeep', 'teltta_us', 'ruins', 'talsperre'],
  stuff: ['dorn', 'schiefer', 'eifelkyltit', 'normankyltit', 'lime', 'sora', 'kaluste', 'koti', 'hay', 'signs3', 'canvas', 'cobble', 'lehti', 'wallpaper', 'f_moss', 'f_spruce', 'f_leaves', 'moosbeton', 'shingle', 'clinker'],
  words: NAMES.map(([x, z, w]) => [w, x, z] as [string, number, number]),
  start: { x: us.x, z: us.z, yaw: -Math.PI / 2 }, camps: { us: { ...us, yaw: -Math.PI / 2 }, de: { ...de, yaw: Math.PI / 2 } }, air: SPRING_AFTERNOON, edge: [...EDGE], rim: [...EDGE], decks, tanks: [],
  field: () => saline().land.field(), water: (x, z) => { const { land } = saline(); return land.tide![land.index(x, z)]; }, flow: () => [0.35, 0.02], trees: () => [], plants, flora: 'bocage',
  war: { flags: FLAGS, bend: 2.4, steady: [0.9, 1.1], rules: { tickets: 200, limit: 30 * 60 }, assaults: { first: [75, 100], every: [50, 75], gather: 22, last: 55 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? saline().land.height(x, z), z })) })), roads: () => [] },
  build(g) { const m = saline(); for (const t of m.things.items) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(us.x - 4, us.z - 6, 'us', 'American camp'); g.flag(de.x + 4, de.z - 6, 'de', 'German camp'); },
};
