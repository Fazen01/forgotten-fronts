import type { Land, Things } from './Land';
import { roadX } from './bocageplan';
/** Everything that was built or left behind in the hedge country. */
const H = Math.PI / 2, N = Math.PI, E = Math.PI / 2, W = -Math.PI / 2;
/** Houses: name, x, z, where the front looks, size of the level spot. */
export const HOUSES: [string, number, number, number, number][] = [
  /* farm: home, cow house, barn to walk through, cart shed */ ['haus_a', -110, -64, 0, 7.5], ['haus_b', -94, -62.5, 0, 7.5], ['scheune', -126.5, -47, E, 7.5], ['lato', -91.2, -40.4, W, 4.5],
  /* crossroads: inn, smithy, small house, burnt house */ ['gasthaus', 25, -3.5, -2.3, 10], ['forsthaus', -25, -6, 0.9, 6], ['haus_b', -26.5, 23.5, 2.2, 7.5], ['ruin_farm', 24.5, 28, -2.4, 5.5],
  /* church hill */ ['kirche', 106, -85, 0, 12], ['forsthaus', 77, -66, -1.9, 6],
  /* mill */ ['muehle', -78, 97.5, W, 8], ['scheune', -104, 87, 2.5, 7.5],
  /* cider orchard */ ['scheune', 106, 69.5, 0, 7.5], ['lato', 81, 96, 0.4, 4.5],
  /* barns in the fields */ ['lato', -145, -96, 0.6, 4.5], ['lato', 152, 28, -0.7, 4.5], ['ruin_barn', 150, -60, 0.3, 5.5],
];
/** Level spots under houses, before anything is put down. */
export function pads(land: Land) { for (const [n, x, z, , r] of HOUSES) land.pad(x, z, r, n === 'muehle' ? 0.35 : 0, 0.55); }
type Row = [string, number, number, number, number, number, ((x: number, z: number) => boolean)?];
export function dress(t: Things, land: Land) {
  const put = (n: string, l: (readonly number[])[]) => t.put(n, l), at = (n: string, x: number, z: number, yaw = 0, y?: number) => t.add(n, x, z, yaw, y === undefined ? {} : { y }), g = (x: number, z: number) => land.height(x, z);
  for (const [n, x, z, yaw] of HOUSES) at(n, x, z, yaw);
  const row = ([n, x0, z0, x1, z1, step, skip]: Row) => t.row(n, [[x0, z0], [x1, z1]], step, { skip });
  /* the walls of the farm: a gate in the south, a breach in the east, a small door in the north */
  row(['pihamuuri', -130, -33, -111.4, -33, 4]); row(['pihamuuri', -104.6, -33, -86, -33, 4]); at('pihaportti', -108, -33, 0); at('pihamuuri2', -110.8, -33); at('pihamuuri2', -105.2, -33);
  row(['pihamuuri', -86, -34.6, -86, -58, 4, (_x, z) => z > -50 && z < -46]); row(['pihamuuri', -130, -40, -130, -34.4, 4]); row(['pihamuuri', -128.4, -60, -116.6, -60, 4, (x) => x > -124.4 && x < -120.4]);
  put('raunio_b', [[-87.4, -49.2, 0.3]]); put('raunio_a', [[-84.6, -49.6, 0.8]]); put('lanta', [[-116, -40, 0.3]]); put('heinakuorma', [[-101, -46, 1.1]]); put('vinttikaivo', [[-99.4, -56, 0.2]]); put('trough', [[-112, -57.6, 0]]); put('sandbags', [[-104.8, -38.4, 0.1], [-111, -38.6, -0.2], [-92, -52, 1.4]]); put('aes', [[-119, -54, 0.6]]); put('woodpile', [[-121, -36, 0]]); put('pyykit', [[-108, -74.6, 0.1]]); put('kasvimaa', [[-104, -76, 0.1], [-104, -73.6, 0.1], [-98, -76.4, 0.1]]);
  /* garden east of the farm */ put('kasvimaa', [[-76, -30, 0.1], [-70, -30, 0.1], [-76, -26.6, 0.1], [-70, -26.6, 0.1]]); put('haystack', [[-64, -48, 0.2], [-76, -52, 1], [-60, -16, 0.6], [-74, -12, 0.2]]); put('mehilaiset', [[-56, -40, W]]); put('woodpile', [[-66, -38, 0.5]]); put('trough', [[-79, -40, 1.4]]);
  /* crossroads: the stone cross, barricades, sandbags that look along the road */ at('wegkreuz', -1.5, -3.5, 0.3); put('sandbags', [[6.4, 17.4, 0.4], [-6.6, 2.6, 0.5], [13.6, 2, -0.6], [-13, 17.4, 0.9], [-4.6, 24.6, 0.5], [6.8, -9.8, 0.5]]); put('cart', [[-9.8, 6.2, 0.6]]); put('barrikadi', [[roadX(30) + 2.4, 30, 0.49]]); put('roadblock', [[roadX(-14) - 1.5, -14, 0.49]]); put('hylsyt', [[5.6, 15.8, 0.4]]); put('drums', [[17, 7.4, 0.3]]); /* a column that was hit on the square */ put('truck_shot', [[8.6, -1.6, 0.85]]); put('truck_tipped', [[-8.2, 13.6, 0.2]]); put('trough', [[0.5, 0.6, 0.1]]); put('woodpile', [[12.4, 12.6, 1.2]]); 
  /* low walls of the gardens round the square */ row(['stonewall', -17.6, -13.4, -14.2, -4.6, 4]); row(['stonewall', -17, 17.6, -14.4, 28, 4]); row(['stonewall', 14.6, 20.6, 13.4, 33, 4]);  put('stonewall', [[27, 13.2, 0.15]]);
  /* the glider field */ at('waco', -13, -108, 0.45); at('waco_wing', 9, -97.5, -0.5); at('waco_tail', -30, -95.5, 0.7); put('haystack', [[-40, -110, 0.3], [-30, -78, 0.9], [22, -104, 0.2], [34, -124, 1.1], [-18, -134, 0.5], [14, -76, 0.8]]); put('crate_supply', [[-20.5, -101.6, 0.4], [2, -94.6, 1.1], [-3, -111.6, 0.9]]); put('sandbags', [[-14, -94.4, 0.5], [5, -110, -0.4], [1, -91, 0.1]]);
  /* signposts where lanes meet, and the board of the inn */ for (const [n, x, z] of [['a', -70.5, 6.5], ['b', -24, -57], ['c', 4.5, 2.5], ['d', 92, 4], ['e', -79, 73], ['f', 14, 69], ['g', 101, -39]] as const) at('pfahl_' + n, x, z); at('cafeschild', 15.6, 6.8, -1.9);
  /* church: yard wall with a gate in the south, a way in at the east, a gap in the west */
  row(['stonewall', 86, -62, 102, -57, 4]); row(['stonewall', 106, -57, 124, -61, 4]); row(['stonewall', 126, -63, 129, -78, 4]); row(['stonewall', 129, -83, 126, -98, 4]); row(['stonewall', 84, -65, 83, -76, 4]); row(['stonewall', 83, -82, 87, -97, 4]); row(['stonewall', 90, -99, 122, -100, 4, (x) => x > 104 && x < 109]);
  for (let i = 0; i < 26; i++) { const x = 90 + (i % 9) * 4 + (i % 2) * 0.4, z = -75 + Math.floor(i / 9) * 4.6; if (Math.abs(x - 106.5) < 3 || Math.hypot(x - 108, z + 71) < 1.2) continue; at(['grave_stone', 'grave_iron', 'grave_stone', 'grave_wood'][(i * 7) % 4], x, z, ((i * 37) % 10) / 40 - 0.12); }
  put('sandbags', [[97, -62.6, 0.3], [116, -62.4, -0.2], [124.6, -80.6, 1.5], [88, -79, 1.6]]);
  /* mill: the footbridge at the weir, the wash house, sacks */ at('puusilta', -96, 108.6, H, g(-96, 101) + 0.05); at('katos', -103, 101.4, H); put('kivet', [[-71, 107, 0.4]]); put('sandbags', [[-88.6, 84.6, 0.1], [-96.6, 94.4, 1.3], [-70, 88, 0.3]]); put('heinakuorma', [[-93, 88, 0.4]]); put('woodpile', [[-87, 100, 0.1]]);
  /* dug-in field */ at('unterstand', 13, 97, W); put('nest', [[-6.4, 84.4, -2.5], [29.6, 76, 2.5], [28.4, 113.6, 0.7], [-6.8, 111.6, -0.8]]); put('sandbags', [[4.6, 100, 1.3], [8, 91.4, 0.3], [18, 104, 0.2]]); put('crate_ammo_fi', [[17.4, 92, 0.3]]); put('kisten_de', [[7, 104.6, 0.8]]);
  /* orchard: the stone press, barrels, a gun that points at the gate */ at('oljymylly', 97, 79, 0.4); put('tynnyri', [[93, 72.6], [93.8, 72.2], [94.4, 73], [115.6, 73.8], [116.2, 73.2]]); put('karry', [[90, 76.4, 0.8]]); put('sandbags', [[103, 80.4, 1.4], [92, 84.4, 0.4], [100, 88, 0.1]]); put('pak40', [[86, 65, 2.8]]);
  /* things to lie behind in the fields */ put('haystack', [[-130, -122, 0.4], [-150, -118, 0.8], [-118, -108, 0.2], [-160, -100, 1], [-114, 12, 0.3], [-120, 34, 0.9], [-98, 28, 0.4], [116, -122, 0.6], [98, -134, 0.3], [128, -20, 0.8], [150, -20, 0.2], [112, -22, 0.4]]); put('trough', [[-160, 26, 0.3], [148, -96, 0.8], [84, 32, 1.2], [-36, -24, 0.4], [84, -10, 0.6], [154, 14, 0.1]]); put('logpile', [[-154, -30, 0.5], [54, 76, 1.2], [-28, 104, 0.4], [168, -72, 0.4]]); put('hayrack', [[-142, 30, 0.4], [70, 38, 0.3]]); put('cart', [[-74, -118, 0.7], [160, 88, 0.4], [46, 48, 0.3]]); put('heinakuorma', [[-84, -128, 0.9], [40, -40, 0.4], [-60, 50, 0.6], [128, 26, 1.1]]); put('sherman', [[-52, -30.5, 1.3], [16, 48.5, 1.7]]); put('panzer', [[62.5, -11, -1.4], [142, -76, -1.6]]);
  for (const [x, z] of [[-70, -100], [-92, -108], [-66, -132], [148, -118], [168, -128], [136, 96], [160, 70], [170, 96], [-140, 88], [-166, 78], [40, 92], [60, 120], [58, 66], [-24, 116]] as const) at('stapel', x, z, (x * 0.7) % 3);
  /* camps */ put('teltta_us', [[-204, -14, E], [-204, 24, E], [-204, 4, E]]); put('kuorma_us', [[-190, -20, 1.9], [-191, 34, 1.2]]); put('jeep', [[-188, 14, 1.4]]); put('kisten_us', [[-196, -8, 0.4], [-197, 16, 1.2]]); put('fieldkitchen', [[-206, 38, 0.6]]); put('maptable', [[-199, -4, 0.3]]); put('drums', [[-194, 42, 0.3]]);
  put('teltta_uk', [[206, -20, W], [206, 14, W], [206, -4, W]]); put('truck', [[192, -26, -1.7], [193, 24, -1.3]]); put('kisten_de', [[196, 8, 0.4], [197, -14, 1.2]]); put('fieldkitchen', [[207, 28, 0.6]]); put('maptable', [[199, 4, 0.3]]); put('fueldrum', [[195, -32, 0.3], [195.8, -32.4]]); void N;
}
