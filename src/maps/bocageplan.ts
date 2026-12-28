/** Hedge country in Normandy, July 1944, as a plan seen from above: only numbers, no ground and no models, so that the drawing in plans/bocage and the map are made from the same thing. x = east, z = south.
 * The land is like a big house without a roof. Every field is a room: its walls are banks of earth with a hedge on top, as high as two men. Sunken lanes are the corridors, gates and gaps are the doors, notches in the hedge are the windows. One straight old road cuts through all of it. */
export type XZ = readonly [number, number];
export interface Lane { id: string; pts: XZ[]; /** How far its floor lies below the fields. */ deep: number; /** Half the width of its floor. */ half: number }
export type Hole = 'gate' | 'gap' | 'window' | 'stile' | 'breach';
export const EDGE = [-214, -150, 214, 150] as const;
/** The straight road: it knows nothing of the old fields. Falls to both sides from the crossroads. */
export const roadX = (z: number) => -0.5357 * (z - 10); export const ROUTE: XZ[] = [[roadX(170), 170], [roadX(110), 110], [roadX(60), 60], [0, 10], [roadX(-40), -40], [roadX(-100), -100], [roadX(-170), -170]];
/** Sunken lanes. */
export const LANES: Lane[] = [
  { id: 'north', deep: 1.3, half: 1.7, pts: [[-178, -16], [-166, -44], [-148, -72], [-122, -88], [-94, -85], [-68, -72], [-40, -62], [-8, -56], [20, -60], [38, -62], [58, -55], [78, -41], [104, -33], [132, -39], [156, -35], [178, -24]] },
  { id: 'middle', deep: 1.3, half: 1.7, pts: [[-176, 8], [-152, 2], [-132, -8], [-108, -9], [-84, -2], [-58, 8], [-34, 3], [-16, 8], [0, 10], [18, 14], [40, 24], [66, 20], [92, 4], [120, -8], [150, -3], [178, -7]] },
  { id: 'south', deep: 1.3, half: 1.7, pts: [[-178, 32], [-156, 44], [-128, 50], [-106, 64], [-88, 78], [-64, 84], [-40, 86], [-18, 77], [10, 70], [38, 62], [64, 52], [84, 51], [124, 57], [150, 40], [178, 14]] },
  { id: 'west', deep: 1.1, half: 1.5, pts: [[-84, -2], [-76, 24], [-84, 52], [-88, 78]] },
  { id: 'old', deep: 1.1, half: 1.5, pts: [[-8, -56], [-20, -36], [-10, -12], [0, 10], [14, 34], [8, 54], [10, 70]] },
  { id: 'east', deep: 1.1, half: 1.5, pts: [[104, -33], [94, -14], [92, 4], [104, 26], [94, 51]] },
];
/** The brook: the lowest way. */
export const BROOK: XZ[] = [[-240, 58], [-196, 66], [-150, 82], [-118, 104], [-92, 110], [-54.6, 112], [-20, 130], [18, 136], [56, 130], [92, 118], [130, 124], [170, 140], [240, 150]];
/** Banks between the fields, besides those that line the lanes and the road. */
export const WALLS: { id: string; pts: XZ[]; rim?: true }[] = [
  { id: 'rim n', rim: true, pts: [[-104, -136], [-58, -142], [0, -146], [62, -144]] }, { id: 'rim ne', rim: true, pts: [[90, -146], [126, -142], [150, -126], [170, -98], [182, -72], [186, -58]] },
  { id: 'rim nw', rim: true, pts: [[-104, -136], [-100, -118], [-105, -92]] },
  { id: 'beet | glider', pts: [[-58, -142], [-55, -108], [-60, -72]] },
  { id: 'priest | long hay', pts: [[77, -113], [104, -116], [134, -112], [160, -113]] }, { id: 'church | pasture', pts: [[134, -112], [139, -84], [133, -43]] },
  { id: 'camp | farm field', pts: [[-158, -64], [-163, -44], [-158, -2]] }, { id: 'farm field | farm', pts: [[-134, -80], [-138, -48], [-134, -11]] },
  { id: 'garden | paddock', pts: [[-50, -62], [-46, -34], [-50, 1]] },
  { id: 'wheat | long', pts: [[62, -48], [58, -20], [64, 16]] },
  { id: 'cows', pts: [[-132, -4], [-128, 22], [-131, 46]] }, { id: 'flax | potato', pts: [[-50, 11], [-44, 42], [-52, 80]] },
  { id: 'beans | peas', pts: [[66, 24], [62, 50]] },
  { id: 'east field', pts: [[134, -4], [140, 20], [136, 48]] },
  { id: 'clos w', pts: [[-14, 80], [-17, 100], [-14, 120]] }, { id: 'clos s', pts: [[-14, 120], [10, 124], [36, 119]] }, { id: 'clos e', pts: [[36, 119], [39, 92], [36, 66]] },
  { id: 'orchard w', pts: [[66, 55], [63, 84], [67, 110]] }, { id: 'orchard s', pts: [[67, 110], [98, 106], [130, 111]] }, { id: 'orchard e', pts: [[130, 111], [133, 84], [128, 58]] },
  { id: 'camp us', rim: true, pts: [[-184, -40], [-181, -26], [-180, 10], [-181, 44], [-186, 70], [-186, 90]] }, { id: 'camp de', rim: true, pts: [[186, -58], [182, -34], [181, 0], [182, 30], [178, 66]] },
  { id: 'mill meadow', pts: [[-124, 54], [-120, 78], [-124, 98]] },
  { id: 'rim s', rim: true, pts: [[-186, 90], [-160, 108], [-112, 130], [-68, 134]] }, { id: 'rim se', rim: true, pts: [[-62, 140], [-20, 150], [40, 154], [96, 140], [134, 134], [160, 108], [178, 66]] },
];
export interface Flag { id: string; name: string; x: number; z: number; side: 'us' | 'de' | 'none' }
export const FLAGS: Flag[] = [
  { id: 'farm', name: 'The Walled Farm', x: -108, z: -46, side: 'us' }, { id: 'mill', name: 'The Mill', x: -90, z: 93, side: 'none' },
  { id: 'glider', name: 'The Glider Field', x: -4, z: -104, side: 'none' }, { id: 'cross', name: 'The Crossroads', x: 2, z: 10, side: 'none' }, { id: 'clos', name: 'The Dug-in Field', x: 11, z: 98, side: 'none' },
  { id: 'church', name: 'The Church', x: 109, z: -84.5, side: 'de' }, { id: 'press', name: 'The Cider Orchard', x: 98, z: 80, side: 'none' },
];
export const BASES = { us: { x: -191, z: 8 }, de: { x: 198, z: -4 } } as const;
/** Openings in the walls: x, z, kind. Each is put into the nearest wall. gate = wide and level, gap = torn by a tank, breach = a narrow rough one, stile = a man at a time, behind a tree, window = a notch to shoot through; one can climb out of it, slowly and seen by everybody. */
export const HOLES: [number, number, Hole][] = [
  /* the camps */ [-180, -4, 'gate'], [-180, 20, 'gate'], [-182, 50, 'gap'], [183, -42, 'gap'], [181, -14, 'gate'], [181, 2, 'gate'], [183, 34, 'gap'],
  /* beet field */ [-82, -82, 'gap'],
  /* glider field: doors on three sides, windows all round */ [-56, -128, 'gap'], [-55, -108, 'window'], [-58, -84, 'window'], [-46, -68, 'window'], [-28, -64, 'gate'], [2, -61, 'window'], [22, -64, 'gap'], [39, -84, 'gate'], [50, -104, 'window'], [63, -128, 'stile'],
  /* long hay, corner, pasture */ [85, -128, 'gap'], [104, -116, 'stile'], [120, -114, 'window'], [146, -112, 'gap'], [138, -76, 'gap'], [138, -97, 'window'], [134, -52, 'window'], [158, -39, 'gate'],
  /* church hill */ [104, -37, 'gate'], [80, -44, 'gap'], [55, -72, 'gate'], [69, -98, 'stile'], [122, -40, 'window'],
  /* farm field, farm */ [-162, -46, 'gap'], [-142, -9, 'gate'], [-148, -68, 'window'], [-137, -30, 'gate'], [-138, -62, 'window'], [-108, -13, 'gate'], [-114, -84, 'gate'], [-96, -82, 'window'], [-125, -13, 'window'],
  /* garden, paddock, triangle */ [-68, 1, 'gate'], [-72, -69, 'gap'], [-47, -34, 'gap'], [-48, -54, 'window'], [-49, -8, 'window'], [-34, -1, 'gap'], [-23, -40, 'stile'], [-15, -17, 'gate'], [-26, -56, 'window'], [-14, -34, 'gap'], [8, -54, 'window'], [10, -30, 'gap'], [18, -44, 'window'],
  /* wheat, long meadow, slope field */ [27, -20, 'gap'], [40, -52, 'window'], [52, -54, 'gate'], [38, 20, 'window'], [52, 18, 'gate'], [59, -12, 'gap'], [59, -34, 'window'], [80, -36, 'gap'], [91, -17, 'stile'], [78, 10, 'window'], [140, -34, 'gate'], [98, -14, 'gap'], [130, -10, 'gap'], [114, -9, 'window'],
  /* cow pastures */ [-144, 5, 'gate'], [-152, 40, 'gate'], [-128, 24, 'gap'], [-130, 40, 'window'], [-118, -4, 'gate'], [-104, -4, 'window'], [-112, 56, 'gap'], [-81, 28, 'stile'], [-80, 8, 'window'], [-96, 66, 'window'],
  /* flax, potatoes, garden of the inn */ [-73, 18, 'gate'], [-78, 52, 'window'], [-62, 11, 'gap'], [-66, 80, 'window'], [-57, 81, 'gate'], [-45, 36, 'gap'], [-49, 64, 'window'], [-38, 7, 'stile'], [-19, 24, 'gap'], [-27, 42, 'window'], [-41, 66, 'window'], [-11, 52, 'gap'], [6, 46, 'stile'], [-6, 71, 'gap'],
  /* beans, peas */ [16, 46, 'gap'], [36, 27, 'window'], [54, 26, 'gate'], [28, 61, 'window'], [48, 54, 'gap'], [64, 38, 'gap'], [76, 19, 'gap'], [100, 26, 'stile'], [78, 48, 'window'],
  /* eastern fields */ [106, 18, 'gate'], [122, -4, 'window'], [118, 53, 'gap'], [139, 24, 'gap'], [138, 6, 'window'], [158, 1, 'gate'], [160, 30, 'gate'], [103, 42, 'window'],
  /* the dug-in field: it looks out on all sides */ [10, 73, 'gate'], [-4, 77, 'window'], [25, 69, 'window'], [-17, 102, 'breach'], [-15, 88, 'window'], [-16, 112, 'window'], [8, 124, 'stile'], [-4, 122, 'window'], [24, 122, 'window'], [39, 94, 'gap'], [38, 78, 'window'], [38, 108, 'window'],
  /* beside it, orchard */ [-36, 98, 'gap'], [-28, 84, 'gap'], [52, 60, 'gate'], [64, 82, 'gap'], [65, 100, 'window'], [100, 57, 'gate'], [80, 55, 'window'], [118, 60, 'gap'], [132, 84, 'gap'], [130, 70, 'window'], [98, 106, 'gap'], [80, 108, 'stile'], [116, 108, 'window'], [146, 47, 'gate'],
  /* mill */ [-84, 82, 'gate'], [-60, 100, 'gate'], [-121, 78, 'gap'], [-106, 69, 'stile'], [-72, 87, 'window'], [-148, 50, 'gate'],
];
/** Smooth line through the points, a corner about every metre. */
export function smooth(p: readonly XZ[], step = 1): [number, number][] { const o: [number, number][] = [], n = p.length, at = (i: number) => p[Math.max(0, Math.min(n - 1, i))]; for (let i = 0; i + 1 < n; i++) { const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2), m = Math.max(1, Math.round(Math.hypot(c[0] - b[0], c[1] - b[1]) / step)); for (let k = 0; k < m; k++) { const t = k / m, f = (q: 0 | 1) => 0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t * t * t); o.push([f(0), f(1)]); } } o.push([p[n - 1][0], p[n - 1][1]]); return o; }
export const away = (l: readonly (readonly number[])[], x: number, z: number) => { let d = 1e9; for (let i = 0; i + 1 < l.length; i++) { const [ax, az] = l[i], dx = l[i + 1][0] - ax, dz = l[i + 1][1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))); d = Math.min(d, Math.hypot(x - ax - dx * t, z - az - dz * t)); } return d; };
/** Houses and yards that stand where a bank would go: x, z, radius. No bank there. */
export const FREE: [number, number, number][] = [[0, 10, 18], [25, -3, 11.5], [-25, -6, 7], [-26, 23, 8], [24, 27, 7]];
/** Half the width of an opening. */ export const HALF: Record<Hole, number> = { gate: 2.3, gap: 2.0, breach: 1.3, stile: 0.95, window: 1.5 };
export interface Wall { id: string; rim: boolean; /** A corner about every metre. */ pts: [number, number][]; /** Which opening is here, if any. */ at: (number | -1)[] }
/** Line beside another one, off metres to its right (seen along the line, with south below). */
export const beside = (l: readonly (readonly number[])[], off: number) => l.map(([x, z], i) => { const a = l[Math.max(0, i - 1)], b = l[Math.min(l.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], d = Math.hypot(dx, dz) || 1; return [x - (dz / d) * off, z + (dx / d) * off] as [number, number]; });
/** From the middle of a lane to the crest of the bank beside it, and from the middle of the road. */ export const LANEWALL = 3.5, ROADWALL = 10;
export const curves = LANES.map((l) => ({ ...l, line: smooth(l.pts) })); export const road = smooth(ROUTE, 1);
let made: Wall[] | null = null;
/** All banks: along the lanes and the road, broken where another lane or the road goes through, and between the fields. */
export function walls(): Wall[] {
  if (made) return made; const out: Wall[] = [], cut = (id: string, rim: boolean, pts: [number, number][], shut: (x: number, z: number) => boolean) => { let run: [number, number][] = []; const end = () => { if (run.length > 3) out.push({ id, rim, pts: run, at: run.map(() => -1) }); run = []; }; for (const p of pts) if (shut(p[0], p[1])) end(); else run.push(p); end(); };
  const wet = smooth(BROOK), free = (x: number, z: number) => FREE.some(([a, b, r]) => Math.hypot(x - a, z - b) < r); const inn = (x: number, z: number) => x > EDGE[0] + 34 && x < EDGE[2] - 34;
  for (const l of curves) for (const s of [-1, 1]) cut(`lane ${l.id} ${s < 0 ? 'left' : 'right'}`, false, beside(l.line, s * LANEWALL), (x, z) => !inn(x, z) || away(road, x, z) < ROADWALL - 0.6 || free(x, z) || curves.some((o) => away(o.line, x, z) < LANEWALL - 0.35));
  for (const s of [-1, 1]) cut(`road ${s < 0 ? 'left' : 'right'}`, false, beside(road, s * ROADWALL), (x, z) => z < -143 || z > 141 || free(x, z) || away(wet, x, z) < 6 || curves.some((o) => away(o.line, x, z) < LANEWALL + 0.2));
  for (const w of WALLS) cut(w.id, !!w.rim, smooth(w.pts), (x, z) => away(road, x, z) < ROADWALL + 0.8 || away(wet, x, z) < 4 || free(x, z) || curves.some((o) => away(o.line, x, z) < LANEWALL + 0.6));
  HOLES.forEach(([x, z, k], n) => { let best: Wall | null = null, bi = 0, bd = 9; for (const w of out) w.pts.forEach((p, i) => { const d = Math.hypot(p[0] - x, p[1] - z); if (d < bd) { bd = d; best = w; bi = i; } }); if (!best) throw new Error('no wall for the ' + k + ' at ' + x + ', ' + z); const w = best as Wall, [cx, cz] = w.pts[bi]; w.pts.forEach((p, i) => { if (Math.hypot(p[0] - cx, p[1] - cz) <= HALF[k] + 0.4) w.at[i] = n; }); HOLES[n] = [cx, cz, k]; });
  return (made = out);
}
export type Crop = 'grass' | 'hay' | 'wheat' | 'roots' | 'yard' | 'wild';
/** The rooms: a spot inside, and what grows there. Everything between the same banks belongs to it. */
export const ROOMS: [string, number, number, Crop][] = [
  ['beet field', -80, -112, 'roots'], ['glider field', -10, -100, 'grass'], ['long hay', 105, -130, 'hay'], ['pasture', 160, -75, 'grass'], ['church hill', 100, -80, 'grass'],
  ['farm field', -148, -40, 'grass'], ['farm', -90, -30, 'yard'], ['paddock', -36, -30, 'grass'], ['triangle', 2, -40, 'wild'], ['wheat', 45, -20, 'wheat'], ['long meadow', 78, -18, 'grass'], ['slope', 135, -22, 'hay'],
  ['cow pasture', -148, 24, 'grass'], ['west field', -106, 26, 'hay'], ['flax', -62, 44, 'wheat'], ['potatoes', -32, 44, 'roots'], ['garden', -4, 50, 'roots'], ['beans', 40, 42, 'roots'], ['peas', 82, 34, 'grass'], ['east field', 122, 24, 'wheat'], ['east pasture', 154, 16, 'grass'],
  ['dug-in field', 10, 98, 'wild'], ['strip', -26, 100, 'grass'], ['willow field', 52, 90, 'grass'], ['orchard', 98, 80, 'grass'], ['far orchard', 152, 80, 'grass'], ['mill', -90, 92, 'yard'], ['water meadow', -150, 72, 'grass'],
];
/** Good ways to a flag: which one, how much it is wanted, then the places one passes (x, z and, on upper floors, the height). Without them everybody takes the lanes. */
export const WAYS: [string, number, ...(readonly [number, number, number?])[]][] = [
  /* farm: the lane behind it, the garden and the breach, the drive, the field and through the barn */ ['farm', 1, [-66, -72], [-94, -85], [-114, -80]], ['farm', 1.2, [-47, -34], [-68, -44], [-84, -48]], ['farm', 0.9, [-58, 8], [-84, -2], [-108, -12]], ['farm', 1.2, [-112, 10], [-142, -8], [-137, -30], [-126, -47]],
  /* mill: lane, water meadow, the road, the bed of the brook under the bridge, the far bank and the footbridge, the flax */ ['mill', 1, [-128, 50], [-104, 65], [-85, 80]], ['mill', 1, [-148, 50], [-140, 74], [-121, 78]], ['mill', 1, [-36, 98], [-60, 100]], ['mill', 1.5, [-20, 130], [-54, 112], [-68, 110]], ['mill', 1.2, [-46, 126], [-78, 119], [-96, 114.5]], ['mill', 1, [-73, 18], [-62, 50], [-57, 80]],
  /* glider field: along the ditch from the west and from the road, gates in the south, the stile in the north */ ['glider', 1.4, [-82, -112], [-57, -128], [-40, -122], [-14, -113]], ['glider', 1, [-28, -63], [-20, -84]], ['glider', 1, [22, -63], [14, -84]], ['glider', 1.4, [55, -72], [40, -84], [18, -90]], ['glider', 1.3, [85, -128], [64, -128], [30, -122]],
  /* crossroads: behind the inn, out of the potatoes, through the paddock, through the beans, the garden */ ['cross', 1.3, [59, -12], [40, -10], [30, 6]], ['cross', 1.3, [-45, 36], [-32, 34], [-19, 24]], ['cross', 1.2, [-47, -34], [-34, -12], [-16, 0]], ['cross', 1.2, [48, 53], [40, 38], [28, 20]], ['cross', 1.1, [-6, 71], [-4, 50], [0, 30]], ['cross', 1.1, [-14, -34], [2, -38], [6, -16]],
  /* church: the gate, from the road, over the long hay, out of the pasture */ ['church', 1, [104, -36], [104, -54]], ['church', 1.1, [55, -72], [70, -76], [86, -79]], ['church', 1.3, [85, -128], [104, -117], [106, -102]], ['church', 1.3, [158, -39], [152, -66], [138, -76], [130, -80]], ['church', 1, [69, -98], [84, -88]],
  /* dug-in field: gate, breach, the stile by the water, the field of willows */ ['clos', 0.9, [10, 72], [11, 84]], ['clos', 1.2, [-28, 84], [-26, 100], [-15, 102]], ['clos', 1.4, [-34, 122], [-10, 128], [8, 124]], ['clos', 1.2, [52, 60], [52, 90], [39, 94]], ['clos', 1.3, [60, 122], [30, 130], [8, 124]],
  /* orchard: gate, field of willows, the brook, the far orchard */ ['press', 1, [100, 57], [98, 66]], ['press', 1.1, [52, 60], [54, 80], [64, 82]], ['press', 1.4, [20, 132], [60, 118], [98, 112], [98, 104]], ['press', 1.2, [146, 47], [150, 68], [132, 84]], ['press', 1, [118, 60], [112, 74]],
];
