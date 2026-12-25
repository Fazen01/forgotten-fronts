import { clamp01, lerp, smoothstep } from '../core/math';
import type { Tree } from '../render/Forest';
import type { HulkAt } from '../vehicles/Hulks';
import type { Post } from './honkajarvi';
import { curve, noise } from './Land';
import { Town, type P2, type Square, type Street } from './Town';
import { dress } from './viipuri_dress';
/** Viipuri, June 1944, an evening after rain. The bay lies in the west with the castle on its island; the city wraps around it. The Finns come from the park in the north, the Soviets from the square in the south, and both sides are about equally far from the market in the middle. No street runs straight through: each one ends at a house, so nobody can see from one camp to the other. x = east, z = south. */
export const SIZE = 384;
export const EDGE = [-150, -152, 112, 152] as const;
export const BASES = { fi: { x: -26, z: -138, yaw: Math.PI }, su: { x: 36, z: 138, yaw: 0 } } as const;
export const FLAGS: Post[] = [{ id: 'castle', name: 'The Castle', x: -88.5, z: -14.5, side: 'fi' }, { id: 'print', name: 'The Printworks', x: 39, z: -91, side: 'fi' }, { id: 'market', name: 'Market Square', x: 23, z: -8.4, side: 'none' }, { id: 'harbour', name: 'The Harbour', x: -76, z: 86, side: 'su' }, { id: 'clock', name: 'The Clock Tower', x: 74, z: 78, side: 'su' }];
/** Yaw for a front that looks north, east, south, west. */
export const N = Math.PI, E = Math.PI / 2, S = 0, W = -Math.PI / 2;
export interface Put { n: string; x: number; z: number; yaw: number; y?: number; pitch?: number; roll?: number }
export interface Lot extends Put { /** Half its width and depth along its own front. */ hw: number; hd: number }
// ------------------------------------------------------------------ the houses: width along the street, depth, extra turn
const HOUSE: Record<string, [w: number, d: number, turn?: number]> = {
  talo_a: [14, 11], talo_b: [12.6, 10.4], talo_c: [16.4, 10], talo_d: [13, 10.6], talo_e: [8.2, 12, W], talo_g: [18, 11], talo_h: [9.4, 12.6], talo_k: [14.6, 14.6],
  kahvila: [12.4, 9.2], apteekki: [13.6, 11], pankki: [14.6, 12.4], kino: [20.4, 11.8], kirjapaino: [16.6, 11], kerrostalo: [15.4, 10.8], porttitalo: [13.6, 8.8], kauppias: [9.6, 13.4, W], halli: [27.6, 16.4], puutalo: [13.4, 9], tulli: [21.4, 10.8], makasiini: [14.8, 11.2], raunio: [13.4, 10.2],
  pihamuuri: [4, 0.4], pihamuuri2: [2, 0.4], pihaportti: [4.4, 0.7],
};
export const lots: Lot[] = [], burnt: (Lot & { char: number; gone: number; seed: number })[] = [];
/** Houses shoulder to shoulder from a toward b, all with their front on that line and the street to the right hand. A number leaves a gap. What is left over at the end is told by the test. */
function row(ax: number, az: number, bx: number, bz: number, list: (string | number)[]) {
  const l = Math.hypot(bx - ax, bz - az), dx = (bx - ax) / l, dz = (bz - az) / l, fx = -dz, fz = dx, yaw = Math.atan2(fx, fz); let s = 0;
  for (const q of list) { if (typeof q === 'number') { s += q; continue; } const [w, d, turn = 0] = HOUSE[q.split('@')[0]], back = d < 1 ? 0.5 : d / 2, lot: Lot = { n: q, x: ax + dx * (s + w / 2) - fx * back, z: az + dz * (s + w / 2) - fz * back, yaw: yaw + turn, hw: turn ? d / 2 : w / 2, hd: turn ? w / 2 : d / 2 }; if (q === 'raunio') burnt.push({ ...lot, char: 0, gone: 0, seed: burnt.length * 3 + 2 }); else lots.push(lot); s += w; }
  spare.push([list.join(' '), l - s]);
}
export const spare: [string, number][] = [];
const G = 'pihaportti', M4 = 'pihamuuri', M2 = 'pihamuuri2';
// the market square and what stands round it
row(-2.5, -24, 46, -24, ['pankki', 'talo_g', 'kerrostalo']); lots.push({ n: 'halli', x: 54.3, z: -10.4, yaw: W, hw: 13.8, hd: 8.2 }); row(46, 12.6, 46, 34, ['kino']); row(40.2, 24, 26.5, 24, ['apteekki']); row(13.1, 23.88, -8, 23.88, ['talo_d@okra', 'talo_e']); row(-8, 24, -8, -13.4, ['talo_c@rosa', 'kahvila', M2, G, M2]); row(-7.8, -13.4, -18.2, -13.4, [M4, G, M2]); lots.push({ n: 'pyoreatorni', x: 3, z: 13, yaw: W, hw: 7.5, hd: 7.5 });
// between the market and the quay
row(-30, -13.4, -30, 24, ['talo_e@harmaa', 'kerrostalo@rosa', 'talo_b@kelta']);
// south of it, down to the harbour street
row(-30, 29.2, -30, 73, ['talo_c', 'porttitalo', 'talo_b']); row(-19.4, 73, -1.1, 73, ['puutalo', G]); row(13.5, 73, 13.5, 36, ['talo_k', 0.6, 'raunio', G, M4]); row(-8.4, 29.2, -20, 29.2, ['talo_h', M2]);
row(26.5, 35, 26.5, 73.6, [G, 'kauppias', 0.4, 'talo_a@valko', 'talo_e@kelta']); row(38.6, 73, 43.8, 73, [G]); row(68.2, 12.6, 57.9, 12.6, ['talo_h']); row(55.6, 54, 68.2, 54, ['talo_b']); row(68.2, 43.4, 68.2, 25.3, ['puutalo@valko', G]); row(56, 73, 56, 54, ['talo_e@rosa', G, M4, M2]);
// north of it, up to the street with the printworks
row(68.2, -59, 53.6, -59, ['talo_k@kulta']); row(53.6, -59, -2.7, -59, [0.6, 'porttitalo', 'talo_b@harmaa', 'talo_c', 'talo_d@rosa']); row(68.2, -24.5, 68.2, -44.4, ['talo_b', G, M2]); row(-2.5, -48.4, -2.5, -36.4, [M2, G, M4]);
lots.push({ n: 'talo_k@sini', x: -22.7, z: -29.9, yaw: W, hw: 7.3, hd: 7.3 }, { n: 'talo_k', x: -22.7, z: -51.7, yaw: E, hw: 7.3, hd: 7.3 });
row(-30, -69, -8.6, -69, ['talo_c@harmaa', M4]); row(2.5, -69, 2.5, -107, ['talo_a', G, 'talo_b@rosa', M4]); row(-30, -112.6, -30, -79, ['talo_d@vihrea', 'talo_e@valko', G, M4]); row(2.5, -112.6, -17.2, -112.6, [M4, M2, 'porttitalo']);
row(15.5, -69, 62.2, -69, ['kirjapaino', G, 'talo_h', 1.4, 'talo_k@kulta']); row(62.2, -83.8, 62.2, -112.6, [G, 'kerrostalo@harmaa', M4]); row(15.5, -112.6, 15.5, -81.4, ['talo_b@vihrea', M4, G, 'talo_e']); row(50.6, -112.6, 27, -112.6, ['talo_c@valko', G]);
// the long row in the east that closes the city
row(69.8, -121, 69.8, -69, ['talo_e', 'talo_c@kelta', 'talo_b', 'talo_d@vihrea']); row(75.8, -69, 75.8, 45, ['talo_a@rosa', 'talo_e@kelta', 'talo_d', 'talo_g', 'talo_b@valko', 'kauppias', 'talo_c@harmaa', 'talo_e@rosa', 'talo_b@vihrea']);
// the old town round the clock tower
row(75.8, 54, 96, 54, ['puutalo', M4, M2]); row(96, 54, 96, 90, ['talo_h', 'puutalo@valko', 'talo_b@kelta']); row(97, 90, 65.6, 90, ['talo_c@rosa', 'talo_b']); lots.push({ n: 'kellotorni', x: 84, z: 70, yaw: S, hw: 3.9, hd: 3.9 });
// between the harbour street and the southern square
row(57.4, 83, 14.5, 83, ['puutalo@valko', 'porttitalo', 'talo_a@kelta']); row(14.5, 94.4, 14.5, 118, ['talo_d', G, M4]); row(57.4, 118, 57.4, 94.4, ['talo_b@rosa', G, M4]); row(25, 118, 47, 118, [M4, G, M4, 'talo_e']); row(66, 100.6, 66, 122, ['talo_d@harmaa', 'talo_e@kelta']);
row(1.5, 83, -30, 83, ['talo_c@kelta', 'talo_a']); row(1.5, 118, 1.5, 93, ['talo_b', G, 'talo_e@vihrea']); row(-30, 94.4, -30, 118, ['talo_e', G, 'talo_h']); row(-18, 118, -9, 118, [G, M4]);
// harbour: the customs house and two sheds
row(-55, 97, -78, 97, ['tulli']); /* where they stand to the decimetre matters: so their sliding doors fall right for the bots' paths */ row(-37.82, 97, -53, 97, ['makasiini']); row(-82.22, 97, -97.4, 97, ['makasiini']);
// far rows behind the two camps and the harbour: nobody gets there
row(76, 154, -52, 154, ['talo_a', 'talo_d@rosa', 4, 'talo_g', 'talo_b@kelta', 'talo_c', 5, 'talo_d', 'talo_b@harmaa', 'talo_e', 'talo_a@valko']); row(-50, -154, 86, -154, ['talo_b', 'talo_c@rosa', 6, 'talo_d@vihrea', 'talo_a', 'talo_b@valko', 5, 'talo_g', 'talo_c@harmaa', 'talo_d', 'talo_a@kelta']);
row(-50, 128, -112, 128, ['talo_b@vihrea', 'talo_d', 5, 'talo_e@kelta', 'talo_c@rosa']); row(69.8, -150, 69.8, -123, ['talo_d', 'talo_b@rosa']); row(66, 122, 66, 152, ['talo_c', 'talo_b']);
/** Some closed houses have blind sides, as they do where the neighbour stands wall to wall. Where such a side can be seen, the version for a street corner stands instead (its name ends in 2), with windows there too. */
export const blind = (h: Lot) => { const c = Math.cos(h.yaw), s = Math.sin(h.yaw), long = h.n.startsWith('talo_e'), half = long ? h.hd : h.hw, wide = long ? h.hw : h.hd, at = (u: number, v: number): [number, number] => (long ? [h.x + v * c + u * s, h.z - v * s + u * c] : [h.x + u * c + v * s, h.z - u * s + v * c]); const inside = (x: number, z: number) => lots.some((o) => { if (o === h || o.hd < 1) return false; const a = Math.cos(o.yaw), b = Math.sin(o.yaw), dx = x - o.x, dz = z - o.z; return Math.abs(dx * a - dz * b) < o.hw + 0.2 && Math.abs(dx * b + dz * a) < o.hd + 0.2; });
  return [-1, 1].filter((sg) => { let open = 0; for (const v of [-0.7, 0, 0.7]) if ([0.8, 2.4, 4.2].every((t) => !inside(...at(sg * (half + t), v * wide)))) open++; const [x, z] = at(sg * (half + 4), 0); return open > 1 && x > -118 && x < 104 && z > -156 && z < 156; }).length; };
