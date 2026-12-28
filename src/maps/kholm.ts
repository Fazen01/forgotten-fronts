import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import type { Species, Tree } from '../render/Forest';
import { Land, Things, noise, type Mark, type Pt } from './Land';
import { BIG as BIG0, type Post } from './honkajarvi';
import { snowBanks, type Bank } from './Trench';
/** Kholm on the river Lovat, late January 1942, in a snowstorm. The Germans hold the landing ground in the west, the Red Army comes from the collective farm in the east. The frozen river runs along the attack, straight through the town: on the ice one is fastest and has the least cover, so one waits for a gust. The old prison stands on the north bank nearer to the west, the church on the south bank nearer to the east; between them a broken bridge and a crashed supply plane on the ice. The map is the same for both when it is turned half round; only the houses differ. x = east, z = south. The plan behind it, with what was tried and why, is in plans/kholm. */
export const SIZE = 512, ICE = 0, EDGE = [-190, -136, 190, 136] as const;
export const FLAGS: Post[] = [{ id: 'landing', name: 'The Landing Ground', x: -112, z: -12, side: 'de' }, { id: 'prison', name: 'The Prison', x: -14, z: -72, side: 'none' }, { id: 'river', name: 'The Broken Bridge', x: 0, z: 0, side: 'none' }, { id: 'church', name: 'The Church', x: 14, z: 69, side: 'none' }, { id: 'farm', name: 'The Collective Farm', x: 112, z: 12, side: 'su' }];
export const BASES = { de: { x: -170, z: -6, yaw: -Math.PI / 2 }, su: { x: 170, z: 6, yaw: Math.PI / 2 } } as const;
type P2 = [number, number]; const turned = <T extends readonly [number, number, ...unknown[]]>(l: readonly T[]) => l.map(([x, z, ...o]) => [-x, -z, ...o] as unknown as T);
/** Height of the bridge deck and of the banks beside it. */ export const DECK = 4.7;
const FLOW: P2[] = [[-262, 56], [-190, 46], [-145, 36], [-105, 16], [-70, -10], [-38, -24], [0, 0]], RIVER: Pt[] = [...FLOW, ...turned(FLOW).reverse().slice(1)].map(([x, z]) => [x, z, { w: 11.5, b: 8 }]);
/** Across the river: the way the bridge runs, from the south bank to the north bank. */ export const OVER: P2 = [0.534, -0.845];
const ice = { y: 0.05 }, HALF = {
  start: [[-176, -5], [-152, -9], [-132, -12], [-112, -12]],
  street: [[-112, -12], [-94, -29], [-75, -50], [-61, -75], [-35, -93], [0, -98], [30, -88], [55, -67], [75, -47], [90, -36], [98.5, -28, ice], [110.5, -5, ice], [113, 4], [112, 12]],
  bridge: [[13, -96], [16, -76], [15.5, -52], [13, -34], [13.5, -21.4, { y: DECK }]],
  river: [[-104, 14, ice], [-70, -11, ice], [-38, -25, ice], [-8, -8, ice]],
} satisfies Record<string, Pt[]>;
export type RoadName = `${keyof typeof HALF}${'N' | 'S'}`;
export const ROADS = Object.fromEntries(Object.entries(HALF).flatMap(([k, p]) => [[k + 'N', p as Pt[]], [k + 'S', turned(p as Pt[])]])) as Record<RoadName, Pt[]>;
/** Lanes dug into the deep snow, the snow heaped up on both sides: one walks in them unseen. */
const LANES_N: P2[][] = [
  [[-62, -41], [-48, -48], [-36, -49], [-22, -45], [-10, -38], [2, -32]], // along the top of the bank, in front of the prison
  [[-50, -76], [-42, -64], [-36, -49]], // from the street through the prison's yard down to it
  [[-106, -30], [-109, -48], [-103, -66], [-92, -84], [-78, -98], [-66, -110], [-46, -121], [-22, -128], [6, -124]], // behind the town
  [[9.5, -72], [8.5, -58], [5, -46], [2, -32]], // from the prison to the bridge
  [[24, -56], [36, -52], [46, -40], [45, -26], [52, -12]], // through the yards in the north-east
  [[32, -106], [50, -104], [66, -88], [86, -72], [99, -58], [107, -42]],
];
export const LANES: P2[][] = [...LANES_N, ...LANES_N.map((l) => turned(l))];
/** Houses: name, x, z, which way the front looks (x, z), radius of the level ground; then the yard behind: how far it reaches to the left, right and back, and where its fence is open, metres along it. */
type House = [string, number, number, number, number, number, ([number, number, number, number[]] | 0)?, 'hurt'?];
const HOUSES_N: House[] = [
  ['vankila', -14, -72, 0, -1, 17],
  ['talo', -94, -50, 0.78, 0.63, 9, [10, 10, 15, [16, 38]]], ['torppa', -71, -37, -0.78, -0.63, 6.5], ['makasiini', -80, -71, 0.87, 0.49, 9], ['pirtti', -57, -56, -0.87, -0.49, 7.5, [8, 9, 11, [14, 30]]], ['farmhouse', -56, -97, 0.57, 0.82, 8, [9, 11, 13, [5, 24, 38]]], ['koulu', -18, -112, 0.14, 1, 10.5, [12, 12, 11, [18, 40]]],
  ['kauppa', 20, -107, -0.3, 0.95, 8, [8, 9, 11, [12, 32]]], ['pirtti', 52, -88, -0.65, 0.76, 7.5, [8, 9, 12, [8, 30]]], ['cabin', 35, -67, 0.65, -0.76, 6, [7, 7, 9, [6, 20]]], ['talo', 76, -67, -0.7, 0.7, 9, [10, 10, 12, [14, 36]]], ['torppa', 57, -48, 0.7, -0.7, 6, [7, 7, 10, [6, 20]]], ['farmhouse', 31, -36, -1, 0.1, 8, [8, 8, 11, [16, 30]]], ['cabin', 62, -22, -0.3, -1, 6, [7, 7, 9, [6, 24]]], ['sauna', 38, -12, -0.5, 1, 4.5],
];
const HOUSES_S: Partial<Record<number, string>> = { 1: 'farmhouse', 3: 'barn', 5: 'talo', 7: 'pirtti', 8: 'torppa', 10: 'makasiini', 11: 'cabin', 12: 'torppa', 13: 'savusauna', 14: 'aitta' };
/** A few decimetres more, so that a doorway does not fall between two squares of the grid the bots find their way on. */
const NUDGE: Partial<Record<number, P2>> = { 1: [0.25, 0.25], 4: [0.5, 0], 17: [0.25, 0.25], 20: [0.25, 0], 21: [0.5, 0], 23: [0, 0.5], 28: [0, 0.25], 31: [0, 0.5] };
export const HOUSES: House[] = ([...HOUSES_N, ...HOUSES_N.map(([n, x, z, a, b, k, y, h], i): House => (i ? [HOUSES_S[i] ?? n, -x, -z, -a, -b, k, y, h] : ['kirkko', 14, 69, 0, 1, 19.5])),
  // the landing ground
  ['lato', -128, -40, 0.6, 1, 4.6],
  // the collective farm
  ['barn', 119, 32.5, -0.1, -1, 8.5], ['navetta', 148, 24.5, 0, -1, 13], ['woodshed', 131, 37, -0.2, -1, 4]] as House[]).map(([n, x, z, ...o], i) => [n, x + (NUDGE[i]?.[0] ?? 0), z + (NUDGE[i]?.[1] ?? 0), ...o]);
