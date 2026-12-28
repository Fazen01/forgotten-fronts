import type { Burma } from './burma';
import { BASES, FARM, CARTS, FARMYARD, HILL, HUTS, LADDERS, TEMPLES } from './burmaplan';
/** The small things round the golden hill: the farm in the west, both camps, what stands in the fields, stumps of old brick walls in the forest, and what people have given to the pagoda. */
const W = -Math.PI / 2, E = Math.PI / 2, N = Math.PI, S = 0;
type Row = readonly [n: string, x: number, z: number, yaw: number];
/** A place seen from a model: u to its right, v ahead of it (north when it is not turned). */
const rel = (x: number, z: number, yaw: number, u: number, v: number): [number, number] => [x + u * Math.cos(yaw) - v * Math.sin(yaw), z - u * Math.sin(yaw) - v * Math.cos(yaw)];
/** Three houses on posts round a yard, a well, straw, beds of vegetables behind woven fences. */
function farm({ things: m }: Burma) {
  const y = FARMYARD.y, at = { y } as const; for (const h of FARM) { m.add('b_talo_' + h.n, h.x, h.z, h.yaw, at); m.add('b_vesiportaat', ...rel(h.x, h.z, h.yaw, h.door, -h.front), h.yaw, at); }
  for (const [n, x, z, yaw] of [['b_kaivo', -171.5, 50.5, 0.3], ['b_olki', -187.6, 41.2, 0], ['b_olki', -150.4, 42.4, 1], ['b_olki', -152.6, 65.4, 2], ['b_harkakarryt', -163.6, 46.2, 0.7], ['b_riisi', -176.6, 57.4, 0.2], ['b_ruukut', -165.5, 58.8, 0], ['b_naula', -158.4, 44.8, -0.4], ['b_sakit_c', -178.6, 45.4, 0.3], ['b_lyhteet', -181.6, 63.4, 0.4], ['b_lyhteet', -178.8, 64.6, -0.2], ['b_lyhteet', -146.6, 57.6, 0.9]] as Row[]) m.add(n, x, z, yaw);
  /* fences: south of the yard with a gap, round the vegetables */
  for (const [x0, z0, n, yaw] of [[-168.5, 68.2, 4, S], [-196.8, 61.5, 4, E], [-195.2, 78.6, 3, S], [-184.6, 74.4, 3, E], [-158.5, 35.6, 3, S]] as const) for (let i = 0; i < n; i++) m.add((i * 7 + n) % 5 === 3 ? 'b_aidake_b' : 'b_aidake_a', x0 + Math.cos(yaw) * 3 * i, z0 - Math.sin(yaw) * -3 * i * (yaw === E ? 1 : 0), yaw);
}
/** West: British supplies come by air. East: a Japanese column under palms, with a lorry. */
function camps({ things: m }: Burma) {
  const { uk, jp } = BASES; for (const [n, u, v, yaw] of [['b_varjokatos_a', -4, 11.5, 0.3], ['b_varjokatos_b', -9.5, -10.5, 1.1], ['b_varjomaa', 13.5, -11.4, 0.6], ['b_varjomaa', 22, 13.4, 2.4], ['b_pudotus', 3.6, -10.4, 0.2], ['b_pudotus', 9.6, 12.6, 1.3], ['crate_ammo_su', -2.6, 8.6, 0.2], ['crate_supply', -5.8, 13.2, 1.2], ['maptable', -4.4, 10.6, 0.1], ['fieldkitchen', -11.4, -13, 1.2], ['drums', -13.4, 6.4, 0], ['campfire', -9, -4.8, 0], ['jeep', 6, 7.4, 1.2], ['cans', 8.2, 8.8, 0.4], ['ammo_su', -1, -12, 0.5]] as const) m.add(n, uk.x + u, uk.z + v, yaw);
  for (const [n, u, v, yaw] of [['b_katos', 6.4, 10.6, S], ['b_katos', 11.6, 9.4, -0.5], ['b_katos', 7.2, -12.2, N], ['b_katos', 14.6, -6.2, -1.9], ['kuorma_jp', -4.4, 8.4, 1.0], ['drums', -8.8, 10.6, 0], ['fueldrum', -10.6, 9.4, 0], ['campfire', 11.4, 1.2, 0], ['crate_ammo_fi', -2.4, -9.4, 0.3], ['crate_supply', -0.6, -10.6, 1.0], ['b_harkakarryt', -10.4, -9.8, 0.5], ['maptable', 1.4, 5.4, 0.2], ['b_sakit_a', 14.8, 5, 1.5]] as const) m.add(n, jp.x + u, jp.z + v, yaw);
}
/** Straw on the stubble, huts of the watchmen, ladders at the palms. */
function fields({ things: m }: Burma) {
  for (const [x, z, yaw] of HUTS) m.add('b_koju', x, z, yaw); for (const [x, z, yaw] of CARTS) m.add('b_harkakarryt', x, z, yaw);
  for (const [x, z] of LADDERS) m.add('b_tikkaat', x, z, 0.6 + x * 0.7);
}
/** What is left of older temples: low walls and heaps of brick one can lie behind. */
function ruins({ things: m }: Burma) {
  const { x: X, z: Z } = TEMPLES; for (const [n, u, v, yaw] of [['a', -22, 14.4, 0.3], ['b', 20.6, 13.6, 0.1], ['d', -14.5, 17.2, 0], ['c', -27.4, 1.2, 0.2], ['a', 22.4, -4.6, -1.5], ['b', -20.8, -9.4, 1.4], ['d', 19, -15, 0.8], ['b', 0.4, 22.4, 1.6], ['a', -40.4, 11.6, 2.4], ['b', -34, -8.6, 0.6], ['c', 35, -15.6, 0.4], ['a', 33.4, 6.6, 1.0], ['d', -52, 16.4, 0.3], ['b', -60.6, -2.8, 1.2]] as const) m.add('b_raunio_' + n, X + u, Z + v, yaw);
  for (const [n, x, z, yaw] of [['b_raunio_b', -64.4, -98.6, 0.2], ['b_raunio_a', -97.6, -88.4, 1.1], ['b_raunio_d', -92.4, -103.4, 0], ['b_raunio_c', -120.4, -100.6, 0.4], ['b_raunio_b', -106.6, -64.4, 0.9], ['b_raunio_a', -99.8, -40.4, -0.4], ['b_raunio_b', -92.6, -31.6, 1.5], ['b_raunio_d', -96.4, 1.6, 0], ['b_raunio_b', -91.6, 27.4, 1.3], ['b_raunio_a', -86.4, 52.6, 0.5], ['b_raunio_c', -62.6, 73.2, 0.1], ['b_raunio_b', 66.6, 47.4, 0.8], ['b_raunio_a', 91.4, 12.6, 1.7], ['b_raunio_b', 90.4, -22.8, 1.4], ['b_raunio_a', 72.4, -73.8, 0.2], ['b_raunio_b', -34.6, -97.4, 0.1], ['b_raunio_d', 12.4, -84.4, 0], ['b_raunio_b', -128.4, 20.4, 0.3], ['b_raunio_a', -119.6, 50.6, 2.2], ['b_raunio_b', 38.4, -76.4, 0.6], ['b_raunio_b', 9.6, 64.6, 0.1], ['b_raunio_d', 31.6, 62.4, 0]] as Row[]) m.add(n, x, z, yaw);
}
/** Gifts to the pagoda: small stupas along the wall of the court, bells, umbrellas, pots with flowers; on the ring path places to rest; a shrine at every bend of the road below. */
function gifts({ things: m }: Burma) {
  const { x: X, z: Z, top } = HILL, Y = { y: top } as const; const wall = 24.3; for (const [sx, sz] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) for (const [i, u] of [-15.6, -11.8, -8, 8, 11.8, 15.6].entries()) { const n = ['b_stupa_g', 'b_stupa_w', 'b_stupa_g', 'b_stupa_g', 'b_stupa_w', 'b_stupa_g'][i], w = n === 'b_stupa_w' ? wall - 0.3 : wall; if (sz === 1 && Math.abs(u) < 9) continue; m.add(n, X + sx * w + sz * u, Z + sz * w + sx * u, 0, Y); }
  for (const [n, x, z, yaw] of [['b_kello', -9.4, 22.6, 0], ['b_kello', 9.4, 22.6, N], ['b_tanko', -6.9, 15.4, 0.2], ['b_tanko', 6.9, 15.4, 0.2], ['b_lamput', -4.2, 14.6, 0], ['b_lamput', 4.2, 14.6, 0], ['b_ruukut', 17.4, 0.4, W], ['b_ruukut', -17.4, -17, E], ['b_varjo', -14.4, 14.6, 0.3], ['b_varjo', 14.4, 14.6, 0.9], ['b_varjo', -14.4, -14.6, 0.3], ['b_varjo', 14.4, -14.6, 0.9], ['b_lamput', -15.6, 7.4, E], ['b_lamput', 15.6, -7.4, E], ['b_kulhot', 0, -21.4, 0], ['b_leijona', -19.8, -5.2, W], ['b_leijona', -19.8, 5.2, W], ['b_leijona', 19.8, -5.2, E], ['b_leijona', 19.8, 5.2, E]] as Row[]) m.add(n, X + x, Z + z, yaw, Y);
  /* the ring path */ const R = { y: HILL.ring } as const, q = HILL.half + HILL.out * 0.965, k = HILL.half + (HILL.out * 0.95) / Math.SQRT2; for (const [n, x, z, yaw] of [['b_stupa_s', k, k, 0], ['b_stupa_s', -k, k, 0], ['b_stupa_s', -k, -k, 0], ['b_stupa_s', k, -k, 0], ['b_ruukut', 24, q, 0], ['b_naula', -22, q, 0], ['b_stupa_s', q, 20, 0], ['b_stupa_s', q, -22, 0], ['b_kello', -q + 0.4, 18, E], ['b_stupa_s', -q, -20, 0], ['b_stupa_s', 14, -q, 0], ['b_stupa_s', 18, -q, 0], ['b_varjo', -18, -q + 0.4, 0], ['b_raunio_b', -4, -q + 0.3, 0]] as Row[]) m.add(n, X + x, Z + z, yaw, R);
  /* the road round the foot */ for (const [n, x, z, yaw] of [['b_naula', -79.4, 27.8, 0.5], ['b_naula', 43.4, 71.4, -0.3], ['b_naula', 87.6, 2.4, 1.2], ['b_naula', -42.4, -91.4, 2.8], ['b_naula', 50.4, -87.6, 2.6], ['b_ruukut', -87.6, 6.4, E], ['b_ruukut', 13.4, 77.4, S], ['b_olki', 77.6, 52.4, 0], ['b_stupa_v', -88.8, -52.4, 0], ['b_stupa_v', 60.4, -80.6, 0], ['b_stupa_w', -40.6, 74.6, 0], ['b_stupa_g', -36.4, 76.2, 0], ['b_stupa_w', 87.4, 32.4, 0], ['b_stupa_s', -12.4, 76.6, 0], ['b_stupa_s', 22.6, 76.4, 0], ['kuorma_jp', 92.6, -14.6, 2.0]] as Row[]) m.add(n, x, z, yaw);
}
export function dress(b: Burma) { farm(b); camps(b); fields(b); ruins(b); gifts(b); }
