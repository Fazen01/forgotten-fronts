/** The plan of the railway depot of Daugavpils, July 1944: a fan. All lanes between the rows of engines and wagons run to one turntable. Whoever goes round it chooses how close: near it the way is short and everybody sees it, far out it is long and hidden. An armoured train on the middle track is the wall between the two halves. x = east, z = south. Angles are degrees from the north, clockwise; distances are metres from the middle of the turntable. No imports from the game here, so that tools can read it too. */
export type XZ = [number, number];
export const EDGE = [-204, -146, 204, 130] as const;
/** Middle of the turntable. */ export const HUB = { x: 0, z: 58 } as const;
export const polar = (a: number, r: number): XZ => [HUB.x + r * Math.sin((a * Math.PI) / 180), HUB.z - r * Math.cos((a * Math.PI) / 180)];
/** Where a spot lies as seen from the turntable: angle and distance. */ export const toPolar = (x: number, z: number): XZ => [(Math.atan2(x - HUB.x, HUB.z - z) * 180) / Math.PI, Math.hypot(x - HUB.x, z - HUB.z)];
/** Turned so that a wagon stands along its track, its front away from the turntable. */ export const along = (a: number) => ((90 - a) * Math.PI) / 180;
export interface Spoke { /** Direction. */ a: number; /** The track ends here. */ to: number; /** What stands on it: model, how far out, turned round. */ row: readonly (readonly [string, number, boolean?])[] }
/** The open tracks of the fan and what stands on them. Between the wagons there are doors, never two at the same distance side by side. */
export const SPOKES: Spoke[] = [
  { a: -86, to: 82, row: [['rp_auki_h', 33], ['rp_tavara', 50.5], ['rp_tavara_h', 59.5], ['rp_avo', 75.5]] },
  { a: -70, to: 82, row: [['rp_palo', 35], ['rp_veturi', 52, true], ['rp_tavara_h', 61.5], ['rp_tavara', 76.5]] },
  { a: -55, to: 76, row: [['rp_tavara', 33], ['rp_auki', 42], ['sailiovaunu', 58.5], ['rp_avo', 67.5]] },
  { a: -41, to: 100, row: [['rp_veturi', 36], ['rp_tenderi', 43.2], ['rp_lava', 59], ['rp_tavara_h', 68.5], ['rp_tavara', 85], ['rp_avo', 94]] },
  { a: -27, to: 110, row: [['rp_tavara_h', 33], ['rp_avo', 50.5], ['rp_tavara', 59.5], ['rp_auki_h', 86], ['rp_palo', 95], ['rp_tavara', 104]] },
  { a: -13, to: 124, row: [['rp_veturi', 32], ['rp_tenderi', 39.2], ['rp_tavara', 53.5], ['rp_auki', 62.3], ['sailiovaunu', 80], ['rp_lava', 89.3], ['rp_avo', 118]] },
  { a: 12, to: 124, row: [['rp_tavara_h', 33], ['rp_avo', 49.5], ['rp_auki', 58.5], ['rp_veturi', 78, true], ['rp_tenderi', 85.2], ['rp_palo', 118]] },
  { a: 25, to: 111, row: [['rp_veturi', 35, true], ['rp_tavara', 51.5], ['rp_lava', 61], ['sailiovaunu_b', 83.5], ['rp_tavara_h', 92.6], ['rp_auki', 106]] },
  { a: 40, to: 100, row: [['rp_tavara_h', 33], ['rp_palo', 42], ['rp_auki_h', 59.5], ['rp_avo', 68.5], ['rp_tavara_h', 85], ['rp_lava', 94.5]] },
  { a: 54, to: 82, row: [['rp_avo', 33], ['rp_tavara', 49.5], ['rp_veturi', 58.8], ['rp_auki', 76]] },
  { a: 69, to: 76, row: [['rp_lava', 34], ['rp_tavara_h', 43.5], ['rp_tavara', 59.5], ['sailiovaunu', 69]] },
  { a: 85, to: 82, row: [['rp_tavara', 34], ['rp_avo', 50.5], ['rp_auki_h', 59.5], ['rp_tavara', 75.5]] },
];
/** The armoured train on the track that points north. Its first car looks at the turntable. Height of the middle of each part: z. The flag stands in the gap where two cars were uncoupled. */
export const TRAIN: readonly (readonly [string, number, boolean?])[] = [['rp_juna_vaunu', 0, true], ['rp_juna_tykki', -11.4, true], ['rp_juna_mies', -23.8], ['rp_juna_mies', -40.2], ['rp_juna_veturi', -52.6], ['rp_juna_tykki', -65.4]];
/** Pit of the turntable: radius and depth; the bridge over it stands in this direction. */ export const PIT = { r: 10.4, deep: 1.1, a: 38 } as const;
/** The round shed behind the turntable: nine bays between two directions, from r1 to r2. */ export const SHED = { from: 100, to: 260, n: 9, r1: 27, r2: 50, bays: ['rp_talli_a', 'rp_talli_e', 'rp_talli_d', 'rp_talli_b', 'rp_talli_c', 'rp_talli_e', 'rp_talli_d', 'rp_talli_b', 'rp_talli_a'], walls: [100, 100 + 160 / 3, 100 + 320 / 3, 260] } as const;
/** The old ash tunnel under the armoured train: its line, its ends inside, where the ramps come up, and the two holes in its roof. */ export const TUNNEL = { z: -9.125, x0: -21, x1: 19, ramp: 9, floor: -2.7, hole: -6 } as const;
/** The iron footbridge over the engine of the train. */ export const BRIDGE = { x: 0, z: -53, y: 6 } as const;
/** The two tracks of the main line north of the fan. */ export const main1 = (x: number) => -80 + 20 * (x / 220) ** 2, main2 = (x: number) => main1(x) - 4.8;
/** The street of the town, north of station and goods sheds. */ export const street = (x: number) => -122 + 6 * (x / 200) ** 2;
/** The wagon works: a long shed whose gate looks at the turntable. */ export const WORKS = { a: 62, r: 112, half: 17, wide: 7.5 } as const;
/** Heaps of coal round the coal stage: x, z, half length, half width, height, turn. */ export const HEAPS: readonly (readonly [number, number, number, number, number, number])[] = [[-104, 24, 11, 6.5, 3.4, 0.5], [-84, -8, 9, 6, 2.9, -0.3], [-112, -10, 8, 6, 3.0, 0.9], [-82, 24, 6.5, 4.6, 2.2, 1.1], [-122, 30, 7, 5, 2.4, -0.4]];
export interface Flag { id: string; name: string; x: number; z: number; side: 'none' | 'de' | 'su' }
const works = polar(WORKS.a, WORKS.r);
export const FLAGS: Flag[] = [
  { id: 'station', name: 'The Station', x: -65, z: -91.5, side: 'none' }, { id: 'coal', name: 'The Coal Stage', x: -94, z: 9, side: 'de' }, { id: 'train', name: 'The Armoured Train', x: 3.6, z: -32, side: 'none' },
  { id: 'hub', name: 'The Turntable', x: 2.4, z: HUB.z + 28.5, side: 'none' }, { id: 'goods', name: 'The Goods Sheds', x: 71, z: -101, side: 'none' }, { id: 'works', name: 'The Wagon Works', x: works[0], z: works[1], side: 'su' },
];
export const BASES = { de: { x: -192, z: 26 }, su: { x: 190, z: 26 } } as const;
const P = polar;
/** Good ways to a flag: which one, how much they like it, and the stops on it. */
export const WAYS: readonly (readonly [string, number, ...(readonly [number, number, number?])[]])[] = [
  /* turntable: down the lanes of the fan, through the shed, round its back */ ['hub', 1, P(-78, 90), P(-78, 55), P(-76, 24)], ['hub', 1, P(-48, 85), P(-48, 50), P(-46, 22)], ['hub', 0.8, P(-20, 80), P(-21, 54), P(-18, 22)], ['hub', 1.3, P(-104, 66), P(-109, 44), P(-135, 38), P(-148, 29)], ['hub', 1.3, P(-122, 57), P(-144.4, 57), P(-144.4, 42), P(-166, 25)],
  ['hub', 1, P(77, 90), P(77, 55), P(76, 24)], ['hub', 1, P(47, 85), P(47, 50), P(46, 22)], ['hub', 0.8, P(18, 80), P(18, 45), P(18, 22)], ['hub', 1.3, P(104, 66), P(109, 44), P(135, 38), P(148, 29)], ['hub', 1.3, P(122, 57), P(144.4, 57), P(144.4, 42), P(166, 25)], ['hub', 1.3, [-150, 74], [-104, 88], [-70, 102], P(206, 58), P(182, 58), P(181, 40)], ['hub', 1.3, [150, 74], [104, 88], [70, 102], P(154, 58), P(178, 58), P(179, 40)],
  /* armoured train: across the lanes, over the footbridge, through the tunnel, round its head and its tail */ ['train', 1, P(-48, 74), P(-34, 72), P(-20, 84)], ['train', 1, P(48, 74), P(33, 72), P(18, 92)], ['train', 1, [-24, -44], [-20, -53, 6], [20, -53, 6], [24, -44], [10, -34]], ['train', 1, [24, -44], [20, -53, 6], [-20, -53, 6], [-24, -44], [-10, -34]], ['train', 1, [-31.6, -9], [-20, -9.1, -2.7], [18, -9.1, -2.7], [29.2, -9], [14, -26]], ['train', 1, [29.2, -9], [18, -9.1, -2.7], [-20, -9.1, -2.7], [-31.6, -9], [-14, -26]], ['train', 0.8, P(-10, 40), P(10, 48), P(6, 80)], ['train', 0.8, P(10, 40), P(-10, 48), P(-6, 80)], ['train', 0.8, [-30, -73], [-8, -60]], ['train', 0.8, [30, -73], [8, -60]],
  /* station: from the street, along the platform, through the wagons on the main line */ ['station', 1, [-150, -100], [-120, -118], [-90, -112], [-62, -106]], ['station', 1, [-150, -72], [-110, -87], [-80, -86]], ['station', 1, P(-40, 118), [-66, -80]], ['station', 1, P(-20, 124), [-44, -84]], ['station', 1, [10, -118], [-36, -112], [-56, -100]], ['station', 0.8, [16, -92], [-24, -92], [-46, -92]], ['station', 1, [24, -44], [20, -53, 6], [-20, -53, 6], [-24, -44], [-40, -66], [-47, -88]],
  /* goods sheds: the street, the court, through a shed, along the platform */ ['goods', 1, [150, -98], [122, -116], [96, -110]], ['goods', 1, [150, -70], [118, -86], [86, -99]], ['goods', 1, P(40, 118), [73, -84], [73, -95]], ['goods', 1, P(20, 124), [70, -84], [70, -96]], ['goods', 1, [-10, -118], [34, -112], [56, -106]], ['goods', 0.8, [-16, -92], [24, -92], [48, -101]], ['goods', 1, [-24, -44], [-20, -53, 6], [20, -53, 6], [24, -44], [40, -64], [58, -84]],
  /* coal stage: between the heaps, down the lanes, along the garden side */ ['coal', 1, P(-78, 45), P(-78, 82)], ['coal', 1, P(-48, 50), P(-50, 86)], ['coal', 1, [-140, -40], [-116, -30], [-99, -10]], ['coal', 1, [-150, 60], [-126, 48], [-110, 34]], ['coal', 0.8, P(-104, 60), P(-88, 92), [-94, 22]], ['coal', 1, [-60, -57], [-76, -30]], ['coal', 1.2, [29.2, -9], [18, -9.1, -2.7], [-20, -9.1, -2.7], [-31.6, -9], P(-48, 78)],
  /* wagon works: both gates, the side doors, the stairs of the gallery */ ['works', 1, P(77, 45), P(66, 86)], ['works', 1, P(47, 50), P(56, 88)], ['works', 1, [140, -42], [128, -20], P(62, 134)], ['works', 1, [150, 60], [128, 34], P(70, 118)], ['works', 0.8, P(104, 60), P(80, 92), P(70, 108)], ['works', 1, [60, -55], [82, -26], P(56, 112)], ['works', 1.2, [-31.6, -9], [-20, -9.1, -2.7], [18, -9.1, -2.7], [29.2, -9], P(47, 78)],
];
export const NAMES: readonly (readonly [number, number, string])[] = [[...P(-78, 62), 'ash lane'], [...P(-48, 62), 'coal lane'], [...P(-34, 84), 'oil lane'], [...P(-20, 66), 'long lane'], [...P(18, 66), 'dead engines'], [...P(33, 84), 'wheel lane'], [...P(47, 62), 'plank lane'], [...P(77, 62), 'scrap lane'], [-130, -118, 'station street'], [132, -112, 'cart road'], [0, 116, 'back alley'], [-150, 86, 'gardens'], [150, 86, 'gardens']] as [number, number, string][];
/** Goods trains on the two tracks of the main line: model, x, which track (1 south, 2 north, next to the platform). */ export const MAIN: readonly (readonly [string, number, 1 | 2])[] = [
  ['rp_tavara', -132, 1], ['rp_auki', -122.6, 1], ['rp_avo', -106, 1], ['rp_tavara_h', -97, 1], ['rp_lava', -87.8, 1], ['rp_tavara', -71, 1], ['rp_palo', -62, 1], ['rp_auki_h', -45, 1], ['rp_tavara', -36, 1], ['rp_avo', -19, 1], ['rp_lava', -10, 1], ['rp_tavara_h', 8, 1], ['rp_auki', 17, 1], ['rp_tavara', 33, 1], ['rp_palo', 42, 1], ['sailiovaunu_c', 58, 1], ['rp_avo', 67.4, 1], ['rp_lava', 84, 1], ['rp_auki_h', 93, 1], ['rp_tavara', 110, 1], ['rp_tavara_h', 119, 1], ['rp_avo', 135, 1],
  ['rp_tavara_h', -116, 2], ['rp_auki', -52, 2], ['rp_tavara', -26, 2], ['rp_auki_h', 0, 2], ['rp_auki', 53, 2], ['rp_tavara', 62, 2], ['rp_auki_h', 99, 2], ['rp_palo', 126, 2]];
