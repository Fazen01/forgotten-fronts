import type { Approach } from '../battle/War';
import { SPRING_AFTERNOON } from '../render/Atmosphere';
import { BASES, EDGE, FLAGS, bocage, decks, WAYS } from '../maps/bocage';
import { plants } from '../maps/bocagewoods';
import type { Area } from './areas';
const { us, de } = BASES;
/** Hedge country in Normandy. What stands where is decided in maps/bocageplan.ts (banks, lanes, doors) and maps/bocagedress.ts (houses and things); here it is put into the world. */
export const hedgeland: Area = {
  season: 'summer', hedged: true, year: 1944, sides: ['us', 'de'], packs: ['bocage44', 'haus_a', 'haus_b', 'scheune', 'forsthaus', 'kirche', 'muehle', 'talsperre', 'eifel4', 'unterstand', 'forts', 'village', 'army', 'yard', 'war', 'ruins', 'katu', 'raunio', 'pihamuuri', 'pihamuuri2', 'pihaportti', 'puusilta', 'wadipiha', 'wadileiri', 'lato', 'wrecks', 'jeep', 'sherman', 'panzer', 'teltta_us', 'kuorma_us'], stuff: ['schiefer', 'eifelkyltit', 'normankyltit', 'lime', 'sora', 'kaluste', 'koti', 'hay', 'signs3', 'canvas', 'telo', 'kone', 'cobble', 'ashlar', 'lehti', 'wallpaper', 'kyltit', 'f_moss', 'f_spruce', 'f_leaves', 'moosbeton', 'romanstone', 'adobe', 'palmwood', 'saarikyltit'],
  words: [['North lane', -118, -91], ['Middle lane', -150, 3], ['South lane', 45, 62], ['The straight road', -38, 72], ['Mill brook', 60, 132], ['Hollow path', 72, -96]],
  start: { x: us.x, z: us.z, yaw: -Math.PI / 2 }, camps: { us: { ...us, yaw: -Math.PI / 2 }, de: { ...de, yaw: Math.PI / 2 } }, air: SPRING_AFTERNOON, edge: [...EDGE], rim: [...EDGE], decks, tanks: [],
  field: () => bocage().land.field(), water: (x, z) => { const { land } = bocage(); return land.tide![land.index(x, z)]; }, flow: () => [0.12, 0.02], trees: () => [], plants, flora: 'bocage',
  war: { flags: FLAGS, bend: 2.2, rules: { tickets: 200, limit: 30 * 60 }, steady: [0.9, 1.1], assaults: { first: [75, 100], every: [50, 75], gather: 22, last: 55 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? bocage().land.height(x, z), z })) })), roads: () => [] },
  build(g) { const m = bocage(); for (const t of m.things.items) { const s = g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); if (s && t.hurt) g.broken.wreck(s, { x: 0, z: 5 }); } g.scatter.add(m.things.stones); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name); g.flag(us.x - 4, us.z - 6, 'us', 'American camp'); g.flag(de.x + 4, de.z - 6, 'de', 'German camp'); },
};
