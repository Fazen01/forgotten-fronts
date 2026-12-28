import { masts } from './masts';
import { BASES, EDGE, FLAGS, HULKS, inHouse, shanghai } from '../maps/shanghai';
import { decks } from '../maps/shanghaidecks';
import { plants } from '../maps/shanghaiwoods';
import { NEON_DUSK } from '../render/Atmosphere';
import type { Approach } from '../battle/War';
import type { Area } from './areas';
const { cn, jp } = BASES;
/** Good ways to attack: without them everybody would run down the neon street, and nobody would use the lanes, the back yards and the quay. */
const approaches = (): Approach[] => {
  const { town } = shanghai(), g = (x: number, z: number, y = town.hf.height(x, z)) => ({ x, y, z }), l: Approach[] = [], add = (to: string, want: number, ...way: Approach['way'][number][]) => l.push({ to, want, way });
  /* the lanes: by the neon street, from the avenue into the second and the third lane, from the cross street, from the back street */
  add('lanes', 1.1, g(-79.9, -28), g(-79.9, -42)); add('lanes', 1.2, g(-24, -62.4), g(-40, -62.4), g(-66, -62.4)); add('lanes', 1.2, g(-24, -93.6), g(-42, -93.6), g(-76, -93.6), g(-79.9, -80)); add('lanes', 1.2, g(-121, -93.6), g(-108, -93.6), g(-84, -93.6), g(-79.9, -80)); add('lanes', 1.2, g(-121, -62.4), g(-108, -62.4), g(-92, -62.4)); add('lanes', 1.1, g(-79.9, -128), g(-79.9, -112), g(-79.9, -90));
  /* the cinema: front doors, through the shops, over the park to the stage door, from both cross streets into the park */
  add('cinema', 1.1, g(40, -18), g(56, -21)); add('cinema', 1.1, g(84, -18), g(64, -21)); add('cinema', 1.2, g(-24, -92), g(-4, -92), g(40, -76), g(60, -60)); add('cinema', 1.2, g(118, -81), g(104, -81), g(76, -74), g(60, -60)); add('cinema', 1, g(74.4, -18), g(74.4, -34), g(72, -58));
  /* the warehouse: from the small street, over the yard, from the quay, from the avenue */
  add('store', 1.1, g(-24, 34), g(-8, 34), g(10, 42)); add('store', 1.2, g(90, 34), g(56, 34), g(50, 44)); add('store', 1.2, g(-24, 90), g(4, 88), g(8, 80)); add('store', 1.2, g(110, 92), g(60, 88), g(44, 78)); add('store', 1.1, g(-24, 66.3), g(-8, 66.3), g(1, 82), g(8, 80));
  /* the garden: from neon street, by both ends of the bridges, from the quay */
  add('garden', 1.1, g(-24, 34), g(-90, 34), g(-121, 34), g(-140, 34)); add('garden', 1.2, g(-121, 88), g(-168, 88), g(-172, 70)); add('garden', 1.1, g(-236, 0), g(-236, 34), g(-200, 34)); add('garden', 1.2, g(-170, -42), g(-170, -14), g(-186, 6));
  /* the depot: from the front, by the yard behind it, from neon street, from the quay */
  add('depot', 1.1, g(118, 26), g(136, 28)); add('depot', 1.2, g(118, 88), g(150, 88), g(156, 60), g(140, 36)); add('depot', 1.1, g(180, -18), g(176, 6), g(140, 20)); add('depot', 1.2, g(240, 20), g(214, 30), g(198, 34)); return l;
};
/** The streets, for those who only want to get on. */
const roads = () => [[[-240, -42], [-24, -42]], [[-24, -18], [240, -18]], [[-121, 28], [-24, 34], [118, 36]], [[-240, 91], [240, 91]], [[-240, -128], [240, -128]], [[-24, -128], [-24, 91]], [[-121, -128], [-121, 91]], [[118, -128], [118, 91]]].map((l) => l.map(([x, z]) => ({ x, z })));
/** Houses that hide what is behind them: half width (a hand further than the wall, so that a row has no gaps), half depth, height. */
const LANE = [6.85, 3.7, 8.1, 1.8] as const;
const blind = { su_a: [9.95, 5.6, 10.2], su_b: [10.95, 5.6, 14.9], su_c: [10.45, 5.6, 18.2], su_d: [11.95, 5.6, 10], su_e: [9.45, 5.6, 14.6], sk_laake: [9.9, 5.6, 11.7], sk_silkki: [10.4, 5.6, 11.6], sk_ravintola: [11.4, 5.6, 11.8], sk_kuva: [6.1, 5.6, 10.6], sk_kirja: [9.9, 5.6, 11.6], sk_tee: [6.85, 5.6, 7.6], lo_iso: LANE, lo_iso2: LANE, lo_pari: LANE, lo_pari2: LANE, sh_teatteri: [22.2, 14.8, 9.3], sh_hotelli: [22, 12.8, 25.5], sh_varikko: [26, 14.2, 7.1], sh_varasto: [29.2, 11.8, 23.4], sh_tehdas: [27.2, 14.8, 4.9] } as const;
/** Shanghai at the blue hour. What stands where is decided in maps/shanghai.ts and its helpers; here it is put into the world. */
export const neon: Area = {
  season: 'summer', city: true, year: 1942, sides: ['cn', 'jp'], words: [['Neon Street', -176, -42], ['Neon Street', 182, -18], ['Avenue', -24, -98], ['Orient Hotel', -4, -38], ['Old temple', -76, -4], ['Evening market', -74, 32], ['Bamboo yard', -80, 64], ['Park', 54, -104], ['Cotton mill', 184, -78], ['Burnt quarter', -182, -92], ['Rice Quay', 120, 95]],
  packs: ['salko', 'forts', 'village', 'army', 'war', 'wrecks', 'yard', 'katu', 'satama', 'tang', 'xiang', 'dian', 'menlou', 'yuemen', 'ting', 'qiang_a', 'qiang_b', 'qiang_c', 'hanpiha', 'teltta_jp', 'shtalot', 'shtalot2', 'shkujat', 'shvalot', 'shvarasto', 'shteatteri', 'shhotelli', 'shvarikko', 'shteetarha', 'shranta', 'shkama', 'shtori'],
  stuff: ['sh_neon', 'sh_signs', 'sh_panes', 'sh_far', 'sh_far2', 'tongwa', 'wallbrick', 'wallstone', 'oldpaint', 'punos', 'j_bamboo', 'hankyltit', 'paving', 'limewash', 'signs3', 'ballast', 'canvas', 'lehti', 'fels', 'mud', 'loess', 'hay', 'bark_birch', 'shingle', 'kyltit'],
  start: { x: cn.x, z: cn.z, yaw: cn.yaw }, camps: { cn: { ...cn }, jp: { ...jp } }, air: NEON_DUSK, edge: EDGE, hulks: HULKS, tanks: [], town: () => shanghai().town, trees: () => [], plants, flora: 'hills', decks, blind,
  lamps: () => ({ list: shanghai().lamps, house: inHouse }),
  war: { flags: FLAGS, rules: { tickets: 180, limit: 28 * 60 }, assaults: { first: [80, 110], every: [45, 70], gather: 22, last: 60 }, approaches, roads },
  build(g) { const m = shanghai(); for (const t of m.things) g.place(t.n, t.x, t.z, t.yaw, t.y, t.pitch, t.roll); masts(g, FLAGS, { garden: [0, 0.6, true], lanes: [1.6, -1.6], store: [1.6, -1.2, true], depot: [1.6, -0.8] }); g.flag(cn.x + 7, cn.z - 8, 'cn', 'Chinese camp'); g.flag(jp.x - 7, jp.z + 8, 'jp', 'Japanese camp'); },
};
