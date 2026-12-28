import { Rng } from '../core/Rng';
import type { Land, Things } from './Land';
import { BASES, BAY, ENDS, HOUSES, OPEN, PIPES, PUMPHOUSE, TOP, WALLS, WINDPUMP, at, long, type XZ } from './salineplan';
/** What stands in the salt works and the spa town. x = east, z = south. */
const N = Math.PI, H = Math.PI / 2;
/** Houses of the town: model, x, z, turn, half size of the level ground. */
export const TOWN: readonly (readonly [string, number, number, number, number])[] = [
  /* the upper street looks down on the works */ ['forsthaus', -152, -121.5, 0, 6], ['haus_a', -126, -122, 0, 7], ['haus_b', -104, -121.6, 0, 7], ['gasthaus', -78, -124.4, 0, 10], ['haus_b', -54, -121.6, 0, 7], ['kirche', -26, -123, 0, 11], ['haus_a', 4, -122, 0, 7], ['forsthaus', 26, -121.5, 0, 6], ['haus_b', 48, -121.6, 0, 7], ['haus_a', 72, -122, 0, 7], ['scheune', 122, -122, 0, 7], ['haus_b', 146, -121.6, 0, 7],
  /* spa hotel and houses in the west */ ['gutshof', -152, 40, 1.35, 11], ['haus_a', -112, 32, 2.6, 7], ['haus_b', -160, -44, 1.5, 7],
  /* first room: the house of the salt master */ ['haus_b', -36, 40, 2.9, 7],
  /* salt sidings */ ['haus_a', 118, 58, -2.2, 7], ['forsthaus', 158, -40, -1.4, 6], ['haus_b', 114, -58, -1.2, 7],
];
export function dress(t: Things, land: Land) {
  /* ------------------------------------------------------------ the three walls */
  for (const w of WALLS) {
    [...w.row].forEach((k, i) => { const [x, z] = at(w, (i + 0.5) * BAY); if (k === '-') t.add('sa_haufen', x, z, w.yaw, { y: 0 }); else t.add(k === 'g' ? 'sa_tor' : k === 'w' ? (i % 2 ? 'sa_wand_b' : 'sa_wand') : 'sa_bruch', x, z, w.yaw + (k === 's' ? N : 0), { y: 0 }); });
    for (const [s, a, dir] of w.stairs) { const [x, z] = at(w, a); t.add('sa_stiege', x, z, w.yaw + (dir < 0 ? N : 0), { y: 0 }); void s; }
    /* railings wherever nothing comes in */ for (const s of ['w', 'e'] as const) { const cut = [...OPEN.filter((o) => o[0] === w.id && o[1] === s).map((o) => [o[2], o[3]]), ...[...w.row].flatMap((k, i) => ('n-s'.includes(k) ? [[i * BAY, (i + 1) * BAY]] : []))].sort((a, b) => a[0] - b[0]); let a = 0; for (const [x0, x1] of [...cut, [long(w), long(w)]]) { const l = x0 - a, size = l < 3.9 ? 1.3 : 4, n = Math.ceil((l - 0.05) / size); if (l > 0.5) for (let k = 0; k < n; k++) { const m = n === 1 ? a + l / 2 : a + size / 2 + ((l - size) * k) / (n - 1), [x, z] = at(w, m); t.add(size > 2 ? 'sa_gel' : 'sa_gel_k', x, z, w.yaw + (s === 'w' ? N : 0), { y: 0 }); } a = x1; } }
  }
  const [A, B, C] = WALLS; for (const [w, a] of [[A, 0], [B, 0], [C, 0]] as const) { const [x, z] = at(w, a); t.add('sa_ende', x, z, w.yaw + N, { y: 0 }); } { const [x, z] = at(C, long(C)); t.add('sa_ende', x, z, C.yaw, { y: 0 }); }
  for (const [[x, z], yaw] of ENDS) t.add('sa_stiege_e', x, z, yaw, { y: 0 }); t.add('sa_windturm', WINDPUMP[0], WINDPUMP[1], WINDPUMP[2], { y: 0 }); t.add('sa_pumphaus', PUMPHOUSE[0], PUMPHOUSE[1], PUMPHOUSE[2], { y: 0 });
  /* the narrow bridges */ for (const p of PIPES) { const dx = p.to[0] - p.from[0], dz = p.to[1] - p.from[1], n = Math.max(1, Math.round(Math.hypot(dx, dz) / BAY)), yaw = Math.atan2(dx, dz); for (let i = 0; i < n; i++) { const u = (i + 0.5) / n; t.add('sa_rohr', p.from[0] + dx * u, p.from[1] + dz * u, yaw + (i % 2 && p.id.startsWith('room') ? 0 : 0), { y: 0.03 }); } }
  for (const [n, x, z, yaw] of [...HOUSES, ...TOWN]) t.add(n, x, z, yaw, HOUSES.some((h) => h[0] === n) ? { y: land.height(x, z) } : {});
  /* ------------------------------------------------------------ first room: basins of low walls south of the boiling house */
  const row = (a: XZ, b: XZ, skip?: (x: number, z: number) => boolean) => t.row('feldmauer', [a, b], 4, { skip });
  for (const [x, z] of [[-50, 14], [-24, 22]] as const) { row([x - 8, z - 5], [x + 8, z - 5], (q) => Math.abs(q - x) < 2); row([x - 8, z + 5], [x + 8, z + 5], (q) => Math.abs(q - x) < 2); }
  /* brine tanks */ t.put('sa_bottich', [[-62, 6, 0.3], [-38, -2, 1.4], [-23, -10, 2.0], [-66, 28, 0.9], [-20, 54, 0.2], [-52, 62, 2.6], [22, -20, 0.4], [68, -22, 1.2], [36, -2, 2.2], [66, 12, 0.7], [-110, 48, 0.4], [-104, -56, 1.0], [108, -44, 0.6], [104, 34, 1.8]]);
  t.put('woodpile', [[-64, -46, 1.6], [-60, -20, 0.2], [-30, -48, 1.4]]); t.put('sandbags', [[-60, -24, 0.4], [-34, -22, -0.3], [-28, -40, 1.5], [-66, -40, 1.5], [-12, 4, 1.4], [-13, 21, 1.6], [-66, 48, 1.2], [-60, 60, 1.7], [-84, 62, -0.3], [-44, 62, 0.1]]); t.put('cart', [[-28, -8, 0.7], [-58, 34, 1.9]]); t.put('sa_stapel_n', [[-44, 4, 0.4], [-68, 12, 1.1], [-20, 38, 0.2], [-30, 60, 1.3], [-16, -6, 0.6]]); t.put('drums', [[-58, -44, 0.4]]); t.put('lumberstack', [[-22, -44, 0.3], [-52, 72, 0.1]]);
  /* ------------------------------------------------------------ second room: the formal garden round the pavilion, the thorn yard */
  for (let k = 0; k < 8; k++) { const a = (k + 0.5) * (N / 4) + 0.3; for (const r of [15, 21.5]) for (const s of [-1, 1]) { const b = a + (s * (r > 18 ? 2.9 : 2.7)) / r; t.add('sa_hecke', 32 + Math.sin(b) * r, -56 + Math.cos(b) * r * 0.86, b); } }
  const st = (l: readonly (readonly [number, number, number, ('a' | 'b' | 'n')?])[]) => { for (const [x, z, y, k] of l) t.add(k === 'n' ? 'sa_stapel_n' : k === 'b' ? 'sa_stapel_b' : 'sa_stapel', x, z, y); };
  st([[32, 32, 0.15], [40.5, 31, 0.1], [54, 30, 0.05, 'b'], [62, 32, 1.5], [30, 44, 1.6], [36, 57, 0.1, 'b'], [56, 42, 1.5], [64, 46, 0.2, 'b'], [58, 58, 0.1], [48, 65, 0.15], [38, 68, 1.4, 'b'], [70, 62, 1.5], [24, 52, 0.3, 'n'], [48, 38, 0.2, 'n'], [40, 46, 1.2, 'n'], [52, 51, 0.4, 'n'], [66, 38, 0.8, 'n'], [30, 72, 0.2, 'n'], [60, 72, 0.4, 'n'], [22, 36, 1.0, 'n']]);
  t.put('sa_stapel_n', [[26, 22, 0.5], [38, 14, 1.2], [58, 12, 0.2], [74, 2, 1.0], [30, -12, 0.4], [54, -14, 1.3], [68, -8, 0.3]]); t.put('sandbags', [[14, 4, 1.5], [13, 20, 1.7], [26, -31, 0.3], [58, -34, -0.5], [6, -64, 1.4], [62, -68, 1.7], [76, 40, 1.4], [44, 24, 0.1]]); t.put('cart', [[46, 60, 0.4], [28, 60, 1.2], [60, 24, 2.0]]);
  /* ------------------------------------------------------------ the colonnade and its garden */
  t.put('sa_hecke', [[-122, -12, 0.1], [-138, -12, 0.1], [-122, -4, 0.1], [-138, -4, 0.1], [-116, 4, 1.4], [-144, 2, 1.4], [-130, 6, 0.05], [-126, 48, 0.6], [-134, 52, 0.6], [-118, 56, 0.6], [-140, 68, 0.1], [-128, 70, 0.1], [-108, 70, 0.1]]); t.put('sandbags', [[-112, -14, 1.4], [-101, -34, 1.7], [-144, -20, -1.4], [-104, 44, 1.2], [-98, -10, 1.5], [-104, 18, 1.4]]); t.put('sa_stapel_n', [[-102, -44, 0.2], [-108, 0, 1.5], [-100, 30, 0.3]]);
  /* ------------------------------------------------------------ the salt store and the sidings */
  for (const x of [150, 156]) for (let z = 18; z < 74; z += 11.92) t.add('rp_rata', x, z, H, { y: land.height(x, z) - 0.08 }); for (const [n, x, z] of [['rp_tavara', 150, 24], ['rp_auki', 150, 40], ['rp_tavara_h', 150, 56], ['rp_avo', 156, 32], ['rp_auki_h', 156, 48], ['rp_tavara', 156, 64]] as const) t.add(n, x, z, H, { y: land.height(x, z) - 0.08 });
  t.put('sandbags', [[109, -10, 1.4], [111, 14, 1.6], [116, 32, 0.3], [138, 34, -0.3], [146, -4, 1.5], [108, 26, 1.3], [106, -20, 1.5]]); t.put('sa_stapel_n', [[106, 6, 1.4], [112, -40, 0.4], [106, 40, 0.7], [128, 44, 0.2]]); t.put('sa_stapel', [[112, -16, 1.5], [128, 72, 0.1]]); t.put('cart', [[124, -16, 0.8], [116, 34, 2.2]]); t.put('drums', [[144, 28, 0.2]]); t.put('lumberstack', [[138, -30, 0.3], [140, 44, 1.5]]);
  /* ------------------------------------------------------------ gardens on the slope: low walls along the hill, one above the other */
  for (const [x0, x1] of [[-150, -112], [-84, -14], [12, 80], [112, 150]] as const) for (const [k, z] of [-75, -84, -92].entries()) row([x0 + 3 * k, z], [x1 - 2 * k, z + 1.5], (x) => Math.abs(((x + 400 + 9 * k) % 24) - 12) > 8.5 || Math.abs(x - 32) < 6.2);
  /* the way up from the round garden: low walls on both sides, a break between each two, and the edge of the terrace */ t.add('sa_brunnen', 32, -56, 0.2, {}); for (const x of [28.6, 35.4]) for (const z of [-72, -76, -81.5, -85.5]) t.add('feldmauer', x, z, H); for (const s of [-1, 1]) for (const [x, z, y] of [[6.5, -90.6, 0.1], [11, -91.6, 0.35], [15, -94, 0.8], [18, -98, 1.3]] as const) t.add('feldmauer', 32 + s * x, z, -s * y); t.put('sa_hecke', [[18, -109, 0.1], [46, -109, -0.1], [13, -107.6, 0.3], [51, -107.6, -0.3]]);
  t.put('sandbags', [[-88, -104, 0.1], [-104, -103, -0.1], [86, -104, 0.1], [106, -103, -0.1], [-40, -104, 0.1], [-4, -106, 1.5], [90, -114, 1.5], [-70, -116.6, 1.5], [72, -115, 1.5]]); t.put('cart', [[-120, -109, 0.7], [60, -115, 2.0], [100, -109, 1.0]]);
  /* ------------------------------------------------------------ the river walk */
  for (let x = -164, k = 0; x < 168; x += 4, k++) if (k % 5 < 3) t.add('feldmauer', x, 90.2, 0); t.put('sandbags', [[-88, 84, 1.5], [-16, 86, 1.5], [20, 86, 1.6], [86, 84, 1.5]]); t.put('lumberstack', [[-60, 80, 0.1], [60, 79, 0.1]]);
  /* ------------------------------------------------------------ the camps */
  for (const [k, s] of [['us', -1], ['de', 1]] as const) { const b = BASES[k]; t.put(k === 'us' ? 'teltta_us' : 'tent_fi', [[b.x + s * 4, b.z + 15, s * 1.6], [b.x + s * 5, b.z - 14, s * 1.5]]); t.put('sandbags', [[b.x - s * 16, b.z + 12, (-s * N) / 2], [b.x - s * 16, b.z - 10, (-s * N) / 2]]); t.add('fieldkitchen', b.x + s * 11, b.z + 4, 0.6); t.put('woodpile', [[b.x + s * 2, b.z + 24, 0.3]]); if (k === 'us') t.put('jeep', [[b.x + 9, b.z + 18, 0.4]]); }
  void TOP; void new Rng(1);
}
