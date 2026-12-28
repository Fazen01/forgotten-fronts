import { BASES, EDGE, FLAGS, HULKS, inHouse, shanghai } from '../maps/shanghai';
import { decks } from '../maps/shanghaidecks';
import { plants } from '../maps/shanghaiwoods';
import { BLUE_HOUR } from '../render/Atmosphere';
import type { Area } from './areas';
const { cn, jp } = BASES;
/** Shanghai at the blue hour. What stands where is decided in maps/shanghai.ts and its helpers; here it is put into the world. */
export const neon: Area = {
  season: 'summer', city: true, year: 1942, sides: ['cn', 'jp'],
  packs: ['forts', 'village', 'army', 'war', 'wrecks', 'yard', 'katu', 'satama', 'tang', 'xiang', 'dian', 'menlou', 'yuemen', 'ting', 'qiang_a', 'qiang_b', 'qiang_c', 'hanpiha', 'teltta_jp', 'shtalot', 'shtalot2', 'shkujat', 'shvalot', 'shvarasto', 'shteatteri', 'shhotelli', 'shvarikko', 'shteetarha', 'shranta', 'shkama'],
  stuff: ['sh_neon', 'sh_signs', 'sh_panes', 'sh_far', 'sh_far2', 'tongwa', 'wallbrick', 'wallstone', 'oldpaint', 'punos', 'j_bamboo', 'hankyltit', 'paving', 'limewash', 'signs3', 'ballast', 'canvas', 'lehti', 'fels', 'mud', 'loess', 'hay', 'bark_birch', 'shingle', 'kyltit'],
  start: { x: cn.x, z: cn.z, yaw: cn.yaw }, camps: { cn: { ...cn }, jp: { ...jp } }, air: BLUE_HOUR, edge: EDGE, hulks: HULKS, tanks: [], town: () => shanghai().town, trees: () => [], plants, flora: 'hills', decks,
  lamps: () => ({ list: shanghai().lamps, house: inHouse }),
  war: { flags: FLAGS, rules: { tickets: 180, limit: 28 * 60 }, roads: () => [] },
  build(g) { const m = shanghai(); for (const t of m.things) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); for (const f of FLAGS) g.flag(f.x, f.z, f.side, f.name, f.y); g.flag(cn.x + 7, cn.z - 8, 'cn', 'Chinese camp'); g.flag(jp.x - 7, jp.z + 8, 'jp', 'Japanese camp'); },
};
