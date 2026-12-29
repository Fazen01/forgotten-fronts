import { onWay, type Palace } from './palace';
import { BASES, BREACH, GLASS, HALL, HEAP, HIGH, ISLAND, LOW, MAZE, PALACE, PLATEAU, POND, RING, ROUND, STABLES } from './palaceplan';
/** Which way the front of a thing looks. */
export const S = 0, N = Math.PI, E = Math.PI / 2, W = -Math.PI / 2;
/** The palace itself: middle part, two long parts, arcades and pavilions round the court, fence and gate, and the terrace with its stairs. */
export function house({ things: t, land }: Palace) {
  const { x, z } = PALACE, y = HIGH; t.add('pl_keski', x, z, S, { y }); t.add('pl_ita', x + 21, z, S, { y }); t.add('pl_lansi', x - 21, z, S, { y });
  const n = z - 8.5; for (const s of [-1, 1]) { for (const k of [0, 1]) t.add('pp_kaari', s * 29.2, n - 7.2 - 14.4 * k, s < 0 ? E : W, { y }); t.add('pp_paviljonki', s * 28.8, n - 28.8 - 4.2, s < 0 ? S : N, { y }); for (let i = 0; i < 3; i++) t.add('pp_aita', s * (11.6 + 5.2 * i), GATE, s < 0 ? N : S, { y }); }
  t.add('pp_portti', 0, GATE, S, { y });
  for (const s of [-1, 1]) for (const [a, k] of [[37.2, 0], [45.2, 1], [53.2, 0]] as const) t.add(k ? 'pp_muurirei' : 'pp_muuri', s * a, GATE, s < 0 ? N : S, { y: Math.min(HIGH, land.height(s * a, GATE)) });
  // the terrace: its front looks south, one bay is shot through
  const zt = PLATEAU.z1 + 1.1; t.add('pp_portaat', 0, zt, S, { y: LOW }); for (const s of [-1, 1]) { t.add('pp_portaatS', s * 35, zt, S, { y: LOW }); for (const a of [7, 11, 15, 19, 23, 27, 31, 39, 43, 47]) t.add(s * a === BREACH.x ? 'pp_terassiB' : 'pp_terassi', s * a, zt, S, { y: LOW }); }
  t.add('pp_raunio', HEAP.x, z + 8.5, S, { y: HIGH });
  /* on it */ for (const s of [-1, 1]) { for (const a of [14, 24]) t.add('pp_penkki', s * a, zt - 2.1, N, { y: HIGH }); for (const a of [8.4, 12.8, 17.2]) t.add('pu_tynnyri', s * a, z + 12.4, S, { y: HIGH }); t.add('pp_urna', s * 40, -34, S, { y: HIGH }); } t.add('pp_patsas', -41, -44, 0.2, { y: HIGH }); t.add('pp_patsas', 41, -44, -0.1, { y: HIGH });
  /* in the court */ t.add('pp_patsas', -9.5, -88, 0, { y: HIGH }); t.add('pp_patsas', 9.5, -88, 0, { y: HIGH });
}
/** Line of the fence and the great gate in the north. */
export const GATE = -95;
/** Hedges of the maze: rings one inside the other with gates between them. [column, row, 1 = runs along x, 0 = along z]; counted from the north-west corner. */
export const NX = 11, NZ = 10, CELL = 3.8, MX = MAZE.x - (NX * CELL) / 2, MZ = MAZE.z - (NZ * CELL) / 2;
export const hedges = (() => {
  const on = new Map<string, number>(), key = (i: number, j: number, h: number) => i + ',' + j + ',' + h; const put = (i: number, j: number, h: number) => on.set(key(i, j, h), 1);
  for (const r of [0, 1, 2, 3]) { const x1 = NX - r, z1 = NZ - r; for (let i = r; i < x1; i++) { put(i, r, 1); put(i, z1, 1); } for (let j = r; j < z1; j++) { put(r, j, 0); put(x1, j, 0); } }
  /* gates: four in the outer hedge, others turned against them */ const gaps: [number, number, number][] = [[2, 0, 1], [8, 10, 1], [0, 7, 0], [11, 2, 0], [5, 10, 1], [5, 1, 1], [1, 3, 0], [10, 6, 0], [4, 9, 1], [8, 1, 1], [1, 7, 0], [7, 9, 1], [3, 2, 1], [9, 4, 0], [6, 8, 1], [2, 6, 0], [8, 8, 1], [2, 3, 0], [5, 3, 1], [3, 5, 0], [8, 4, 0], [5, 7, 1], [6, 3, 1], [6, 7, 1]]; for (const g of gaps) on.delete(key(...g));
  /* hedges across the walks, so that nobody runs once round */ for (const g of [[4, 0, 0], [8, 0, 0], [10, 5, 1], [0, 5, 1], [3, 9, 0], [9, 9, 0], [6, 1, 0], [1, 5, 1], [9, 5, 1], [4, 8, 0], [7, 2, 0], [2, 4, 1]] as [number, number, number][]) put(...g);
  /* where shells have torn them */ for (const g of [[9, 0, 1], [0, 2, 0], [3, 1, 1], [10, 8, 0], [2, 7, 0], [7, 8, 1], [1, 10, 1], [11, 6, 0]] as [number, number, number][]) on.set(key(...g), 2);
  return [...on].map(([k, v]) => [...k.split(',').map(Number), v] as [number, number, number, number]);
})();
/** The French garden: beds with low box round them, rooms of high hedges at the sides, the round basin, the maze, the tunnel of hornbeam. */
export function garden({ things: t, land }: Palace) {
  const y = LOW; t.add('pp_allas', ROUND.x, ROUND.z, S, { y });
  /** Low hedge from one point to the next, straight, in pieces of 4 m. */ const low = (x0: number, z0: number, x1: number, z1: number) => { const L = Math.hypot(x1 - x0, z1 - z0), n = Math.round(L / 4), a = Math.abs(x1 - x0) > 0.1 ? S : E; for (let i = 0; i < n; i++) { const k = (i + 0.5) / n; t.add('pu_puksi', x0 + (x1 - x0) * k, z0 + (z1 - z0) * k, a, { y }); } };
  for (const s of [-1, 1]) { const X = (u: number) => s * u; for (const [a, b, c, d] of [[3.6, -20.4, 18.6, -3.4], [23.4, -20.4, 38.4, -3.4]]) { low(X(a + 1.5), b, X(a + 13.5), b); low(X(a + 1.5), d, X(a + 13.5), d); low(X(a), b + 2.5, X(a), b + 6.5); low(X(a), d - 6.5, X(a), d - 2.5); low(X(c), b + 2.5, X(c), b + 6.5); low(X(c), d - 6.5, X(c), d - 2.5); } low(X(3.6), 2, X(3.6), 10); low(X(5.1), 1.2, X(17.1), 1.2); low(X(18.6), 2.7, X(18.6), 14.7); low(X(18.6), 34, X(18.6), 42); low(X(5.1), 42.4, X(17.1), 42.4);
    /* rooms of high hedges: green walls between the open middle and the park */ const c = 30.8, H = (dx: number, z: number, along: boolean, torn = false) => t.add(torn ? 'pu_aitaR' : 'pu_aita', X(c + dx), z, along ? S : E, { y }), K = (dx: number, z: number) => t.add('pu_solmu', X(c + dx), z, S, { y });
    for (const z0 of [2.2, 23.2]) { for (const dx of [-7.6, -3.8, 0, 3.8, 7.6]) { K(dx, z0); K(dx, z0 + 19); } for (const k of [1, 2, 3, 4]) { K(-7.6, z0 + 3.8 * k); K(7.6, z0 + 3.8 * k); } for (const dx of [-5.7, 5.7]) { H(dx, z0, true); H(dx, z0 + 19, true, s > 0 && dx > 0); } H(z0 < 10 ? 1.9 : -1.9, z0, true); H(z0 < 10 ? -1.9 : 1.9, z0 + 19, true); for (const k of [0, 1, 3, 4]) { H(-7.6, z0 + 1.9 + 3.8 * k, false, s < 0 && k === 3); H(7.6, z0 + 1.9 + 3.8 * k, false, z0 > 10 && k === 1); } t.add('pp_urna', X(c), z0 + 9.5, S, { y }); t.add('pp_penkki', X(c + 5.9), z0 + 9.5, s > 0 ? W : E, { y }); } }
  for (const s of [-1, 1]) { t.add('pp_kello', s * 11, -12, S, { y }); t.add('pp_kello', s * 30.8, -12, S, { y }); for (const a of [0.55, 1.05, 2.1, 2.6]) t.add('pp_penkki', ROUND.x + s * 12.6 * Math.cos(a - Math.PI / 2 - 0), ROUND.z + 12.6 * Math.sin(a - Math.PI / 2), s * (Math.PI / 2 - (a - Math.PI / 2)) , { y }); }
  // the maze
  { const m = MAZE.y; for (const [i, j, h, k] of hedges) t.add(k === 2 ? 'pu_aitaR' : 'pu_aita', MX + (i + (h ? 0.5 : 0)) * CELL, MZ + (j + (h ? 0 : 0.5)) * CELL, h ? S : E, { y: m }); const ends = new Set<string>(); for (const [i, j, h] of hedges) { ends.add(i + ',' + j); ends.add(h ? i + 1 + ',' + j : i + ',' + (j + 1)); } for (const e of ends) { const [i, j] = e.split(',').map(Number); t.add('pu_solmu', MX + i * CELL, MZ + j * CELL, S, { y: m }); } t.add('pu_huvimaja', MAZE.x, MAZE.z, S, { y: m }); }
  // the tunnel of hornbeam from the terrace to the glasshouse, in two halves
  for (const [a, n] of [[56, 9], [104, 9]] as const) for (let i = 0; i < n; i++) { const x = a + 4 * i; t.add(i === 0 || i === n - 1 ? 'pu_tunneliE' : i === (a < 80 ? 6 : 2) ? 'pu_tunneliR' : 'pu_tunneli', x, -36, S, { y: land.height(x, -36) - 0.03 }); }
}
/** The English park: bridges to the island, benches, what stands about. */
export function park({ things: t, land }: Palace) {
  t.add('pu_silta', -112, 13.4, E, { y: POND + 0.62 }); t.add('pu_silta', ISLAND.x + 0.6, 40.4, E, { y: POND + 0.62 });
  for (const [x, z, a] of [[-84, 14, 2.8], [-150, 62, 0.4], [-60, 58, 1.1], [-138, -26, 0.3]] as const) t.add('pp_penkki', x, z, a, { y: land.height(x, z) });
  /* What breaks the long views in the open park, so that nobody has to run a hundred metres without anything to lie down behind. */
  const at = (n: string, x: number, z: number, a: number) => t.add(n, x, z, a, { y: land.height(x, z) - 0.03 }), line = (x0: number, z0: number, x1: number, z1: number, torn = -1) => { const L = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.round(L / 3.78)), a = Math.atan2(-(z1 - z0), x1 - x0); for (let i = 0; i < n; i++) at(i === torn ? 'pu_keskiR' : 'pu_keski', x0 + ((x1 - x0) * (i + 0.5)) / n, z0 + ((z1 - z0) * (i + 0.5)) / n, a); };
  /** Eight clipped hedges round something, with open corners. */ const ring = (x: number, z: number, r: number, what: string, torn: number, skip: readonly number[] = []) => { for (let k = 0; k < 8; k++) if (!skip.includes(k)) { const a = (k * Math.PI) / 4 + Math.PI / 8; at(k === torn ? 'pu_keskiR' : 'pu_keski', x + Math.sin(a) * r, z + Math.cos(a) * r, a); } at(what, x, z, 0.3); };
  /* the green drive from the stables to the palace: a statue in a ring of hedges half way, hedges across the lawn, wagons that were left behind */ ring(-106, -50, 6.6, 'pp_patsas', 2, [6]); line(-92, -58, -80.6, -58, 1); line(-86, -43, -78.4, -43); line(-128, -62, -128, -54.4); line(-120, -40, -112.4, -40, 1); at('heinakuorma', -142, -46, 1.2); at('heinakuorma', -146.4, -58.4, 2.5);
  /* between the terrace and the glasshouse */ line(66, -56, 77.4, -56, 2); line(74, -45.5, 81.6, -45.5); line(98, -54, 98, -46.4); ring(116, -52, 6.6, 'pp_urna', 5, [1]); at('heinakuorma', 87, -52.4, 1.9); line(130, -57, 137.6, -57);
  /* between the maze and the glasshouse: the bee garden, a hay cart, hedges */ for (const [x, z, a] of [[141, 27, 0.5], [146, 31.4, 0.5], [136.6, 34.6, 0.5], [142.6, 38.4, 0.5]] as const) at('mehilaiset', x, z, a); line(127, 38, 133.4, 42, 1); line(150, 24.6, 156.6, 20.4); at('heinakuorma', 158, 10.6, 0.7); line(163, 4, 170.4, 4, 0); line(166.6, -9.6, 174.2, -9.6); line(131, 25, 137, 20.6);
  void BASES;
}
/** The round stable yard in the west: eight houses in a ring, their fronts to the middle, walls between them. */
export function yard({ things: t }: Palace) {
  const { x, z, r } = RING, y = STABLES.y, at = (n: string, k: number, d: number) => { const a = (k * Math.PI) / 4; t.add(n, x + d * Math.sin(a), z - d * Math.cos(a), -a, { y }); };
  ['tl_vaunut', 'tl_talli', 'tl_portti', 'tl_talli', 'tl_talli', 'tl_palanut', 'tl_portti', 'tl_talli'].forEach((n, k) => at(n, k, r)); ['gate', 'hole', 'hole', 'gate', 'hole', 'hole', 'gate', 'gate'].forEach((n, k) => at({ gate: 'tl_muuriportti', hole: 'tl_muurirei', full: 'tl_muuri' }[n]!, k + 0.5, 22.25)); t.add('tl_kaivo', x - 6.5, z + 1.5, S, { y });
  /* the last thing they did here: load what the palace held dear; nobody came to pull the wagon */ for (const [n, a, b, q] of [['tl_kuorma', 5.4, -6.6, 0.5], ['tl_aarteet', 9.6, -9.4, -0.9], ['tl_aarteet', -1.6, 10.2, 2.9], ['tl_lantala', -8.6, -9.2, 0.75], ['heinakuorma', 7.4, 8.2, 2.3], ['tl_lantala', -9.8, 10.4, 2.5], ['sandbags', 9.6, 2.8, 1.9], ['sandbags', -4.4, -6.2, 0.7], ['sandbags', -5.2, 6.4, 2.4], ['trough', 3.2, -12.6, 0.1], ['crate_ammo_su', 8.2, 4.4, 0.6], ['drums', 11.4, -2.6, 0.4]] as const) t.add(n, x + a, z + b, q, { y });
}
/** The glasshouse in the east with everything that belongs to it. */
export function glass({ things: t, land }: Palace) {
  const { x, z } = HALL, y = GLASS.y; t.add('lt_keski', x, z, W, { y }); t.add('lt_siipi', x, z - 19.08, W, { y }); t.add('lt_siipi', x, z + 19.08, E, { y }); t.add('lt_kattila', x + 12, z, W, { y }); t.add('lt_puutarhuri', 173, -62.4, S, { y });
  for (const [a, k] of [[-50, 0], [-43.6, 1], [-16.4, 0], [-10, 1], [-3.6, 0]] as const) t.add('pu_lava', 186.6 - k * 0.2, a, W, { y }); for (const [n, a, b, c] of [['pu_karry', 181.5, -53.6, 0.7], ['pu_omenat', 178.5, -56.6, 0.2], ['pu_omenat', 166.6, -57, 1.2], ['pu_tikas', 116, -92, 0.6], ['pu_karry', 104, -88, 2.1], ['pu_omenat', 99.6, -96.4, 0.4], ['pu_lehtikasa', 30, 49, 0], ['pu_lehtikasa', -14, 51, 1], ['pu_karry', -16.4, 50.2, 1.3], ['pu_lehtikasa', 62, -23, 2]] as const) t.add(n, a, b, c, { y: land.height(a, b) });
  /* the kitchen garden: four beds with rows of cabbages, pumpkins and beans, torn where shells fell; the beans are high enough to hide a man */
  const busy = (a: number, b: number) => onWay(a, b) < 2.3 || Math.abs(b + 36) < 4.6 || t.items.some((q) => Math.hypot(q.x - a, q.z - b) < 2.9 && !/^(pu_kaali|pu_papu|pu_kurpitsa)$/.test(q.n)) || [[154.6, -6.4], [158.6, -24.6]].some(([u, v]) => Math.hypot(u - a, v - b) < 3.4);
  for (const [n, a, b, c] of [['pu_komposti', 183.4, -57.4, W], ['pu_komposti', 149.6, -15.4, E], ['pu_komposti', 176.4, 2.6, N]] as const) t.add(n, a, b, c, { y });
  const beds: readonly (readonly [number, readonly (readonly [string, number])[]])[] = [[156, [['pu_kaali', -1.55], ['pu_kaali', 0], ['pu_kaali', 1.55]]], [164, [['pu_papu', -1.7], ['pu_kaali', 0], ['pu_papu', 1.7]]], [172, [['pu_kurpitsa', -1.4], ['pu_kurpitsa', 1.4]]], [180, [['pu_papu', 0], ['pu_kaali', 1.6], ['pu_kaali', -1.6]]]];
  for (const [c, rows] of beds) for (let k = 0; k < 14; k++) { const b = -55.6 + 4.15 * k; rows.forEach(([n, u], i) => { const m = (k * 7 + i * 5 + c) % 11; if (busy(c + u, b) || (n === 'pu_papu' ? (k + i) % 3 === 1 : m === 3 || (n === 'pu_kurpitsa' && (k + i) % 2 === 1))) return; t.add(n, c + u, b + (m - 5) * 0.03, m % 2 ? E : W, { y }); }); }
}
