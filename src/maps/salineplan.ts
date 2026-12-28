/** The plan of the thorn walls, a salt works in a small German spa town, April 1945: a slalom. Three wooden walls filled with blackthorn, nine metres high and about a hundred metres long, stand behind each other across the way. Their ends overlap, so that nobody sees straight through. One goes round an end (open), through a gate (quick), inside a wall from gate to gate (dark), or over the top (seen from two rooms). Heights: rooms 0, top of the walls 9, upper street 9. */
export type XZ = [number, number];
export const EDGE = [-204, -134, 204, 100] as const;
/** Height of the walk on top of the walls and of the upper street. */ export const TOP = 9;
/** One piece of wall is this long. */ export const BAY = 8;
export interface Wall { id: 'A' | 'B' | 'C'; /** Middle of the northern end. */ x: number; z: number; /** Direction: yaw of its pieces. */ yaw: number; /** Its pieces from north to south: w wall, g gate, n and s the torn ends beside the breach, - nothing. */ row: string; /** Stairs outside: side, where the top is, which way it climbs (1 = toward the north). */ stairs: readonly (readonly ['w' | 'e', number, 1 | -1])[] }
export const WALLS: Wall[] = [
  { id: 'A', x: -94, z: -56, yaw: 0.15, row: 'wwwgwwwwwgww', stairs: [['w', 47, -1]] },
  { id: 'B', x: -7, z: -40, yaw: 0.13, row: 'wwwgwn-swwgww', stairs: [] },
  { id: 'C', x: 96, z: -56, yaw: -0.13, row: 'wwgwwwgwwww', stairs: [['e', 33, 1]] },
];
/** A spot on a wall: metres from its northern end, metres to the east of its middle line. */
export const at = (w: Wall, along: number, side = 0): XZ => [w.x + Math.sin(w.yaw) * along + Math.cos(w.yaw) * side, w.z + Math.cos(w.yaw) * along - Math.sin(w.yaw) * side];
const [A, B, C] = WALLS;
export const wall = (id: Wall['id']) => WALLS.find((w) => w.id === id)!, long = (w: Wall) => w.row.length * BAY;
/** The spot on the western or eastern edge of a wall that lies exactly l metres from p, looking from a first guess. */
const reach = (p: XZ, w: Wall, side: number, guess: number, l: number): number => { let b = guess, e = 1e9; for (let a = guess - 14; a < guess + 14; a += 0.05) { const q = at(w, a, side), d = Math.abs(Math.hypot(q[0] - p[0], q[1] - p[1]) - l); if (d < e) { e = d; b = a; } } return b; };
/** Narrow bridges on trestles that carried the brine, as high as the walls. Two go from the northern ends up to the street on the hill, two cross the rooms: they leave the first wall at one spot and meet the second at another. */
const W1 = 64, W2 = reach(at(A, W1, 3.1), B, -3.1, 19, 80), E1 = 68, E2 = reach(at(B, E1, 3.1), C, -3.1, 38, 96);
export const PIPES: readonly { id: string; from: XZ; to: XZ }[] = [
  { id: 'north A', from: at(A, 0), to: [-94.5, -96] }, { id: 'north B', from: at(B, 3, 3.7), to: [10, -96] }, { id: 'north C', from: at(C, 0), to: [96.5, -96] },
  { id: 'room 1', from: at(A, W1, 3.1), to: at(B, W2, -3.1) }, { id: 'room 2', from: at(B, E1, 3.1), to: at(C, E2, -3.1) },
];
/** Where the walk has no railing because a stair or a bridge comes in: wall, side, from, to in metres from the northern end. */
export const OPEN: readonly (readonly [Wall['id'], 'w' | 'e', number, number])[] = [...WALLS.flatMap((w) => w.stairs.map(([s, a]) => [w.id, s, a - 1.4, a + 1.4] as const)), ['B', 'e', -0.1, 5], ['A', 'e', W1 - 1.8, W1 + 1.8], ['B', 'w', W2 - 1.8, W2 + 1.8], ['B', 'e', E1 - 1.9, E1 + 1.9], ['C', 'w', E2 - 1.9, E2 + 1.9]];
/** The tower of the wind pump at the southern end of wall A, the pump house by the river at the southern end of wall B, and the stairs at the free ends. */
const tower = (w: Wall, half: number): [number, number, number] => { const [x, z] = at(w, long(w) + half); return [x, z, w.yaw]; };
export const WINDPUMP = tower(A, 4.9), PUMPHOUSE = tower(B, 5.2);
/** Stairs that run straight out from an end: middle of the top step, direction. */ export const ENDS: readonly (readonly [XZ, number])[] = [[at(B, 0), B.yaw + Math.PI], [at(C, long(C)), C.yaw]];
/** The hill in the north with the upper street, the river in the south. */
export const HILL = { foot: -68, top: -97, street: -112 } as const, RIVER = { bank: 92, water: 97 } as const;
export interface Flag { id: string; name: string; x: number; z: number; /** Height of the floor it stands on. */ y?: number; side: 'none' | 'us' | 'de'; /** Draws squads, and one of the side that owns it stays on guard. */ pull?: number }
const hole = at(B, 52);
export const FLAGS: Flag[] = [
  { id: 'hall', name: 'The Colonnade', x: -120, z: -14, side: 'us' }, { id: 'wind', name: 'The Wind Pump', x: -72, z: 56, side: 'none' }, { id: 'boil', name: 'The Boiling House', x: -46, z: -33, side: 'none' }, { id: 'hole', name: 'The Breach', x: hole[0], z: hole[1], y: 1.4, side: 'none' },
  { id: 'park', name: 'The Music Pavilion', x: 32, z: -103, y: 9.9, side: 'de' }, { id: 'yard', name: 'The Thorn Yard', x: 60, z: 50, side: 'none', pull: 0.2 }, { id: 'store', name: 'The Salt Store', x: 119, z: 4, side: 'de' },
];
export const BASES = { us: { x: -195, z: 8 }, de: { x: 174, z: -4 } } as const;
/** Buildings: model, x, z, turn, half size of the level ground they need. */
export const HOUSES: readonly (readonly [string, number, number, number, number])[] = [
  ['sa_halle', -121, -28, 0.10, 17], ['sa_siede', -46, -34, 0.12, 16], ['sa_magazin', 128, 11, -1.45, 14], ['sa_pavillon', 32, -103, 0, 8],
];
/** Floors that lie on the ground, where no grass may grow: model, half length, half width. */ export const INSIDE: Readonly<Record<string, readonly [number, number]>> = { sa_halle: [16.2, 4.8], sa_siede: [14.3, 7.8], sa_magazin: [13.2, 6.8], sa_pavillon: [5.6, 5.6] };
type Stop = readonly [number, number, number?];
/** On the walk of a wall, in the passage inside it, beside it. */ const top = (w: Wall, a: number, b = 0): Stop => [...at(w, a, b), TOP], inn = (w: Wall, a: number, b = 0): Stop => at(w, a, b), stairW = [top(A, 47, -2), [...at(A, 47, -7), TOP], at(A, 32.5, -7)] as const, stairE = [top(C, 33, 2), [...at(C, 33, 7), TOP], at(C, 47.5, 7)] as const;
/** Good ways to a flag: which one, how much they like it, and the stops on it (x, z, height). */
export const WAYS: readonly (readonly [string, number, ...Stop[]])[] = [
  /* colonnade: through the gate, down from the wall, through the gardens on the slope, past the wind pump */ ['hall', 1, inn(A, 28, 9), inn(A, 28, -9), [-108, -22]], ['hall', 2.6, [WINDPUMP[0], WINDPUMP[1] + 3], [WINDPUMP[0], WINDPUMP[1] + 3.6, 4.5], [WINDPUMP[0], WINDPUMP[1] - 3, TOP], top(A, 60, 1.8), ...stairW, [-108, -8]], ['hall', 1, [-76, -88], [-108, -84], [-124, -56], [-104, -36]], ['hall', 1, [-62, 60], [-98, 52], [-124, 20]], ['hall', 1.6, [-60, -112], [-94.5, -96, TOP], top(A, 2), top(A, 44), ...stairW, [-108, -8]], ['hall', 0.8, inn(A, 76, 9), inn(A, 76, -9), [-112, 14]],
  /* wind pump: garden, river walk, gate, on the wall and down the stair of the tower, through the first room */ ['wind', 1, [-150, 24], [-122, 40], [-94, 56]], ['wind', 1, [-150, 70], [-118, 84], [-88, 78]], ['wind', 1, inn(A, 76, -9), inn(A, 76, 9), [-62, 34]], ['wind', 3.2, at(A, 32.5, -7), [...at(A, 47, -7), TOP], top(A, 60, 1.8), top(A, 93, 1.8), [WINDPUMP[0], WINDPUMP[1] - 3, TOP]], ['wind', 1, inn(A, 76, -9), inn(A, 76), inn(A, 94), [WINDPUMP[0], WINDPUMP[1] + 2]], ['wind', 1, [-24, 34], [-44, 44], [-58, 54]], ['wind', 1, [6, 82], [-28, 84], [-58, 74]], ['wind', 0.8, [-46, -4], [-58, 24], [-64, 42]],
  /* boiling house: gate, slope, under the narrow bridge, round the end of the middle wall, over the narrow bridge, from the south */ ['boil', 1, inn(A, 28, -9), inn(A, 28, 9), [-66, -34]], ['boil', 1, [-116, -80], [-94, -74], [-72, -58]], ['boil', 0.8, [-104, -112], [-70, -110], [-56, -78], [-48, -56]], ['boil', 1, [34, -48], [6, -58], [-22, -54]], ['boil', 1, inn(B, 28, 9), inn(B, 28, -9), [-26, -34]], ['boil', 1, [-52, 22], [-46, 0], [-46, -20]], ['boil', 1, [4, -108], [-24, -96], [-34, -64]],
  /* breach: from both rooms, inside the wall from both gates, over the wall from both sides, over the narrow bridges */ ['hole', 1, [-52, 10], [-26, 14], [-12, 13]], ['hole', 1, [40, 14], [20, 14], [10, 12]], ['hole', 1, inn(B, 28, -8), inn(B, 28), inn(B, 38)], ['hole', 1, inn(B, 84, 8), inn(B, 84), inn(B, 66)], ['hole', 3.2, inn(B, -13), top(B, 1), top(B, 14, 1.8), top(B, 38, 1.8)], ['hole', 3.2, [PUMPHOUSE[0], PUMPHOUSE[1] + 3], [PUMPHOUSE[0], PUMPHOUSE[1] + 4, 4.5], [PUMPHOUSE[0], PUMPHOUSE[1] - 3.6, TOP], top(B, 96, -1.8), top(B, 66, -1.8)],
  ['hole', 3.8, [-112, -10], at(A, 32.5, -7), [...at(A, 47, -7), TOP], top(A, 52, 1.8), top(A, W1, 1.8), [...at(B, W2, -5), TOP], top(B, W2, -1.8), top(B, 38, -1.8)], ['hole', 3.8, [112, 6], at(C, 47.5, 7), [...at(C, 33, 7), TOP], top(C, 33, -1.8), top(C, E2, -1.8), [...at(B, E1, 5), TOP], top(B, E1, 1.8)], ['hole', 3.2, [18, -104], [10, -96, TOP], [...at(B, 3, 3.7), TOP], top(B, 14, 1.8), top(B, 38, 1.8)], ['hole', 0.8, inn(B, 28, 9), [14, -6], [10, 6]], ['hole', 0.8, inn(B, 84, -9), [-14, 32], [-10, 20]],
  /* music pavilion, on the edge of the hill: up through the round garden, over the gardens of both sides, along the street from both ends, behind the houses, over the bridges from the walls */ ['park', 1, [-30, -56], [-4, -62], [10, -74], [18, -90]], ['park', 1, inn(B, 28, -9), inn(B, 28, 9), [18, -34], [25, -54], [32, -84]], ['park', 1, inn(C, 20, 9), inn(C, 20, -9), [62, -48], [50, -74], [44, -90]], ['park', 1, [126, -70], [112, -90], [74, -100]], ['park', 1, [122, -108], [84, -112], [50, -112]], ['park', 1, [-58, -84], [-40, -108], [-20, -112], [8, -110]], ['park', 0.8, [50, 16], [44, -10], [38, -54], [32, -84]],
  ['park', 3.2, inn(B, -13), top(B, 1), [...at(B, 3, 3.7), TOP], [10, -96, TOP], [18, -103]], ['park', 3.2, [112, 6], at(C, 47.5, 7), [...at(C, 33, 7), TOP], top(C, 26, 1), top(C, 2), [96.5, -96, TOP], [60, -103]],
  /* thorn yard: through the pump house, the gate, round the end of the last wall, along the river, across the room */ ['yard', 1, [-20, 62], [PUMPHOUSE[0], PUMPHOUSE[1] + 1.8], [24, 62]], ['yard', 1, inn(B, 84, -9), inn(B, 84, 9), [26, 46]], ['yard', 1, [112, 44], [86, 54], [64, 56]], ['yard', 1, [112, 82], [80, 82], [54, 72]], ['yard', 1, inn(C, 52, 9), inn(C, 52, -9), [66, 20]], ['yard', 0.8, [32, -84], [38, -54], [46, 4], [48, 28]], ['yard', 0.8, [-24, 84], [8, 82], [34, 70]],
  /* salt store: gates, round the end, down from the wall, over the slope, along the river */ ['store', 1, inn(C, 52, -9), inn(C, 52, 9), [108, 0]], ['store', 1, inn(C, 20, -9), inn(C, 20, 9), [108, -28], [114, -12]], ['store', 1, [66, 58], [90, 50], [112, 30]], ['store', 2.6, at(C, 100), top(C, 86), top(C, 60, -1.8), top(C, 40, 1.8), ...stairE, [108, 8]], ['store', 1, [64, -98], [106, -82], [120, -50], [116, -20]], ['store', 0.8, [62, 82], [104, 82], [134, 48]], ['store', 1, [52, -112], [108, -112], [140, -80], [140, -26]], ['store', 2.6, [60, -103], [96.5, -96, TOP], top(C, 2), top(C, 26, 1), ...stairE, [108, 8]],
];
export const NAMES: readonly (readonly [number, number, string])[] = [[-150, -112, 'Upper street'], [-60, 86, 'River walk'], [32, -56, 'Round garden'], [-46, 14, 'First room'], [50, 8, 'Second room'], [-128, 40, 'Spa garden'], [120, 60, 'Salt sidings']];
