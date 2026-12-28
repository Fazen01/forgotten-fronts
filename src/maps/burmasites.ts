import { MILLYARD, onWay, type Burma } from './burma';
import { BRIDGE, VILLAGE, YARD } from './burmaplan';
/** What stands at the four places round the hill: monastery, village, temples, mill. */
const W = -Math.PI / 2, E = Math.PI / 2, N = Math.PI, S = 0;
/** The yard of the monastery: great hall, sleeping house, library, and what monks need. Three gates and a hole in the wall. */
export function monastery({ things: m }: Burma) {
  const { x0, x1, z0, z1, y } = YARD, at = { y } as const; for (let i = 0; i < 16; i++) { const x = x0 + 2 + 4 * i; m.add(i === 8 ? 'b_aitaportti' : 'b_aita', x, z1, S, at); m.add(i === 7 || i === 13 ? 'b_aita_r' : 'b_aita', x, z0, N, at); } for (let i = 0; i < 13; i++) { const z = z0 + 2 + 4 * i; m.add(i === 9 ? 'b_aitaportti' : 'b_aita', x0, z, W, at); m.add(i === 9 ? 'b_aitaportti' : i === 4 ? 'b_aita_r' : 'b_aita', x1, z, E, at); }
  m.add('b_luostari', -145, -49.5, S, at); m.add('b_makuu', -170.5, -51, E, at); m.add('b_kirjasto', -122.2, -50.4, S, at); m.add('b_kaivo', -126, -22, 0.4, at); m.add('b_kello', -131.5, -36.5, -0.3, at); m.add('b_rumpu', -158.5, -35.6, 0.35, at); m.add('b_kaavut', -171, -38.6, 0.12, at); m.add('b_kulhot', -163, -21.5, 0.05, at); m.add('b_kulhot', -163, -18.6, 0.02, at); m.add('b_tanko', -152, -20.5, 0.3, at); m.add('b_ruukut', -138.6, -18.2, 0, at); m.add('b_stupa_w', -122.5, -36.6, 0, at); m.add('b_stupa_g', -118.6, -37.6, 0, at); m.add('b_naula', -147.4, -10.4, 0.5); m.add('b_lamput', -122.4, -33.2, 0, at);
}
export const SIDES = { W, E, N, S };
/** A place seen from a model: u to its right, v ahead of it (north when it is not turned). */
const rel = (x: number, z: number, yaw: number, u: number, v: number): [number, number] => [x + u * Math.cos(yaw) - v * Math.sin(yaw), z - u * Math.sin(yaw) - v * Math.cos(yaw)];
const L = { y: 0 } as const;
/** Houses of the village: kind, place on the walk (x along the long walk, or z along the pier), side, and whether steps lead from the back door into the water. */
export const HOMES: readonly { n: 'a' | 'b' | 'c' | 'd'; x: number; z: number; yaw: number; back?: boolean }[] = [
  { n: 'a', x: -65, z: 98.4, yaw: S, back: true }, { n: 'b', x: -53.5, z: 99.4, yaw: S, back: true }, { n: 'c', x: -43, z: 99.3, yaw: S }, { n: 'b', x: -32.4, z: 99.4, yaw: S, back: true }, { n: 'd', x: -12.5, z: 97.7, yaw: S, back: true }, { n: 'a', x: 1.6, z: 98.4, yaw: S }, { n: 'b', x: 13.6, z: 99.4, yaw: S, back: true }, { n: 'c', x: 25, z: 99.3, yaw: S },
  { n: 'b', x: -67, z: 108.6, yaw: N }, { n: 'a', x: -55.5, z: 109.6, yaw: N, back: true }, { n: 'd', x: -41, z: 110.3, yaw: N, back: true }, { n: 'a', x: -10.5, z: 109.6, yaw: N, back: true }, { n: 'b', x: 5.5, z: 108.6, yaw: N, back: true }, { n: 'a', x: 18.5, z: 109.6, yaw: N }, { n: 'b', x: -28.6, z: 118.5, yaw: E, back: true }, { n: 'c', x: -19.3, z: 122.5, yaw: W },
];
/** Back doors: where the floor ends, right and ahead, and which way one steps down. */
const BACK = { a: [-4.25, -0.9, W], b: [0.9, 2.45, N], c: [0, 2.95, N], d: [3.2, 3.5, N] } as const;
export function village({ things: m }: Burma) {
  const X = VILLAGE.x, Z = VILLAGE.z, walk = (x: number, z: number, yaw: number, i: number) => m.add(i % 5 === 2 ? 'b_lankku_b' : 'b_lankku_a', x, z, yaw + (i % 2 ? N : S), L);
  m.add('b_tasku', X, Z, S, L); for (let i = 0; i < 13; i++) walk(X - 4 - 4 * i, Z, S, i); m.add('b_tasku', X - 56, Z, S, L); for (let i = 0; i < 14; i++) walk(X + 4 + 4 * i, Z, S, i + 3); for (let i = 0; i < 6; i++) walk(X, Z - 4 - 4 * i, E, i + 1); m.add('b_vesiportaat', X, Z - 26, N, L); for (let i = 0; i < 6; i++) walk(X, Z + 4 + 4 * i, E, i); m.add('b_tasku', X, Z + 28, S, L);
  for (let i = 0; i < 5; i++) walk(X - 56, Z - 4 - 4 * i, E, i + 2); m.add('b_vesiportaat', X - 56, Z - 22, N, L); m.add('b_saareke', X, Z + 33.8, 0, { y: 0.62 }); m.add('b_stupa_g', X, Z + 34.2, 0, { y: 1.4 }); m.add('b_varjo', X - 2.3, Z + 32.6, 0.3, { y: 1.4 }); m.add('b_varjo', X + 2.3, Z + 32.6, 0.8, { y: 1.4 });
  for (const h of HOMES) { m.add('b_talo_' + h.n, h.x, h.z, h.yaw, L); if (h.back) { const [u, v, r] = BACK[h.n]; m.add('b_vesiportaat', ...rel(h.x, h.z, h.yaw, u, v), h.yaw + (r === W ? E * -1 : N), L); } }
  /* the long teak bridge */
  { const { a, b, y } = BRIDGE, dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz), yaw = Math.atan2(-dz, dx), n = Math.round(l / 6.02), at = (s: number): [number, number] => [a[0] + (dx * s) / l, a[1] + (dz * s) / l]; for (let i = 0; i < n; i++) m.add(i === 9 ? 'b_siltatupa' : ['b_silta_a', 'b_silta_b', 'b_silta_a', 'b_silta_c'][(i * 7) % 4], ...at(3 + (i * (l - 6)) / (n - 1)), yaw, { y }); m.add('b_siltaaskel', ...at(0), yaw - E, { y }); m.add('b_siltaportaat', ...at(l), yaw + E, { y }); }
  /* boats, gardens, nets */
  for (const [n, x, z, yaw] of [['a', -30.5, 131, 1.4], ['b', -17.8, 133, 1.75], ['c', -18, 90, 1.5], ['a', -60, 91.5, 0.2], ['b', -47.4, 116.4, 0.4], ['b', 0.4, 114.6, 0.15], ['c', 33.5, 110.4, 1.3], ['a', 12.5, 118, -0.12], ['b', -78.6, 93, 1.62], ['a', -4.5, 88.5, 0.1], ['b', 21, 91.5, -0.2], ['c', 78, 104.4, 0.35], ['a', 116, 86.8, -0.3], ['b', 141, 97, 0.9], ['c', -72.5, 121, 0.1], ['a', -96, 100, 0.8], /* on the way from the mill to the village, for whoever wades */ ['c', 45.4, 89.4, 0.7], ['b', 57.4, 88.2, 2.2], ['c', 69.6, 91.6, 1.5]] as const) m.add('b_vene_' + n, x, z, yaw, { y: 0.02 });
  for (const [x, z, k] of [[-92, 112, 6], [-66, 124, 6], [-52, 136, 3], [52, 114, 5], [84, 112, 4], [4, 124, 3]] as const) for (let i = 0; i < k; i++) m.add('b_kelluva', x + 9 * (i % 2) * 1 - 3 * Math.floor(i / 2), z + 3.6 * Math.floor(i / 2), 0.03 * ((i * 5) % 4), L);
  for (const [n, x, z, yaw] of [['b_verkot', -84, 98, 0.4], ['b_verkot', 40, 96, 1.2], ['b_verkot', -6, 134, 0.2], ['b_merrat', -50, 91.5, 0], ['b_merrat', 8, 91, 1], ['b_merrat', 60, 100, 2], ['b_paalut', -27.6, 134.6, 0], ['b_paalut', -20.8, 88, 1], ['b_paalut', 30.5, 113.6, 2], ['b_paalut', 144.4, 95, 0]] as const) m.add(n, x, z, yaw, { y: n === 'b_merrat' ? -0.75 : 0 });
  m.add('b_silkit', X + 1.6, Z + 1.45, E, { y: 1.6 }); m.add('b_silkit', X - 56, Z + 1.7, S, { y: 1.6 }); m.add('b_silkit', X, Z + 29.8, S, { y: 1.6 });
}
/** The rice mill: hall, boiler house and chimney, the store, the office, and a yard full of sacks. */
export function mill({ things: m, land }: Burma) {
  const y = MILLYARD.y, at = { y } as const; m.add('b_mylly', 150, 38, S, at); m.add('b_kattila', 168.4, 36, S, at); m.add('b_piippu', 170.7, 29, S, at); m.add('b_akana', 157, 31.6, N, at); m.add('b_aitta', 130, 51.5, S, at); m.add('b_konttori', 175.5, 54, W, at); m.add('b_vesitorni', 181.5, 39, 0.2, at);
  m.add('b_vaaka', 141.8, 49.5, 0.3, at); m.add('b_harkakarryt', 158.5, 49.6, 0.5, at); m.add('b_harkakarryt', 127, 40.5, -0.35, at); m.add('b_harkakarryt', 161.5, 71.5, 2.2);
  for (const [n, x, z, yaw] of [['a', 145, 55.6, 0.1], ['b', 155.6, 56.6, 1.4], ['a', 167.2, 46.4, 1.5], ['c', 150.2, 47.9, 0.04], ['b', 133.4, 29.2, 0.5], ['a', 164.5, 24.6, 0.3], ['c', 149.6, 28.4, 0.12], ['a', 179.8, 27.4, 1.3], ['b', 121.6, 35.4, 1.2], ['a', 148.4, 79.4, 0.4]] as const) m.add('b_sakit_' + n, x, z, yaw); for (const [x, z, yaw] of [[143.4, 61.4, 0.2], [136.6, 61.8, -0.3], [161.6, 58, 0.5], [122, 41, 1]] as const) m.add('b_riisi', x, z, yaw);
  const gap = (x: number, z: number) => onWay(x, z) < 3.4 || Math.abs(land.h[land.index(x, z)] - y) > 0.7; let k = 0; const panel = (x: number, z: number, yaw: number) => { if (!gap(x, z)) m.add(['b_peltiaita_a', 'b_peltiaita_b', 'b_peltiaita_a', 'b_peltiaita_r', 'b_peltiaita_b'][k++ % 5], x, z, yaw, at); }; for (let i = 0; i < 20; i++) panel(125.5 + 3.04 * i, 12.4, N); for (let i = 0; i < 16; i++) panel(186, 14 + 3.04 * i, E); for (let i = 0; i < 6; i++) panel(118.2, 41 + 3.04 * i, W);
}