for (const h of lots) if (/^talo_[abdeg](@|$)/.test(h.n) && blind(h)) h.n = h.n.replace(/^(talo_.)/, '$12');

// ------------------------------------------------------------------ water, streets, heights
const COAST: P2[] = [[-260, -260], [260, -260], [260, 260], [-260, 260], [-260, 88], [-150, 84], [-118, 78], [-106, 74], [-44, 74], [-44, -58], [-52, -64], [-74, -68.4], [-81, -68], [-92, -68], [-112, -76], [-150, -92], [-260, -100]];
const ISLE: P2[] = [[-61, -25], [-61, -11], [-59, 0], [-66, 9], [-84, 11.5], [-104, 10], [-118, 4], [-123, -10], [-122, -28], [-114, -41], [-100, -45], [-92, -45], [-81, -45], [-68, -40], [-61, -34]];
const SKERRY: P2[] = [[-98, 36], [-90, 33], [-82, 37], [-81, 44], [-88, 48], [-97, 45]];
/** The castle walls: lines through their middle, and how high the yard inside lies. */
export const CASTLE = { e: -69.3, w: -113.4, n: -35.2, s: -0.8, foot: 1.7, base: 2.15, yard: 4.2, gateE: -18, gateN: -86.4 };
const smooth = (p: P2[]): P2[] => curve(p).filter((_, i) => i % 3 === 0).map((m): P2 => [m.x, m.z]).concat([p[p.length - 1]]);
const STREETS: Street[] = [
  { pts: [[8, 126], [8, 84]], half: 4, walk: 2.5, rails: [0] }, { pts: smooth([[8, 86], [9, 81.4], [13.6, 78.2], [18.6, 74.6], [20, 69]]), half: 4, rails: [0] }, { pts: [[20, 70], [20, 24]], half: 4, walk: 2.5, rails: [0] }, { pts: smooth([[20, 25], [19.4, 16], [14.6, 6], [6, -7], [-4, -17], [-8.4, -26], [-9, -35]]), half: 3.4, rails: [0] }, { pts: [[-9, -34], [-9, -57]], half: 4, walk: 2.5, rails: [0] }, { pts: smooth([[-9, -56], [-7.6, -61.4], [-1, -64], [6, -65.6], [9, -72]]), half: 4, rails: [0] }, { pts: [[9, -71], [9, -126]], half: 4, walk: 2.5, rails: [0] },
  { pts: [[-35, 122], [-35, -117]], half: 3.2, walk: [0, 1.8] }, { pts: [[-36, 78], [56, 78]], half: 3.4, walk: 1.6 }, { pts: [[-35, -64], [72, -64]], half: 3.4, walk: 1.6 }, { pts: [[-8, -18], [-44, -18]], half: 3.2, walk: 1.4, stone: 'cobble' }, { pts: [[-35, 26.6], [-6, 26.6]], half: 2, walk: 0.6, stone: 'cobble' }, { pts: [[46, 8], [73, 8]], half: 3.2, walk: 1.4 },
  { pts: [[72, 58], [72, -60]], half: 2.6, walk: 1.2, stone: 'cobble' }, { pts: smooth([[72, -58], [71.6, -63.4], [67.6, -67.6], [66, -73]]), half: 2.6, stone: 'cobble' }, { pts: [[66, -72], [66, -117]], half: 2.6, walk: 1.2, stone: 'cobble' }, { pts: [[-35, -117], [66, -117]], half: 3, walk: 1.4 }, { pts: [[-35, 122.4], [61, 122.4]], half: 3, walk: 1.4 }, { pts: [[60.8, 86], [60.8, 122.4]], half: 2.4, walk: 0.8, stone: 'cobble' },
  { pts: smooth([[-36, -88], [-50, -86], [-66, -80], [-80, -76.5], [-86.4, -69]]), half: 2.4, stone: 'cobble' }, { pts: [[-61, -18], [-88, -18]], half: 2.4, stone: 'cobble' }, { pts: [[-86.4, -44], [-86.4, -20]], half: 2.2, stone: 'cobble' },
];
const SQUARES: Square[] = [{ poly: [[-8, -24], [46, -24], [46, 24], [-8, 24]], stone: 'sett', turn: 0.4 }, { poly: [[-15.5, -24], [-6, -24], [-6, -12.4], [-15.5, -12.4]], stone: 'sett', turn: 0.4 }, { poly: [[12, -12], [28, -12], [28, 4], [12, 4]], stone: 'slab', turn: 0.78 }, { poly: [[-104, 74], [-36, 74], [-36, 97], [-104, 97]], stone: 'cobble', turn: 0.1 }, { poly: [[-44, -58], [-37, -58], [-37, 76], [-44, 76]], stone: 'cobble' }, { poly: [[56, 54], [96, 54], [96, 90], [56, 90]], stone: 'cobble', turn: 0.9 }, { poly: [[62.4, -24], [69, -24], [69, 3.4], [62.4, 3.4]], stone: 'cobble' }];
/** The land without houses: flat at the bay, rising toward the east, highest at the clock tower. */
const hill = (x: number, z: number) => 1.75 + 2.1 * smoothstep(-28, 86, x) + 1.2 * Math.exp(-((x - 82) ** 2 + (z - 70) ** 2) / 2200) + 0.7 * smoothstep(-66, -118, z) * smoothstep(-40, 10, x) + 0.35 * smoothstep(84, 128, z) * smoothstep(-40, 0, x) + (x < -36 ? 1.6 * smoothstep(-84, -120, z) * smoothstep(-36, -60, x) + 1.1 * smoothstep(100, 130, z) : 0);
/** Inside the walls the ground is higher; two ramps lead up from the gates, and rubble fills the gap that was shot into the south wall. */
function isle(x: number, z: number) {
  const { e, w, n, s, foot, yard } = CASTLE, low = foot - 0.1 * clamp01((z - 2) / 6), inside = x < e - 0.2 && x > w + 0.2 && z > n - 0.3 && z < s - 0.7; let y = inside ? yard : low;
  if (inside) { const a = smoothstep(7.5, 4, Math.abs(z - CASTLE.gateE)) * smoothstep(-87, -72.5, x), b = smoothstep(7.5, 4, Math.abs(x - CASTLE.gateN)) * smoothstep(-19.5, -32.4, z); y = lerp(y, 2.13, Math.max(a, b)); /* the cellar of the hall: the step lies inside its thick walls */ if (x > -100.5 && x < -82.5 && z > -8.5) y = foot - 0.03; }
  if (Math.abs(x + 76.7) < 4.6) y = lerp(low, yard, smoothstep(7, -7, z)) * (z > -9 && z < 8 ? 1 : 0) + (z > -9 && z < 8 ? 0 : y); if (!inside && z > CASTLE.gateE - 7 && z < CASTLE.gateE + 7 && x > e - 0.2) y = lerp(2.13, 1.75, smoothstep(-66, -61.5, x)); if (!inside && Math.abs(x - CASTLE.gateN) < 7 && z < n) y = lerp(2.13, 1.75, smoothstep(-38.5, -43, z)); return y;
}
/** How far outside the footprint of a house a spot lies. */
export const beside = (h: Lot, x: number, z: number) => { const c = Math.cos(h.yaw), s = Math.sin(h.yaw), dx = x - h.x, dz = z - h.z, u = Math.abs(dx * c - dz * s) - h.hw, v = Math.abs(dx * s + dz * c) - h.hd; return Math.max(u, v, Math.hypot(Math.max(u, 0), Math.max(v, 0))); };
/** Every house stands on level ground of its own; between two of them the height goes over evenly. */
const level = [...lots, ...burnt].filter((h) => h.hd > 1).map((h) => ({ h, y: hill(h.x, h.z) }));
const land = (x: number, z: number) => { if (x < -58 && z > -60 && z < 60) return z > 30 ? 0.9 : isle(x, z); let sum = 0, all = 0, most = 0; for (const { h, y: q } of level) { if (Math.abs(x - h.x) > 22 || Math.abs(z - h.z) > 22) continue; const d = beside(h, x, z); if (d > 3.4) continue; const w = smoothstep(3.4, 0.6, d), k = w / (Math.max(d, 0) + 0.15) ** 2; most = Math.max(most, w); sum += q * k; all += k; } const y = hill(x, z); return all ? lerp(y, sum / all, most) : y; };
/* no grass grows where everybody walks */ const gates = lots.filter((h) => h.n === 'pihaportti');
const plan = () => new Town({ size: SIZE, water: 0, land, bed: (x, z) => Math.max(-1.15 - smoothstep(-128, -160, x) * 1.6 + 0.25 * noise(x / 9, z / 9, 77), /* the old barge ran onto a bank of mud, so everybody can walk out of the water all round it */ 0.12 + 0.07 * noise(x / 2.3, z / 2.3, 78) - 0.42 * Math.hypot(Math.max(0, Math.abs(x + 55.2) - 6.2), Math.max(0, Math.abs(z - 3.2) - 2.4))), seed: 9,
  shores: [{ poly: COAST, wild: (x, z) => x < -107 || (z < -59 && (x < -91 || x > -82)), wide: 2.6 }, { poly: ISLE, wild: (x, z) => !(x > -64 && z >= -26 && z <= -10) && !(z < -42 && x >= -92 && x <= -81), wide: 2.4 }, { poly: SKERRY, wild: () => true }], streets: STREETS, squares: SQUARES,
  ground: (x, z) => (x < -58 && z > -60 && z < 20 ? (x > CASTLE.w && x < CASTLE.e && z > CASTLE.n && z < CASTLE.s && noise(x / 5, z / 5, 12) > -0.25 ? 6 : 5) : x > -34 && x < 110 && Math.abs(z) < 122 ? (noise(x / 6, z / 6, 13) > 0.18 && !gates.some((g) => Math.hypot(g.x - x, g.z - z) < 4.2 + noise(x, z, 14)) ? 5 : 6) : z > 96 && z < 127 && x > -108 ? 6 : 5),
  gaps: [], pools: [[17, 9, 3], [-20, -17, 2.4], [20.5, 48, 2.6], [-6, -46, 2], [10, 100, 2.6], [70, 79, 2.6], [-60, 88, 3.2], [-86, 82, 2.4], [40, 78.6, 2.6], [30, -64, 2.6], [8, -92, 2.6], [36, -88, 2.2], [-35, 40, 2], [-88, -20, 1.8], [2, -20, 2.4], [40, 14, 2.4]],
});
export interface CityMap { town: Town; things: Put[]; trees: Tree[] }
let made: CityMap | null = null;
export const HULKS: HulkAt[] = [{ k: 't34', x: 31.4, z: 11.4, yaw: 0.9, top: 0.7, l: true, lean: 0.03 }, { k: 'stug', x: -2, z: -64.6, yaw: 1.2, r: true }, { k: 't34', x: 13, z: 78, yaw: -2.2, top: 'off', r: true }];
export function viipuri(): CityMap {
  if (made) return made; const town = plan(), { hf } = town, things: Put[] = [], trees: Tree[] = [], put = (n: string, x: number, z: number, yaw = 0, y?: number, pitch = 0, roll = 0) => { things.push({ n, x, z, yaw, y, pitch, roll }); };
  for (const h of lots) put(h.n, h.x, h.z, h.yaw);
  // the castle: walls and towers all stand at the same height, so one can walk along the top
  const { e, w, n, s, base: B } = CASTLE, wall = (m: string, x: number, z: number, yaw: number) => put(m, x, z, yaw, B); put('linnantorni', -103.2, -21, S); wall('linnanportti', e, CASTLE.gateE, E); wall('linnanportti', CASTLE.gateN, n, N);
  for (const z of [CASTLE.gateE + 9.8, CASTLE.gateE - 9.8]) wall('muuri', e, z, E); wall('muuri2', -76.7, n - 0.015, N); wall('muuri2', -96.1, n - 0.015, N); wall('muuri2', -106, n, N); wall('muuri2', w, n + 7.35, W); wall('muuri2', w - 0.015, n + 17.2, W); wall('muuri2', w, n + 27.05, W); wall('muuri', -106, s, S); wall('muuriaukko', -76.7, s, S);
  wall('muurikulma', e, s, E); wall('muurikulma', e, n, N); wall('muurikulma', w, n, W); wall('muurikulma', w, s, S); put('linnanhalli', -91.35, s + 1.1 - 4.7, S, CASTLE.foot); wall('muuriporras', e - 1.1, -28, E); wall('muuriporras', w + 1.1, -7.8, W); wall('muuriporras', -98.2, n + 1.1, N);
  // ways over the water
  put('linnansilta', -52.5, -18, 0, 1.76); put('puusilta', -86.4, -50.6, E, 1.8); put('puusilta', -86.4, -62.6, E, 1.8);
  dress(put, (kind, x, z, scale = 1) => { trees.push({ kind, x, y: hf.height(x, z) - 0.05, z, scale, rot: (x * 7.3 + z * 3.1) % 6.28 }); }, BASES);
  return (made = { town, things, trees });
}