/** Fences and walls between the yards, higher than a man, corner by corner. They stop where a road or a lane goes through. */
const PLANKS_N: P2[][] = [[[-65, -44], [-61, -50]], [[-48, -84], [-41, -80]], [[-39, -84], [-39, -64]], [[-26, -58], [-4, -58]], [[9, -90], [9, -76]], [[22, -80], [22, -66]], [[21, -52], [20, -44]], [[46, -60], [52, -56]], [[66, -38], [76, -36]], [[50, -30], [47, -34]], [[42, -76], [47, -71]], [[84, -56], [91, -50]], [[-90, -62], [-86, -66]], [[-72, -86], [-67, -92]], [[-38, -108], [-32, -110]], [[4, -110], [10, -108]], [[70, -30], [76, -24]]];
/** Walls of snow blocks: x, z, turn. Too high to look over. They stop a rifle bullet, but not for ever: every hit eats away at them. */
const BLOCKS_N: [number, number, number][] = [[-98, -14, 1.4], [-95.5, -5, 1.7], [-118, -28, 0.2], [-124, 2, 0.1], [-104, 4, 0.5], [-145, -33.5, 1.5], [-88, -22, 0.8], [-128, -30, 0.9], [-136, -4, 1.4], [-109, -38, 0.4], [-142, -14, 1.3], [-137, -17, 0.5], [-146, 2, 1.6], [-120, 10, 0.3], [-98, 6, 1.2], [-150, -17, 0.6], [-38, -86, 0.6], [10, -66, 1.5], [22, -58, 1.4], [18, -90, 0.4], [8, -42, 0.6], [22, -30, 1.4], [40, -96, 0.9], [66, -64, 0.8], [86, -42, 1.2], [24, -20, 0.6], [-52, -36, 0.5], [-20, -38, -0.4], [47.5, -13.5, 0.2], [70, -14, 0.9], [-84, -40, 0.7], [-68, -70, 1.1], [-88, 12, 1.2], [-74, -12, 0.2], [-58, -14, 1], [-40.5, -27, 1.4], [-28, -22, 1.2], [-8, -14, 0.1]];
/** Snow walls round the church: one screens the west door, the others the way in from the farm. */
const YARD: [number, number, number][] = [[4, 69, 1.57], [27.5, 51.5, 0.15], [34.5, 56, -0.35]];
/** Low walls to shoot over. */
const LOW_N: [number, number, number][] = [[-92, -18, 1.3], [-108, -24, 0.3], [-116, 4, 0.2], [-134, -12.5, 1.5], [-138, 6, 1.2], [-106, -14, 1.5], [-100, -22, 0.7], [-50, -68, 1.2], [-44, -90, 0.6], [-28, -90, 0.2], [-4, -90, -0.1], [-12, -45, -0.5], [9, -30, -0.5], [26, -24, 0.7], [44, -82, 0.7], [70, -52, 0.8], [66, -10, 0.3], [-70, -26, 0.6], [12, -56, 1.5], [-78, 0, 1], [-64, -22, 1.4], [-34, -12, 0.4], [1.5, 11, -0.6]];
/** Machine gun nests: x, z, which way they look (x, z). */
const NESTS_N: [number, number, number, number][] = [[-86, -8, 1, 0.3], [-43.5, -44, 0.5, 1], [-3, -29, 0.4, 1], [46, -4, -0.6, 1], [-3.5, -103.5, 1, 0.5], [68, -58, -0.8, 0.6]];
export const NESTS = [...NESTS_N, ...NESTS_N.map(([x, z, a, b]): [number, number, number, number] => [-x, -z, -a, -b])];
/** Ice that the frost pushed up, and drifts: x, z, half length, half width, height, turn. */
const DRIFTS_N: [number, number, number, number, number, number][] = [[-90, 6, 5, 2.4, 1.7, 0.5], [-82, -4, 5, 2.5, 1.7, -0.9], [-66, -6, 5, 2.4, 1.6, 0.6], [-60, -20, 5, 2.5, 1.7, -0.3], [-36, -17, 5, 2.4, 1.6, 0.2], [-30, -29, 4.6, 2.4, 1.6, 1.1], [-18, -4, 4.4, 2.3, 1.5, -0.6], [-116, 18, 6, 2.6, 1.8, 0.7]];
export const DRIFTS = [...DRIFTS_N, ...DRIFTS_N.map(([x, z, l, w, h, a]): typeof DRIFTS_N[number] => [-x, -z, l, w, h, a])];
/** Shell holes: x, z, radius, depth. */
const HOLES_N: [number, number, number, number][] = [[-87, -37.5, 2.6, 1], [-68, -60, 2.4, 0.8], [-69.5, -44.5, 2.4, 0.9], [-41.6, -56, 2.4, 0.9], [-36, -80, 2.6, 0.9], [10, -48, 2.6, 1], [-12, -52, 2.4, 0.9], [23, -48, 2.4, 0.9], [44, -66, 2.4, 0.9], [66, -76, 2.6, 1], [86, -58, 2.6, 1], [53.5, -34, 2.4, 0.9], [-119.5, -3, 3, 1.1], [-103, -19.5, 2.6, 1], [-132, -32, 2.8, 1], [-140, -10, 2.8, 1], [-126, 6, 2.6, 1], [-147, -8, 2.4, 0.9], [-94, 2, 2.4, 0.9], [-108, -58, 2.6, 1], [-84, -90, 2.6, 1], [6, -116, 2.6, 1], [92, -72, 2.6, 1], [-25.5, -86, 2.2, 0.8]];
export const HOLES = [...HOLES_N, ...HOLES_N.map(([x, z, r, d]): [number, number, number, number] => [-x, -z, r, d])];
const dist = (x: number, z: number, a: number, b: number, rx = 1, rz = rx) => Math.hypot((x - a) / rx, (z - b) / rz), bell = (x: number, z: number, a: number, b: number, rx: number, rz = rx) => Math.exp(-(dist(x, z, a, b, rx, rz) ** 2));
/** How far trees and rocks keep from the middle of a big thing. */
export const BIG: Record<string, number> = { ...BIG0, zabor: 1.8, lumimuuri: 1.8, lumimuuri_b: 1.8, proomu: 9, vankila: 15, kirkko: 19, talo: 9, kauppa: 8, pirtti: 8, torppa: 6, aitta: 5.5, makasiini: 9, paja: 5.5, savusauna: 5, lato: 4.6, koulu: 11, navetta: 14, liitokone: 12, junkers_a: 14, junkers_b: 8, silta: 25 };
export interface MapData { land: Land; things: Things; roads: Record<RoadName, Mark[]>; poles: P2[][]; trees: Tree[]; banks: Bank[] }
let made: MapData | null = null;
export function kholm(): MapData {
  if (made) return made; const land = new Land(SIZE), r = new Rng(1942), things = new Things(land, r), T = things.add.bind(things), F = Things.face, put = things.put.bind(things), row = things.row.bind(things);
  // ---------------------------------------------------------------- land
  land.each((x, z, i) => {
    let y = 5.3 + 1.1 * noise(x / 62, z / 62, 1) + 0.6 * noise(x / 24, z / 24, 2); const toward = (a: number, b: number, rx: number, rz: number, v: number) => { y += (v - y) * smoothstep(1.35, 0.7, dist(x, z, a, b, rx, rz)); };
    for (const q of [1, -1]) { toward(-114 * q, -14 * q, 32, 26, 5.2); toward(BASES.de.x * q, BASES.de.z * q, 26, 24, 5.6); toward(OVER[0] * 26 * q, OVER[1] * 26 * q, 12, 12, DECK);  y += 2 * bell(x, z, -14 * q, -74 * q, 28, 20) + 2.6 * bell(x, z, -140 * q, -40 * q, 20, 14) + 2.2 * bell(x, z, -142 * q, 14 * q, 14, 10) + 1.6 * bell(x, z, 64 * q, -66 * q, 26, 18); } // low rises hide the starts
    const n = 5 * noise(x / 26, z / 26, 6), e = 1 - (1 - smoothstep(186, 236, Math.abs(x) + n)) * (1 - smoothstep(122, 168, Math.abs(z) + n)); land.h[i] = y + e * (12 + 5 * noise(x / 30, z / 30, 7)) + 0.24 * noise(x / 9, z / 9, 3) + 0.06 * noise(x / 2.7, z / 2.7, 5);
  });
  for (const [, x, z, , , k] of HOUSES) land.pad(x, z, k, 0, k > 12 ? 0.5 : 0.8); for (const b of [BASES.de, BASES.su]) land.pad(b.x, b.z, 18, 0, 0.8); for (const [x, z] of NESTS) land.pad(x, z, 2.4);
  const roads = {} as Record<RoadName, Mark[]>, road = (n: RoadName, half: number, banks: number, grade = 0.16) => { roads[n] = land.road(ROADS[n], { half, banks, grade, soft: 4.5, clear: 2, surface: 1 }); };
  for (const n of ['streetN', 'streetS'] as const) road(n, 2.7, 0.5); for (const n of ['startN', 'startS', 'bridgeN', 'bridgeS'] as const) road(n, 2.5, 0.4); land.river(RIVER, ICE); for (const n of ['streetN', 'streetS'] as const) road(n, 2.7, 0.3, 0.3); for (const n of ['riverN', 'riverS'] as const) road(n, 1.8, 0, 0.3);
  const heap = (l: P2[]) => { const s = l.length; land.each((x, z, i) => { if (land.paved(i) || land.wet[i]) return; let d = 1e9; for (let q = 0; q + 1 < s; q++) { const [ax, az] = l[q], dx = l[q + 1][0] - ax, dz = l[q + 1][1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz))); d = Math.min(d, Math.hypot(x - ax - dx * t, z - az - dz * t)); } if (d < 5) land.h[i] += 0.55 * smoothstep(4.6, 3, d) * smoothstep(1.5, 2.5, d); }); }; for (const l of LANES) { heap(l); land.gully(l, 1.2, 0.95, 1.6); }
  land.soften(); for (const [x, z] of NESTS) land.pad(x, z, 2.5, 0, 0.5);
  /* stacked blocks stand level: on a slope somebody first dug out a little terrace */ for (const [a, b] of [...[...BLOCKS_N, ...LOW_N].flatMap(([x, z]) => [[x, z], [-x, -z]]), ...YARD]) { const d = 1.7, tilt = Math.hypot(land.height(a + d, b) - land.height(a - d, b), land.height(a, b + d) - land.height(a, b - d)) / (2 * d); if (tilt > 0.15) land.pad(a, b, 2.1, 0, 0.8); } for (const d of DRIFTS) land.bump(...d); for (const h of HOLES) land.crater(...h);
  // ---------------------------------------------------------------- houses, yards, the river
  const lane = (x: number, z: number) => LANES.some((l) => l.some(([ax, az], q) => { if (q + 1 >= l.length) return false; const dx = l[q + 1][0] - ax, dz = l[q + 1][1] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz))); return Math.hypot(x - ax - dx * t, z - az - dz * t) < 2.6; })), skip = (x: number, z: number) => lane(x, z) || [[0, 0], [1.2, 0], [-1.2, 0], [0, 1.2], [0, -1.2]].some(([a, b]) => land.paved(land.index(x + a, z + b)));
  for (const [n, x, z, a, b, , yard, hurt] of HOUSES) { T(n, x, z, F(a, b), { hurt: !!hurt }); if (!yard) continue; const [l, q, back, gaps] = yard, L = Math.hypot(a, b), f = [a / L, b / L], at = (u: number, v: number): P2 => [x + f[1] * u + f[0] * v, z - f[0] * u + f[1] * v], c = [at(-l, 1), at(-l, -back), at(q, -back), at(q, 1)]; let s0 = 0; for (let i = 0; i < 3; i++) { const [ax, az] = c[i], [bx, bz] = c[i + 1], d = Math.hypot(bx - ax, bz - az), k0 = s0; row('zabor', [c[i], c[i + 1]], 3, { skip: (px, pz) => skip(px, pz) || gaps.some((g) => Math.abs(g - k0 - Math.hypot(px - ax, pz - az)) < 1.6) }); s0 += d; } }
  for (const [x, z, a, b] of NESTS) T('nest', x, z, F(a, b)); /* the churchyard: the church stands with its narrow side to the enemy and needs what the broad prison has by itself */ row('stonewall', [[0.5, 60], [0.5, 72]], 4); row('stonewall', [[0.5, 77], [0.5, 85]], 4); row('stonewall', [[28, 57.5], [32, 57.5]], 4); for (const [x, z, a] of YARD) T('lumimuuri', x, z, a); for (const q of [1, -1]) { for (const l of PLANKS_N) row('zabor', q > 0 ? l : turned(l), 3, { skip }); for (const [x, z, a] of BLOCKS_N) T('lumimuuri', x * q, z * q, a); for (const [x, z, a] of LOW_N) T('lumimuuri_b', x * q, z * q, a); }
  T('proomu', -50, -24, 0.35, { y: ICE }); T('proomu', 50, 24, 0.35, { y: ICE }); T('junkers_a', -20, -13, -0.55, { y: ICE }); T('junkers_b', 20, 13, 0.3, { y: ICE }); for (const q of [1, -1]) T('silta', OVER[0] * 11.5 * q, OVER[1] * 11.5 * q, F(-OVER[0] * q, -OVER[1] * q), { y: ICE });
  for (const q of [1, -1]) T('paalut', OVER[0] * 1.6 * q + OVER[1] * 3.4, OVER[1] * 1.6 * q - OVER[0] * 3.4, F(OVER[0], OVER[1]), { y: ICE });
  T('liitokone', -122, -20, 0.9); T('liitokone', -104, -4, 2.3); dress({ T, F, put, row, things });
  // ---------------------------------------------------------------- telegraph line along the main road: the way home in the storm
  const line = (m: Mark[], off: number, from: number, to: number) => { const out: P2[] = []; for (let i = from; i <= Math.min(m.length - 4, to); i += 27) { const a = m[i], b = m[i + 3], l = Math.hypot(b.x - a.x, b.z - a.z); out.push([a.x - ((b.z - a.z) / l) * off, a.z + ((b.x - a.x) / l) * off]); } return out; }, poles = [line(roads.streetN, 4.6, 6, 999), line(roads.streetS, 4.6, 6, 999)];
  // ---------------------------------------------------------------- forest
  const solid = (x: number, z: number, pad: number) => things.items.some((t) => { const k = BIG[t.n] ?? 2.2; return Math.abs(t.x - x) < k + pad && Math.abs(t.z - z) < k + pad; }), onPole = (x: number, z: number) => poles.some((p) => p.some(([a, b]) => Math.hypot(a - x, b - z) < 2.2));
  const wood = (x: number, z: number) => { const i = land.index(x, z), o = land.open[i]; if (o >= 1 || land.wet[i]) return 0; const n = noise(x / 17, z / 17, 8), rim = Math.max(smoothstep(106, 124, Math.abs(z) + 9 * n), smoothstep(150, 172, Math.abs(x) + 8 * n) * smoothstep(24, 40, dist(x, z, Math.sign(x) * 170, Math.sign(x) * 6)));
    let d = 0.92 * rim * (0.75 + 0.5 * noise(x / 11, z / 11, 9)); for (const s of [1, -1]) for (const [a, b, rx, rz, v] of [[-140, -42, 18, 11, 0.85], [-142, 16, 12, 8, 0.7], [-124, -66, 15, 16, 0.8], [-94, -112, 18, 9, 0.8], [104, -84, 16, 14, 0.8], [74, -112, 24, 9, 0.8], [138, -66, 16, 16, 0.85], [78, -6, 6, 5, 0.6], [134, -92, 22, 15, 0.75], [152, -44, 15, 12, 0.75], [122, -48, 7, 6, 0.55], [172, -78, 14, 22, 0.8], [118, -112, 16, 12, 0.85], [-150, -72, 16, 14, 0.75], [-128, -92, 14, 12, 0.75], [-164, -38, 12, 8, 0.6]]) d = Math.max(d, v * smoothstep(1.15, 0.72, dist(x, z, a * s, b * s, rx, rz) + 0.22 * n)); return Math.max(d, 0.05) * (1 - o); };
  const trees: Tree[] = [], C = 3.5, N = Math.floor(SIZE / C); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = (i + r.range(0.08, 0.92)) * C - SIZE / 2, z = (j + r.range(0.08, 0.92)) * C - SIZE / 2, a = r.next(), b = r.next(), u = r.next(), s = r.range(0.78, 1.2), t = r.range(0, 6.28); if (Math.max(Math.abs(x), Math.abs(z)) > SIZE / 2 - 4 || Math.abs(z) > 196 || Math.abs(Math.abs(z) - EDGE[3]) < 1.2 || Math.abs(Math.abs(x) - EDGE[2]) < 1.2) continue; const w = wood(x, z); if (a > w * 0.62 || solid(x, z, 1.6) || onPole(x, z)) continue; const kind: Species = b < (w < 0.1 ? 0.85 : 0.07) ? 'birchA' : u < 0.36 ? 'spruceA' : u < 0.62 ? 'spruceB' : u < 0.76 ? 'pineA' : 'spruceC'; trees.push({ x, y: land.height(x, z) - 0.08, z, kind, scale: s, rot: t }); }
  // ---------------------------------------------------------------- rocks, stumps, bushes, reeds
  const byTree = (x: number, z: number, d: number) => trees.some((t) => Math.abs(t.x - x) < d && Math.abs(t.z - z) < d), paved = (x: number, z: number) => land.surf[land.index(x, z)] === 1, free = (x: number, z: number, d: number) => !solid(x, z, d) && !byTree(x, z, d * 0.7) && !onPole(x, z) && land.open[land.index(x, z)] < 0.5 && ![[0, 0], [2, 0], [-2, 0], [0, 2], [0, -2]].some(([a, b]) => paved(x + a, z + b)) && !land.wet[land.index(x, z)] && land.surf[land.index(x, z)] !== 3;
  const sow = (n: string[], count: number, d: number, size: [number, number], where: (x: number, z: number) => number, gap = 0) => { let k = 0; for (let t = 0; t < count * 30 && k < count; t++) { const x = r.range(-196, 196), z = r.range(-150, 150); if (r.next() > where(x, z) || !free(x, z, d) || (gap && things.stones.some((s) => Math.hypot(s.x - x, s.z - z) < gap))) continue; things.stone(r.pick(n), x, z, r.range(...size)); k++; } };
  const bank = (x: number, z: number) => smoothstep(0.6, 1.6, land.height(x, z)) * smoothstep(5, 3, land.height(x, z)), away = (x: number, z: number) => (Math.abs(Math.abs(x) - 170) < 22 && Math.abs(z) < 40 ? 0 : 1);
  sow(['rockA', 'rockB', 'rockC'], 70, 1.4, [0.8, 1.6], (x, z) => away(x, z) * (0.12 + bank(x, z)), 7); sow(['stump'], 40, 0.8, [0.8, 1.2], (x, z) => 0.1 + 0.9 * Math.min(1, wood(x, z) * 2), 4); sow(['snagA', 'snagB', 'snagC'], 34, 1, [0.8, 1.1], (x, z) => (Math.abs(x) < 100 && Math.abs(z) < 100 ? 0.6 : 0.1), 9); sow(['shrub'], 190, 0.8, [0.8, 1.4], (x, z) => away(x, z) * (0.25 + 0.75 * bank(x, z)), 3);
  for (let t = 0, k = 0; t < 16000 && k < 260; t++) { const x = r.range(-170, 170), z = r.range(-60, 60), y = land.height(x, z); if (noise(x / 7, z / 7, 31) < 0.1 || y < 0.03 || y > 1 || paved(x, z) || solid(x, z, 0.4) || land.surf[land.index(x, z)] === 3) continue; things.stone('grass', x, z, r.range(0.8, 1.4)); k++; }
  const top = (x: number, z: number) => land.height(x, z); void snowBanks; void top;
  // fences that would run through something else
  for (const [x, z] of [[62, 48.5], [22, -75.8], [-22, 73], [64, 45.5], [-12.5, 109.9], /* these left a gap beside an open gate that was too narrow for a man */ [52.6, 62.7], [-52.1, -62.7]]) things.items.splice(0, things.items.length, ...things.items.filter((t) => t.n !== 'zabor' || Math.hypot(t.x - x, t.z - z) > 1.2));
  // no two fences and snow walls in a row are quite the same
  const odd = (x: number, z: number) => { const v = Math.sin(x * 12.9898 + z * 78.233) * 43758.5453; return v - Math.floor(v); }; for (const t of things.items) { const u = odd(t.x, t.z); if (t.n === 'zabor') t.n = u < 0.62 ? 'zabor' : u < 0.84 ? 'zabor_b' : 'zabor_c'; else if (t.n === 'lumimuuri' && u < 0.35) t.n = 'lumimuuri_c'; if ((t.n.startsWith('zabor') || t.n.startsWith('lumimuuri')) && odd(t.z, t.x) < 0.5) t.yaw += Math.PI; }
  return (made = { land, things, roads, poles, trees, banks: [] });
}
interface Hand { T: Things['add']; F: typeof Things.face; put: Things['put']; row: Things['row']; things: Things }
/** Everything that stands about between the houses. */
function dress({ F, put, things }: Hand) {
  const both = (n: string, l: [number, number, number][]) => put(n, [...l, ...l.map(([x, z, a]): [number, number, number] => [-x, -z, a + Math.PI])]);
  both('woodpile', [[-83.5, -57, 0.7], [-44.5, -61.5, 1], [26, -44, 1.5], [66, -50, 0.8], [42, -88, 0.6]]); both('sandbags', [[-80, -46, 0.9], [-66, -80, 0.6], [-22, -88, 0.1], [22, -92, 0.6], [48, -72, 0.8], [-14, -34, -0.6], [16, -24, 0.4]]); both('kniferest', [[-88, -30, 0.7], [-10, -96, 1.5], [70, -50, 0.8], [14, -62, 0.1]]); both('sleigh', [[-64, -90, 0.5], [40, -44, 1.4], [-24, -20, 0.2]]); both('logpile', [[-84, -84, 0.5], [74, -40, 0.4]]); both('haystack', [[-104, -76, 0], [92, -62, 1], [60, -98, 0.4]]); both('crate_supply', [[-70, -64, 0.4], [-34, -104, 1], [-10, 23, 0.5]]); put('crate_supply', [[-28, -80, 0.4], [1, 75, 1]]); both('rowboat', [[-68, -22, 0.6]]);
  put('concrete', [[-68, -56, 0.9], [68, 56, 0.9]]); put('well', [[-62, -40.5, 0.4], [62.5, 42, 0.4], [-33, -55, 0]]); put('truck_snowed', [[-30, -96.5, F(1, 0.2)]]); put('truck_burnt', [[18.8, -74, F(0.2, 1)]]); put('truck_shot', [[30, 96.5, F(-1, -0.2)]]); put('truck_repair', [[-18.8, 74, F(0.2, -1)]]);
  { const g = ['grave_wood', 'grave_iron', 'grave_wood', 'grave_stone']; for (let i = 0; i < 24; i++) things.add(g[(i * 7) % 4], 34 + (i % 4) * 2.6 + (i % 3) * 0.2, 64 + Math.floor(i / 4) * 2.7, Math.PI / 2 + Math.sin(i * 5) * 0.12); }
  // signs, lamps, poles with straw along the ways over the ice, supplies that came down by parachute
  put('opaste_a', [[-115, -16.8, F(-1, 0.1)]]); put('opaste_c', [[119, 17.5, F(1, -0.1)]]); put('opaste_b', [[-91.5, -27, F(-0.7, 0.7)], [18, -92, F(0.2, 1)]]); put('opaste_d', [[-31, -89.5, F(-1, 0.3)], [-16, 91.5, F(-1, -0.3)]]); put('opaste_e', [[110.5, 23, F(1, 0.2)], [-44, 112, F(0.4, -1)], [44, -112, F(-0.4, 1)]]); put('portti', [[131.5, 7, F(1, 0)]]);
  both('pylvas', [[-79.5, -40.5, 0.8], [-57.5, -84, 0.2], [-12.5, -101.5, 3.1], [27, -92.5, 2.8], [65, -53, 2.4], [16.5, -58, 1.6]]); both('viitta', [[-101, 9.5, 0], [-92, 5.5, 1], [-77, -3.5, 2], [-61, -11.5, 3], [-45, -18.5, 1.4], [-30, -18.5, 0.4], [-9.5, -15, 0.8], [-149, -5.5, 0], [-134.3, -9, 2], [-161, -4.5, 1]]);
  put('sailio', [[-134, -24, 0.7], [-92.5, -12.5, 2.2], [-66, -28.5, 1.1], [-30, -57, 2.6], [36, 46, 0.4], [-88, 24, 4]]); put('sailio_b', [[-113.5, -4, 0.5], [-114.8, -3, 0.8], [-28, -5.5, 1.4], [4, -60, 2]]);
  both('jaat', [[-54, -8.5, 0.8], [-97, 9, 2.1], [-7, -9.5, 0.5], [-39, -31.5, 2.7]]); both('jaat_b', [[-71, -18.5, 0.6], [-32, -8.8, 1.9], [-12, 6.5, 2.6], [-46, -14.5, 0.1]]);
  // the landing ground, the farm, the starts
  put('crate_supply', [[-116, -6, 0.4], [-117.3, -5.2, 1], [-110, -20, 0.7]]); put('fueldrum', [[-129, -8], [-129.8, -7.2], [-128.6, -6.6]]); put('campfire', [[-131.5, -3.5, 0]]); put('maptable', [[-125.4, -9.5, 0.4]]); put('sandbags', [[-104, -14, 1.4], [-108, 4, 0.3], [-118, 6, 0.2], [104, 14, 1.4], [108, -4, 0.3], [118, -6, 0.2]]);
  put('trough', [[118, 22, 0.1], [133, 10, 1.5]]); put('fueldrum', [[129, 18], [129.8, 18.8]]); put('campfire', [[120, 14, 0]]); put('fieldkitchen', [[109, 18, 0.6]]); put('ammo_su', [[122.5, -8.5, F(-1, 0.2)]]); put('crate_ammo_su', [[113, 4, 0.4], [114.2, 3.4, 1]]); put('well', [[121, 6, 0.6]]); put('hayrack', [[102, 4, 0.4]]); put('haystack', [[135, -10.5, 1], [108, 26, 0.4]]);
  put('truck_snowed', [[-178, -18, F(1, 0.1)]]); put('crate_supply', [[-164, 6, 0.3], [-163, 7.4, 0.8]]); put('fueldrum', [[-180, 4], [-180.8, 4.8]]); put('campfire', [[-171, 8, 0]]); put('drums', [[-182, -2, 0.4]]); put('tent_su', [[172, 20, F(-1, -0.2)], [180, 14, F(-1, 0)], [182, -13, F(-1, 0.3)]]); put('truck_repair', [[178, -7, F(-1, 0.1)]]); put('crate_ammo_su', [[164, 19, 0.4]]); put('campfire', [[172, 13, 0]]); put('fieldkitchen', [[163, -6, 0.4]]); put('ammo_su', [[166, 22, F(-0.3, -1)]]);
}
