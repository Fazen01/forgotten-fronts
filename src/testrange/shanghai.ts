import type { Approach } from '../battle/War';
import { BLUE_HOUR } from '../render/Atmosphere';
import { BASES, EDGE, RIM, FLAGS, WAYS, decks, shanghai } from '../maps/shanghai';
import type { Area } from './areas';
const { cn, jp } = BASES;
/** The warehouse on the Suzhou Creek. What stands where is decided in maps/shanghai.ts; here it is put into the world. */
export const creek: Area = {
  season: 'summer', city: true, year: 1942, sides: ['cn', 'jp'], packs: ['cangku', 'cangku_ulko', 'suzhoutavara', 'yinhang', 'lilong_a', 'lilong_b', 'lilong_c', 'lilong_r', 'lilong_x', 'chalou', 'qiang_a', 'qiang_b', 'qiang_c', 'yuemen', 'menlou', 'ting', 'dian', 'xiang', 'hanpiha', 'katu', 'forts', 'army', 'village'], stuff: ['noki_a', 'lime', 'brick', 'ashlar', 'concrete', 'papers', 'sora', 'tin', 'planks', 'tongwa', 'hankyltit', 'oldpaint', 'marmori', 'shkyltit', 'wallbrick', 'parquet', 'd_rubble', 'loess', 'punos', 'hay', 'kaluste', 'lehti', 'signs3', 'noki_b', 'noki_c', 'noki_d', 'koti', 'j_bamboo', 'wallstone', 'paving'],
  start: { x: cn.x, z: cn.z, yaw: cn.yaw }, camps: { cn: { ...cn }, jp: { ...jp } }, air: BLUE_HOUR, skyline: 'ruins', plumes: [[330, 400, 230, 190, 1], [292, 410, 180, 150, 0.8], [18, 405, 210, 160, 0.9]], edge: EDGE, rim: RIM, words: [['Suzhou Creek', 14, 47], ['Quay', -34, 23], ['Guild Court', 47.5, -29], ['Garden', 49, 0], ['Burnt lanes', -6, -28]], tanks: [], town: () => shanghai().town, trees: () => [], decks,
  war: { flags: FLAGS, bend: 2.7, rules: { tickets: 240, limit: 25 * 60 }, assaults: { first: [75, 105], every: [60, 90], gather: 20, last: 50 }, approaches: (): Approach[] => WAYS.map(([to, want, ...p]) => ({ to, want, way: p.map(([x, z, y]) => ({ x, y: y ?? 0, z })) })), roads: () => [] },
  build(g) { const m = shanghai(); for (const t of m.things) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y); g.flag(cn.x + 4, cn.z - 5, 'cn', 'Chinese camp'); g.flag(jp.x - 4, jp.z - 4, 'jp', 'Japanese camp'); },
};
