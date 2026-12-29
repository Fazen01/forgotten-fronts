/** The pass of Uzhok in the Carpathians, October 1944, as a plan seen from above: only numbers, no ground and no models, so that the drawing in plans/uzhok and the map are made from the same thing. x = east, z = south, up the mountain is north.
 * Three ways on one mountainside, above each other: the road at the top, the railway in the middle, the river path at the bottom. At both ends of the map they lie close together, in the middle they are far apart and only a few ways lead from one to the next. */
export type XZ = readonly [number, number];
export const EDGE = [-206, -112, 206, 104] as const;
export const BASES = { de: { x: -184, z: 6 }, su: { x: 186, z: 7 } } as const;
/** One value along the valley: [x, value], a smooth line through the points. */ export type Line = readonly XZ[];
export const at = (l: Line, x: number) => { if (x <= l[0][0]) return l[0][1]; for (let i = 1; i < l.length; i++) if (x < l[i][0]) { const [a, p] = l[i - 1], [b, q] = l[i], t = (x - a) / (b - a), s = (i0: number, i1: number) => (l[i1][1] - l[i0][1]) / (l[i1][0] - l[i0][0]), m0 = i > 1 ? s(i - 2, i) : (q - p) / (b - a), m1 = i + 1 < l.length ? s(i - 1, i + 1) : (q - p) / (b - a), h = b - a, u = t * t, v = u * t; return (2 * v - 3 * u + 1) * p + (v - 2 * u + t) * h * m0 + (3 * u - 2 * v) * q + (v - u) * h * m1; } return l[l.length - 1][1]; };
/** The road: where it runs, and how high. */
export const ROAD: Line = [[-240, -10], [-206, -12], [-176, -18], [-146, -36], [-112, -56], [-78, -66], [-46, -68], [-16, -73], [10, -82], [36, -74], [66, -66], [98, -62], [128, -48], [156, -30], [180, -18], [206, -12], [240, -10]];
export const ROAD_Y: Line = [[-240, 9.4], [-206, 9.5], [-176, 11.6], [-146, 17.6], [-112, 24], [-78, 27], [-46, 27.6], [10, 28], [66, 27.6], [98, 26.4], [128, 21.4], [156, 16], [180, 11.4], [206, 9.5], [240, 9.4]];
/** The railway. */
export const RAIL: Line = [[-240, 14], [-206, 10], [-176, 4], [-146, -6], [-112, -14], [-60, -17], [0, -18], [40, -18], [90, -18], [128, -13], [156, -4], [180, 5], [206, 10], [240, 14]];
export const RAIL_Y: Line = [[-240, 8.8], [-206, 9], [-176, 10], [-146, 12], [-112, 13], [112, 13], [146, 12], [176, 10], [206, 9], [240, 8.8]];
/** The river, and the shore on its northern side. */
export const RIVER: readonly XZ[] = [[260, 62], [214, 56], [176, 50], [138, 50], [102, 57], [66, 53], [28, 47], [-8, 52], [-46, 58], [-84, 52], [-124, 47], [-164, 52], [-206, 60], [-260, 62]];
export const PATH: readonly XZ[] = [[-206, 15], [-176, 18], [-150, 25], [-120, 29], [-90, 33], [-64, 37], [-34, 38], [-4, 33], [26, 30], [52, 36], [84, 37], [116, 32], [146, 25], [174, 18], [206, 15]];
/** Edges of the shelves (z): the lip of the road shelf, the mountain behind it, the lip of the railway shelf, the foot of the wall behind it, the foot of the wall below it. */
export const ROAD_LIP: Line = [[-206, -4], [-176, -9], [-146, -27], [-112, -46], [-84, -50], [-50, -48], [-22, -54], [10, -64], [40, -54], [58, -48], [84, -48], [108, -46], [132, -36], [156, -21], [180, -9], [206, -4]];
export const ROAD_BACK: Line = [[-206, -22], [-176, -30], [-146, -48], [-112, -70], [-84, -90], [-52, -92], [-24, -84], [10, -94], [38, -84], [54, -92], [84, -92], [106, -74], [132, -60], [156, -42], [180, -30], [206, -22]];
export const RAIL_LIP: Line = [[-206, 18], [-176, 12], [-146, 3], [-112, 2], [-84, 0], [-60, -8], [-24, -9], [24, -9], [48, -8], [84, -8], [106, -6], [132, -3], [156, 5], [176, 12], [206, 18]];
export const RAIL_BACK: Line = [[-206, 0], [-176, -3], [-146, -18], [-120, -34], [-84, -36], [-60, -27], [-24, -26], [24, -30], [48, -29], [84, -28], [110, -23], [132, -23], [156, -14], [176, -3], [206, 0]];
export const FOOT: Line = [[-206, 26], [-176, 19], [-146, 12], [-112, 10], [-84, 8], [-60, 0], [-24, -1], [24, -1], [48, 0], [84, 1], [106, 3], [132, 6], [156, 13], [176, 19], [206, 26]];
export const SHORE_Y: Line = [[-206, 7.6], [-176, 7], [-150, 4.6], [-120, 2.6], [-84, 1.9], [0, 1.7], [84, 1.9], [120, 2.6], [150, 4.6], [176, 7], [206, 7.6]];
/** Places where one gets through the river quickly. */ export const FORDS: readonly number[] = [-72, 78];
/** A side valley that comes down through all three: the railway crosses it on a viaduct, the road goes round its head. [x, z, height, half width of the floor] */
export const RAVINE: readonly (readonly [number, number, number, number])[] = [[6, 40, 1.2, 10], [8, 14, 2.2, 12], [10, -6, 3.4, 13], [10, -26, 5.8, 12], [8, -42, 12.6, 8], [9, -58, 19, 5.5], [10, -72, 25.6, 4.5]];
export const VIADUCT = { x0: -10, x1: 30, z: -18, y: 13 } as const;
/** A spur of rock through which the railway goes in a tunnel. On its top is a level place, half way up to the road. */
export const SPUR = { x: 67, z: -19, a: 23, b: 17, y: 21.2 } as const; export const TUNNEL = { x0: 46, x1: 88, z: -18, y: 13, half: 2.7 } as const; /** A side tunnel from it to the open face of the rock. */ export const ADIT = { x: 60, z0: -15.2, z1: -1.7, half: 1.25 } as const;
/** A roof over the railway against stones and snow. One can walk on it. */ export const GALLERY = { x0: 110, x1: 146 } as const;
/** Ways up and down, cut into the rock: [x, z, height or nothing] stop by stop. */
export const RUNGS: readonly { id: string; half: number; pts: readonly (readonly [number, number, number])[] }[] = [
  /* station: from the yard up to the road, and down to the river */ { id: 'station up', half: 1.7, pts: [[-122, -30, 13], [-106, -40, 18.4], [-92, -47, 23.4], [-80, -55, 27]] }, { id: 'station down', half: 1.8, pts: [[-88, -4, 13], [-104, 5, 9], [-120, 14, 5], [-112, 23, 2.6]] },
  /* timber slide: from the yard of the inn over the railway to the sawmill */ { id: 'slide up', half: 2.1, pts: [[-36, -50, 27.4], [-46, -41, 22], [-58, -33, 17], [-66, -26, 13]] }, { id: 'slide down', half: 2.1, pts: [[-44, -13, 13], [-34, -6, 9], [-24, 2, 4.6], [-30, 11, 2]] },
  /* side valley: up its floor to the road; a path at the height of the rails round behind the viaduct */ { id: 'valley west', half: 1.5, pts: [[-24, -24, 13], [-12, -36, 12.8], [4, -43, 12.8]] }, { id: 'valley east', half: 1.5, pts: [[12, -43, 12.8], [28, -38, 12.8], [42, -26, 13]] }, { id: 'valley head west', half: 1.5, pts: [[8, -56, 18], [-4, -62, 22.6], [-16, -66, 27.2]] }, { id: 'valley head east', half: 1.5, pts: [[10, -60, 19.6], [22, -64, 23.6], [34, -68, 27.4]] },
  /* spur: from the church down to its top, from its top down to the mouths of the tunnel, from the side tunnel to the river */ { id: 'spur top', half: 1.7, pts: [[72, -52, 27.4], [62, -43, 24.4], [66, -32, 21.4]] }, { id: 'spur west', half: 1.4, pts: [[54, -26, 20.8], [46, -31, 17], [42, -25, 13]] }, { id: 'spur east', half: 1.4, pts: [[82, -14, 20.8], [90, -10, 17], [97, -11, 13.2]] }, { id: 'ledge', half: 1.4, pts: [[60, 0.6, 13], [74, 1.6, 9.4], [88, 5, 5.4], [84, 13, 2.2]] },
  /* gallery: from the road on to its roof, from the railway down to the river */ { id: 'roof', half: 1.6, pts: [[104, -56, 25.6], [112, -44, 21.6], [118, -30, 18.4]] }, { id: 'gallery down', half: 1.8, pts: [[104, -6, 13], [114, 4, 9], [126, 12, 5], [118, 21, 2.8]] },
];
export interface Flag { id: string; name: string; x: number; z: number; side: 'de' | 'su' | 'none'; /** Height of the floor it stands on. */ y?: number; low?: number; high?: number; r?: number; pull?: number }
export const FLAGS: Flag[] = [
  { id: 'station', name: 'The Halt', x: -90, z: -21, side: 'de' }, { id: 'inn', name: 'The Inn', x: -56, z: -66, side: 'none' }, { id: 'mill', name: 'The Sawmill', x: -56, z: 27, side: 'none' }, { id: 'viaduct', name: 'The Viaduct', x: 10, z: -9, side: 'none' }, { id: 'kiln', name: 'The Lime Kilns', x: 68, z: 22, side: 'none' }, { id: 'church', name: 'The Wooden Church', x: 68, z: -68, side: 'none' }, { id: 'gallery', name: 'The Snow Gallery', x: 116, z: -7.4, side: 'su' },
];
/** Buildings: model, x, z, turn (0 = front to the south), radius of the level ground. */ export const HOUSES: readonly (readonly [string, number, number, number, number])[] = [
  /* halt */ ['asema', -108, -25.4, 0, 14.5],
  /* inn */ ['talo', -60, -80, 0, 9], ['navetta', -34, -76, -0.35, 9], ['aitta', -84, -78, 0.5, 6],
  /* sawmill */ ['saegewerk', -72, 17, 0.1, 8], ['uz_saha', -44, 21, 0.06, 9.6],
  /* church */ ['tsasouna', 66, -80, 0, 7], ['pirtti', 90, -72, -0.45, 8],
  /* lime kilns */ ['uz_kalkki', 74, 8.2, 0, 4], ['uz_kalkki', 47, 7.8, 0.5, 4], ['lato', 60, 34, 0.1, 5],
  /* across the river */ ['lato', -44, 74, 2.9, 5], ['lato', 44, 73, 3.3, 5], ['torppa', 6, 76, 3.1, 7], ['lato', -104, 72, 2.7, 5], ['lato', 108, 71, 3.5, 5],
];
export const NAMES: readonly (readonly [number, number, string])[] = [[-140, -44, 'road'], [104, -66, 'road'], [-70, -14, 'railway'], [100, -18, 'railway'], [-100, 36, 'river path'], [120, 38, 'river path'], [30, 60, 'river'], [67, -26, 'tunnel'], [20, -50, 'side valley']];
/** Ways that a squad can take to a flag, and how often it wants to. */ export const WAYS: readonly (readonly [string, number, ...(readonly [number, number, number?])[]])[] = [
  /* the halt: along the railway; down from the inn; up from the river; down the timber slide; from the camp of the west */
  ['station', 1.2, [-12, -20], [-44, -17], [-70, -19]], ['station', 1.2, [-80, -56], [-100, -43], [-119, -32]], ['station', 1.2, [-114, 22], [-117, 12], [-96, 0]], ['station', 1, [-38, -49], [-52, -37], [-66, -27]], ['station', 0.8, [-146, -38], [-134, -20]],
  /* the inn: along the road from both sides; up the side valley; up the timber slide; up from the halt */
  ['inn', 1.2, [20, -80], [-16, -73], [-36, -67]], ['inn', 1.2, [9, -48], [2, -60], [-16, -66]], ['inn', 1.2, [-66, -26], [-52, -37], [-38, -49]], ['inn', 1, [-119, -32], [-100, -43], [-82, -55]], ['inn', 1, [-146, -37], [-112, -57], [-84, -66]],
  /* the sawmill: the river path from both sides; down from the halt; down the timber slide; through the meadow on the other side of the river; out of the side valley */
  ['mill', 1.2, [-150, 25], [-116, 30], [-86, 33]], ['mill', 1, [30, 30], [-4, 33], [-28, 36]], ['mill', 1.1, [-90, -4], [-111, 9], [-114, 22], [-90, 27]], ['mill', 1.2, [-44, -13], [-28, -2], [-28, 11]], ['mill', 2, [-132, 64], [-98, 68], [-73, 64], [-70, 40]], ['mill', 1, [9, 0], [-2, 16], [-26, 28]],
  /* and from the hut in the meadow, over the ford */ ['mill', 0.6, [6, 69], [-40, 67], [-72, 63], [-69, 40]], ['kiln', 0.6, [6, 69], [46, 65], [78, 63], [75, 40]],
  /* the viaduct: from the railway round behind it, west and east; from the river; down the side valley */
  ['viaduct', 1, [-46, -17], [-22, -22], [2, -42], [9, -30]], ['viaduct', 1, [78, -18, 13], [44, -20], [26, -38], [12, -36]], ['viaduct', 1.1, [-34, 34], [-6, 30], [7, 12]], ['viaduct', 1.1, [50, 30], [26, 27], [12, 12]], ['viaduct', 1.1, [-16, -67], [2, -60], [9, -46], [10, -32]], ['viaduct', 1.1, [34, -69], [18, -62], [9, -46], [10, -32]],
  /* the lime kilns: the river path from both sides; through the side tunnel and along the ledge; down from the gallery; the meadow across the river; out of the side valley */
  ['kiln', 1.2, [150, 25], [118, 31], [90, 36]], ['kiln', 1, [-20, 35], [18, 30], [42, 32]], ['kiln', 1.2, [94, -17], [72, -18, 13], [60, -10, 13], [66, 1], [86, 4]], ['kiln', 1.1, [104, -6], [122, 9], [118, 21], [92, 25]], ['kiln', 2, [132, 64], [104, 68], [79, 65], [76, 40]], ['kiln', 1, [10, 0], [20, 15], [44, 24]],
  /* the church: along the road from both sides; over the spur; over the roof of the gallery; up the side valley */
  ['church', 1.2, [-20, -73], [10, -82], [40, -73]], ['church', 1, [146, -36], [128, -48], [98, -62]], ['church', 1.2, [43, -26], [52, -27], [66, -34], [64, -45]], ['church', 1.1, [118, -30], [111, -45], [103, -57]], ['church', 1.2, [9, -48], [20, -63], [34, -69]],
  /* the gallery: through the tunnel; over its own roof; up from the river; over the spur; from the camp of the east */
  ['gallery', 1.3, [44, -18], [70, -18, 13], [94, -17]], ['gallery', 1.2, [98, -61], [110, -46], [118, -31]], ['gallery', 1.2, [116, 22], [123, 10], [104, -6]], ['gallery', 1, [66, -34], [78, -11], [97, -11]], ['gallery', 0.8, [146, -36], [150, -4]],
];
