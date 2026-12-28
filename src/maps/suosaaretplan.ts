/** The bog of Ilomantsi, August 1944, as a plan seen from above: only numbers, no ground and no models, so that the drawing in plans/suosaaret and the map are made from the same thing. x = east, z = south.
 * An archipelago without a sea. Five dry islands lie in a great bog, each of them a small fort of its own kind, and the fight is about the crossings between them: the log road in the north, the forest tramway in the south, a brook under willows in the middle that touches every island, old ditches from north to south, and the bog itself, which is not empty: long low ridges of moss run across it like the ribs of a washboard. */
export type XZ = readonly [number, number];
export const EDGE = [-206, -128, 206, 122] as const;
export const BASES = { fi: { x: -186, z: 0 }, su: { x: 186, z: 0 } } as const;
export interface Isle { id: string; name: string; x: number; z: number; /** Half its length and depth. */ a: number; b: number; /** How far it stands above the bog. */ h: number; /** Turned by so much. */ t?: number; /** How wide its shore is. */ soft?: number }
export const ISLES: readonly Isle[] = [
  { id: 'croft', name: 'The Croft', x: -108, z: -50, a: 33, b: 25, h: 2.6, soft: 7 }, { id: 'barns', name: 'The Barn Meadow', x: -60, z: 55, a: 41, b: 24, h: 1.2, t: 0.08 },
  { id: 'tar', name: 'The Tar Pit', x: 0, z: -44, a: 29, b: 26, h: 1.4 }, { id: 'rocks', name: "The Devil's Field", x: 62, z: 57, a: 33, b: 25, h: 1.9, t: -0.1 }, { id: 'ridge', name: 'The Sand Ridge', x: 111, z: -48, a: 21, b: 50, h: 1.2 },
  { id: 'chapel', name: '', x: -42, z: -104, a: 14, b: 11, h: 1.8 }, { id: 'tank', name: '', x: 52, z: -102, a: 13, b: 10, h: 1.0 }, { id: 'sauna', name: '', x: 2, z: 100, a: 17, b: 11, h: 1.4 }, { id: 'west', name: '', x: -146, z: 58, a: 13, b: 10, h: 1.3 }, { id: 'east', name: '', x: 146, z: 60, a: 13, b: 10, h: 1.3 },
];
/** The tar pit: a mound with a hollow in its top, and a covered drain from the hollow to the foot of it. Radii from the middle. */
export const PIT = { x: 0, z: -44, foot: 21, rim: 9, bowl: 4.6, high: 6, low: 3, /** The drain runs south. */ half: 1.15, from: 7.3, to: 14.6, end: 23, out: 0.9 } as const;
/** The crest of the sand ridge, with its height; the log road goes through the gap. */
export const CREST: readonly (readonly [number, number, number])[] = [[104, -98, 1.5], [111, -86, 6.2], [114, -70, 8.2], [111, -54, 8.4], [112, -42, 6.6], [113, -33, 2.2], [112, -26, 2.2], [108, -16, 6.2], [106, -6, 5.6], [109, 4, 1.4]];
/** Logs laid crosswise over the bog. [x, z, height] where it is fixed. */
export const ROAD: readonly (readonly [number, number, number?])[] = [[-240, 2, 2.4], [-206, 0, 2.4], [-186, -6, 2.4], [-166, -16, 1.6], [-148, -28, 0.42], [-132, -34], [-108, -33], [-84, -33], [-72, -32, 0.42], [-48, -26, 0.42], [-28, -21, 0.5], [0, -14, 0.9], [28, -18, 0.5], [50, -25, 0.42], [74, -29, 0.42], [92, -29], [112, -29.5, 2.2], [132, -30], [148, -26, 0.42], [166, -16, 1.6], [186, -6, 2.4], [206, 0, 2.4], [240, 2, 2.4]];
/** The narrow tramway for timber on its low bank. */
export const TRAM: readonly (readonly [number, number, number?])[] = [[-240, 20, 2.4], [-206, 18, 2.4], [-186, 20, 2.4], [-166, 28, 1.7], [-146, 42, 1.4], [-120, 60, 1.0], [-96, 70, 1.1], [-60, 76.5, 1.3], [-28, 76, 1.0], [2, 73, 1.0], [28, 77, 1.1], [62, 81, 1.8], [96, 73, 1.1], [120, 60, 1.0], [146, 42, 1.4], [166, 28, 1.7], [186, 20, 2.4], [206, 18, 2.4], [240, 20, 2.4]];
/** The brook that log drivers deepened: it winds along the middle and touches every island. */
export const BROOK: readonly XZ[] = [[-159, 14], [-150, 12], [-132, 0], [-106, -14], [-82, -4], [-66, 14], [-44, 22], [-22, 10], [-6, -4], [14, -2], [28, 12], [46, 22], [66, 16], [80, 2], [94, 10], [118, 14], [136, 2], [150, 12], [159, 14]];
/** Buildings: model, x, z, turn (0 = front to the south), radius of the level ground. */ export const HOUSES: readonly (readonly [string, number, number, number, number])[] = [
  /* croft */ ['pirtti', -119, -57, 0.75, 9], ['aitta', -93, -66, -0.5, 6], ['lato', -84.5, -50, -1.45, 5], ['savusauna', -127, -42.5, 0.35, 5.4], ['woodshed', -106, -69, 0.1, 3.4], ['huussi', -132.4, -55, 1.2, 2.4],
  /* barn meadow: nine grey barns, no two in line */ ['lato', -90, 53, 1.3, 4.6], ['lato', -77.5, 41, 0.5, 4.6], ['lato', -76, 63.5, 2.7, 4.6], ['lato', -61.5, 38.4, -0.3, 4.6], ['lato', -48, 47, -1.2, 4.6], ['lato', -58.5, 67, 3.0, 4.6], ['lato', -44, 63, -2.2, 4.6], ['lato', -33, 53, 1.7, 4.6], ['lato', -73, 52, 1.9, 4.6],
  /* tar pit: the hut of the men who burned it */ ['sauna', -20.5, -31, 0.5, 4.2],
  /* sand ridge: dugouts behind the crest */ ['korsu', 125.5, -73, 1.5, 6.4], ['korsu', 124, -52, 1.6, 6.4], ['korsu', 119, -13.5, 1.4, 6.2], ['su_torni', 112.6, -88.4, 0.4, 3],
  /* small islands */ ['tsasouna', -42, -104, 2.7, 7.4], ['savusauna', 3.4, 103, 0.2, 5.4], ['woodshed', -7.4, 99, 1.2, 3.4],
];
export const LEVEL = -0.75, /** The pools between the ridges of moss. */ POOLS = -0.02;
/** Old ditches: so deep that a man who stoops is hidden. */
export const DITCHES: readonly { pts: XZ[]; deep: number }[] = [{ pts: [[-92, -28], [-88, -10], [-92, 14], [-84, 34]], deep: 1.2 }, { pts: [[-14, -18], [-24, 4], [-20, 22], [-30, 42]], deep: 1.2 }, { pts: [[16, -18], [22, 6], [34, 26], [40, 42]], deep: 1.2 }, { pts: [[98, -22], [90, 0], [94, 22], [84, 38]], deep: 1.2 }, { pts: [[-150, -8], [-128, 14], [-116, 34], [-96, 44]], deep: 1.15 }, { pts: [[150, -8], [130, 16], [118, 36], [98, 46]], deep: 1.15 }];
/** Two boards side by side, only just above the water. */
export const BOARDS: readonly XZ[][] = [[[-88, -68], [-72, -84], [-54, -98]], [[-30, -105], [-8, -100], [14, -108], [40, -103]], [[64, -98], [82, -86], [96, -78]], [[-26, 64], [-14, 86], [-8, 94]], [[14, 95], [26, 86], [36, 72]], [[0, -22], [-1, -10], [-1, 12], [0, 40], [2, 68]], [[-104, -30], [-104, -4], [-98, 24], [-84, 40]], [[106, -4], [108, 22], [98, 44], [90, 50]], [[-160, 34], [-152, 48]], [[160, 34], [152, 50]]];
/** Bridges of logs over the brook, on the board walks. x, z, along. */
export const BRIDGES: readonly (readonly [number, number, number])[] = [[-104, -14.4, 1.62], [-0.6, -3, 1.57], [107, 13, 1.5]];
export interface Flag { id: string; name: string; x: number; z: number; side: 'fi' | 'su' | 'none' }
export const FLAGS: Flag[] = [
  { id: 'croft', name: 'The Croft', x: -106, z: -50, side: 'fi' }, { id: 'barns', name: 'The Barn Meadow', x: -60, z: 54, side: 'none' }, { id: 'tar', name: 'The Tar Pit', x: 0, z: -45.4, side: 'none' }, { id: 'rocks', name: "The Devil's Field", x: 62, z: 56, side: 'none' }, { id: 'ridge', name: 'The Sand Ridge', x: 111, z: -61, side: 'su' },
];
/** A tank that left the log road and sank. */ export const HULKS = [{ k: 't34' as const, x: 52, z: -101, yaw: 0.7, top: 0.5, sunk: 0.5, lean: 0.1 }];
/** Ways that a squad can take to a flag, and how often it wants to: road, brook, ditch, over the ridges of moss, round the outside. */
export const WAYS: readonly (readonly [string, number, ...(readonly [number, number, number?])[]])[] = [
  /* tar pit: log road; the brook and the drain; over the bog in the north; the ditch; the chapel or the tank */
  ['tar', 1, [-72, -32], [-28, -21], [-14, -30]], ['tar', 1.3, [-132, 0], [-66, 14], [-22, 10], [-6, -4], [0, -20]], ['tar', 1, [-80, -66], [-40, -66], [-22, -56]], ['tar', 0.8, [-54, -98], [-30, -104], [-8, -78]], ['tar', 1, [-30, 42], [-20, 22], [-24, 4], [-14, -18]],
  ['tar', 1, [72, -30], [28, -18], [14, -30]], ['tar', 1.3, [136, 2], [80, 2], [28, 12], [14, -2], [0, -20]], ['tar', 1, [88, -66], [44, -66], [22, -56]], ['tar', 0.8, [84, -86], [50, -100], [14, -106], [6, -78]], ['tar', 1, [40, 42], [34, 26], [22, 6], [16, -18]],
  /* barn meadow: tramway; the ditch from the croft; the brook; the boards; round the south */
  ['barns', 1, [-146, 42], [-120, 60], [-96, 66]], ['barns', 1.2, [-128, 14], [-116, 34], [-92, 46]], ['barns', 1, [-92, -28], [-88, -10], [-92, 14], [-84, 36]], ['barns', 1.2, [-20, 6], [-44, 22], [-54, 34]], ['barns', 1, [26, 76], [2, 73], [-28, 70]], ['barns', 0.9, [34, 92], [4, 100], [-30, 98], [-54, 84]], ['barns', 0.8, [-150, 60], [-128, 88], [-90, 92], [-66, 82]], ['barns', 0.9, [24, 40], [-8, 46], [-28, 52]],
  /* the devil's field: the same from the other side */
  ['rocks', 1, [146, 42], [120, 60], [96, 70]], ['rocks', 1.2, [130, 16], [118, 36], [94, 48]], ['rocks', 1, [98, -22], [90, 0], [94, 22], [84, 40]], ['rocks', 1.2, [22, 6], [46, 22], [54, 34]], ['rocks', 1, [-26, 76], [2, 73], [28, 74]], ['rocks', 0.9, [-34, 92], [4, 100], [34, 96], [56, 86]], ['rocks', 0.8, [150, 62], [130, 88], [92, 92], [70, 84]], ['rocks', 0.9, [-24, 40], [8, 46], [32, 52]],
  /* the croft: along the road, up from the brook behind the sauna, over the bog in the north, from the chapel */
  ['croft', 1, [-28, -21], [-72, -32], [-88, -36]], ['croft', 1.2, [-44, 22], [-82, -4], [-100, -20]], ['croft', 1, [-24, -64], [-60, -66], [-86, -62]], ['croft', 0.9, [-30, -104], [-56, -98], [-86, -76], [-104, -68]], ['croft', 1, [-116, 34], [-128, 14], [-132, -8], [-126, -34]],
  /* the sand ridge: along the road into the gap, up from the brook, over the bog, round its northern end */
  ['ridge', 1, [28, -18], [74, -29], [96, -32]], ['ridge', 1.2, [46, 22], [80, 2], [94, -10], [103, -40]], ['ridge', 1, [24, -64], [62, -66], [92, -62]], ['ridge', 0.9, [30, -106], [64, -98], [94, -84], [106, -84]], ['ridge', 1, [116, 36], [130, 12], [126, -14], [124, -44]],
];
export const NAMES: readonly (readonly [number, number, string])[] = [[-52, -25, 'log road'], [52, -23, 'log road'], [-120, 62, 'tramway'], [120, 62, 'tramway'], [-52, 24, 'brook'], [58, 20, 'brook'], [-42, -116, 'chapel'], [54, -116, 'sunken tank'], [2, 113, 'smoke sauna'], [-2, -92, 'the ribs'], [8, 45, 'the ribs']];
/** Ridges of moss across the bog, a man's leg high, eleven metres from one to the next, with wet hollows between them: 0 = hollow, 1 = top. */ export const RIB = 11.5;