/** Two sidings on the open ground outside the fan, so that nobody looks across all of it: from, to, and the wagons by their distance from the first end. */ export const SIDINGS: readonly { from: XZ; to: XZ; row: readonly (readonly [string, number])[] }[] = [
  { from: [-150, -48], to: [-52, -66], row: [['rp_tavara', 8], ['rp_avo', 17], ['rp_tavara_h', 34.5], ['rp_auki', 43.6], ['rp_tavara', 61], ['rp_palo', 70], ['rp_tavara_h', 84], ['rp_avo', 93]] },
  { from: [56, -62], to: [148, -52], row: [['rp_auki_h', 8], ['rp_tavara', 17], ['rp_avo', 35], ['rp_tavara_h', 44], ['rp_tavara', 62], ['sailiovaunu_c', 71.4], ['rp_tavara_h', 86]] },
];
/** Buildings: model, x, z, turn, half size of the ground they need. */ export const HOUSES: readonly (readonly [string, number, number, number, number])[] = [
  ['asema', -84, main2(-84) - 11.9, 0.07, 14], ['makasiini', 48, main2(48) - 8.6, -0.04, 8.5], ['makasiini', 98, main2(98) - 8.8, -0.08, 8.5], ['lato', 64, -116.5, Math.PI, 4], ['rp_halli', works[0], works[1], along(WORKS.a), 18], ['rp_hiililava', -94, 3, 0.25, 9],
  ['vesitorni', -118, -43, 0, 4], ['piippu', 128, -40, 0, 4], ['puutalo', -132, -135, 0, 8], ['haus_a', -98, -137, 0, 6], ['koulu', -52, -137, 0, 11], ['raunio', -16, -135, 0, 8], ['haus_a', 14, -136, 0, 6], ['puutalo', 104, -137, 0, 8], ['haus_a', 138, -134, 0.1, 6],
  ['puutalo', -128, 98, Math.PI + 0.5, 8], ['haus_a', 126, 96, Math.PI - 0.5, 6], ['lato', -92, 84, 0.8, 4], ['lato', 96, 92, -0.9, 4]];
