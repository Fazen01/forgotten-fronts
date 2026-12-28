import { Rng } from '../core/Rng';
import { noise, type Land, type Things } from './Land';
import { covered } from './lofotenclay';
import { foot, inside, islet } from './lofotenland';
import { BASES, CABINS, CHURCH, DECK, FARM, GUNS, NAUSTS, PLACES, SEA, SHIP, WALKS, WORKS } from './lofotenplan';
import { meadow, onWay, type Lofoten } from './lofoten';
import type { P2 } from './shapes';
/** What stands on the island: the village on stilts, the steamer, the works, the farm, the church, the battery, the racks full of cod. */
const F = Math.atan2, W = -Math.PI / 2, E = Math.PI / 2, N = Math.PI, S = 0;
type Put = (readonly [string, number, number, number])[];
/** Where the cod racks stand: worked out from the ground, so that no road runs into them. */
export const RACKS: [string, number, number, number][] = [];
function village(things: Things, land: Land) {
  const at = (l: Put, y = DECK) => { for (const [n, x, z, a] of l) things.add(n, x, z, a, { y }); };
  for (const [x, z, a] of PLACES) things.add('no_laituri', x, z, a, { y: DECK });
  let c = 0; const clear = (x: number, z: number) => CABINS.every(([, a, b]) => Math.hypot(a - x, b - z) > 9.6);
  for (const [x0, z0, x1, z1] of WALKS) { const L = Math.hypot(x1 - x0, z1 - z0), k = Math.round(L / 4), yaw = x0 === x1 ? E : 0; for (let i = 0; i < k; i++) { const t = (i + 0.5) / k, x = x0 + (x1 - x0) * t, z = z0 + (z1 - z0) * t; c++; things.add(clear(x, z) && i && i < k - 1 ? (c % 4 ? 'no_kuja_c' : 'no_kuja_b') : 'no_kuja_a', x, z, yaw, { y: DECK + (i % 2 ? 0.012 : 0.004) }); } }
  for (const [k, x, z, a] of CABINS) things.add('no_rorbu_' + k, x, z, a, { y: z < -20 ? land.height(x, z) + 0.1 : DECK });
  at([['no_hoyri', SHIP.x, SHIP.z, N], ['no_landgang', SHIP.x + 14.6, 80.15, N], ['no_landgang', SHIP.x + 3.7, 80.15, N], ['no_landgang', SHIP.x - 6.7, 80.15, N], ['no_tran', WORKS.x, WORKS.z, S],
    /* freight on the great quay: something to lie behind every few steps */ ['no_tynnyrit', -19, 80.6, S], ['no_tynnyrit_b', -12.6, 77.2, 0.2], ['no_laatikot', -6.4, 81.3, 0.1], ['lasti1', -1.6, 77.0, S], ['lasti3', 6.6, 78.6, 0.1], ['no_tynnyrit', 9.4, 81.2, S], ['lasti2', 16.4, 78.4, N], ['no_tynnyrit_b', 19.0, 81.4, 0.1], ['no_laatikot', 27.2, 80.6, S], ['no_tynnyrit', 30.6, 77.4, E], ['lasti1', 36.4, 77.8, N], ['nosturi', 12.6, 76.4, S], ['lankonki', 24, 77.2, S], ['lankonki', -8.8, 76.6, S],
    /* on the small platforms */ ['no_tynnyrit_b', 3.4, 15.6, 0.4], ['no_laatikot', -40.4, 12.0, S], ['no_tynnyrit', -36.4, 47.8, 0.1], ['no_laatikot', 44.2, 12.2, S], ['no_tynnyrit_b', 40.2, 48.0, 0.3], ['no_tynnyrit', -79.4, 12.0, S], ['no_laatikot', 80, 48, S],
    /* before the works */ ['no_tynnyrit', 80.6, 36.4, S], ['no_tynnyrit_b', 87, 32.6, S], ['no_laatikot', 96.4, 36.2, S], ['lasti1', 103, 33.0, S], ['no_tynnyrit', 106.8, 35.8, E]]);
  /* boats in the bay and at the quays */ for (const [n, x, z, a] of [['no_kutter', -27.5, 80, E], ['no_kutter', 48.6, 53.6, 0.1], ['no_kutter', 116.6, 37.4, 1.4], ['no_kutter', -86, 28.6, 0.5], ['no_vene_a', -47.6, 41.4, 1.2], ['no_vene_a', 13.4, 36.0, 0.2], ['no_vene_a', -20.6, 27.4, 0.5], ['no_vene_a', 24.6, 27.2, 2.6], ['no_vene_a', 84.6, 47.6, 1.4], ['no_vene_a', -92.4, 6.6, 0.4], ['no_vene_a', 55.4, 12.6, 0.8], ['no_vene_a', 35.4, -1.6, 0.3], ['no_vene_a', -46.4, -1.8, 1.7]] as const) things.add(n, x, z, a, { y: SEA + 0.02 });
  for (const [x, z, a] of NAUSTS) things.add('no_naust', x, z, a, { y: 1.3 });
}
function farm(things: Things) {
  const { x, z } = FARM; things.put('no_lofthus', [[x - 11, z - 5, S]]); things.put('no_fjos', [[x + 19, z + 5, S]]); things.put('no_stabbur', [[x + 3, z - 17, S]]); things.put('well', [[x + 1.5, z - 4.6, 0.4]]); things.put('woodpile', [[x - 20.4, z - 6, W], [x + 9.6, z + 5.6, E]]); things.put('trough', [[x + 8.4, z + 12.4, 0.2]]); things.put('cart', [[x + 6.4, z - 9.6, 1.9]]); things.put('lumberstack', [[x - 13.6, z - 13.6, 0.1]]);
  /* stone fences round the home field, with gaps where the ways go through */ const skip = (a: number, b: number) => onWay(a, b) < 3.4; const wall = (...p: P2[]) => things.row('feldmauer', p, 3.9, { skip });
  wall([-222, -16], [-212, -40], [-196, -58], [-176, -66]); wall([-128, -44], [-126, -22]); wall([-128, 2], [-138, 14], [-152, 26], [-164, 42]); wall([-206, 48], [-216, 30], [-222, 6], [-222, -16]); wall([-190, -14], [-181, 6], [-174, 24]);
  for (const [a, b, c] of [[-206, -28, 0.4], [-200, -22, 0.4], [-206, -6, 0.2], [-199, 2, 0.2], [-168, 8, -0.3], [-160, 14, -0.3], [-152, 2, -0.2], [-186, 34, 0.6], [-178, 42, 0.6], [-146, 12, -0.5]]) things.put('no_hesje', [[a, b, c]]);
}
function church(things: Things) {
  const { x, z } = CHURCH; things.add('no_kirkko', x, z, S); const skip = (a: number, b: number) => onWay(a, b) < 2.4, p: P2[] = [[x - 21, z + 17], [x + 22, z + 17], [x + 24, z - 6], [x + 19, z - 15]]; things.row('feldmauer', p, 3.9, { skip }); things.row('feldmauer', [[x - 21, z + 17], [x - 23, z - 4], [x - 19, z - 15]], 3.9, { skip });
  /* graves in rows, a little crooked */ const r = new Rng(1862); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) for (let j = 0; j < 7; j++) { const a = x + s * (8.6 + i * 3.2), b = z - 8 + j * 3.3; if (onWay(a, b) < 2 || r.next() < 0.24) continue; things.add(r.next() < 0.5 ? 'grave_wood' : r.next() < 0.6 ? 'grave_stone' : 'grave_iron', a + r.range(-0.2, 0.2), b + r.range(-0.2, 0.2), r.range(-0.14, 0.14)); }
}
function battery(things: Things, land: Land) {
  const { x, z } = GUNS; for (const [a, b, c] of [[x - 12, z + 9, 0.12], [x + 13, z + 13, -0.1]]) { const y = land.height(a, b) - 0.02; things.add('no_tykkikehto', a, b, c, { y }); things.add('no_tykki', a, b, c + (c > 0 ? 0.3 : -0.35), { y: y + 0.02 }); }
  things.put('no_koia', [[212, 34, W]]); things.add('regelbau', 178, 15, F(-1, 0.12)); things.put('kisten_de', [[x - 4.4, z + 2.6, 0.3], [x + 6, z + 5.2, 2.8], [x + 4, z - 6, 1.2]]); things.put('laatikko', [[x - 7.4, z + 1.2, 0.2], [x + 15, z + 7, 1.1]]); things.put('hylsyt', [[x - 13, z + 5, 0.5], [x + 12, z + 9.4, 2]]); things.put('radio', [[x - 1.6, z - 7.4, 0.1]]);
  /* walls of loose stone: here nobody can dig */ for (const p of [[[172, 58], [177, 63.5], [184, 64.6]], [[197, 66], [204, 69], [212, 68]], [[187, 48], [191, 50], [196, 50.4], [201, 52]], [[168, 47], [166, 41.5]], [[183, 33], [188, 28.4], [195, 27.6]], [[203, 27], [209, 22.4]], [[218, 40], [221, 47], [219, 54]]] as P2[][]) things.row('feldmauer', p, 3.9, { skip: (a, b) => onWay(a, b) < 2.4 });
  for (const [a, b, c, d] of [[173, 52, -1, 0.4], [199, 31, 0.3, -1], [188.4, 58.4, -0.2, 1], [216, 58, 1, 0.4]]) things.put('nest', [[a, b, F(c, d)]]); for (const [a, b, c] of [[160, 66, 0.3], [156, 59, 1.4], [226, 58, 0.4], [170, 34, 1.2], [152, 35, 1.3]]) things.put('stacheldraht', [[a, b, c]]);
  things.put('no_fyr', [[230, 64, N]]);
}
function racks(things: Things, land: Land) {
  const r = new Rng(77), lay = (x0: number, z0: number, x1: number, z1: number, yaw: number, full: number) => { const c = Math.cos(yaw), s = Math.sin(yaw), mx = (x0 + x1) / 2, mz = (z0 + z1) / 2; for (let v = z0 - mz; v <= z1 - mz; v += 7.7) for (let u = x0 - mx; u <= x1 - mx; u += 9.4) { const x = mx + u * c + v * s, z = mz - u * s + v * c; let ok = foot(x) - z < -14 && r.next() > 0.12; for (const [a, b] of [[0, 0], [4.2, 2.6], [-4.2, 2.6], [4.2, -2.6], [-4.2, -2.6]]) { const X = x + a * c + b * s, Z = z - a * s + b * c; if (onWay(X, Z) < 1.9 || inside(X, Z) < 6 || Math.abs(land.height(X, Z) - land.height(x, z)) > 0.24 * Math.hypot(a, b)) ok = false; } if (!ok || things.items.some((t) => Math.hypot(t.x - x, t.z - z) < 8.4 && !/hjell/.test(t.n))) continue; const q = r.next(), n = q < full ? 'no_hjell_a' : q < full + 0.32 ? 'no_hjell_b' : 'no_hjell_c'; RACKS.push([n, x, z, yaw]); things.add(n, x, z, yaw); } };
  lay(-18, -88, 46, -36, 0.06, 0.5); lay(60, -56, 98, -30, -0.18, 0.3); lay(-118, -48, -92, -26, 0.24, 0.35); lay(-96, -12, -88, -10, 0, 0.4);
  things.put('no_verkot', [[-24, 71.4, 0.1], [-18, 70.2, 0.1], [29, 69, -0.1], [-94, -26.6, 0.1], [14, -27.6, 0], [70, -14, -0.8], [-114, 6.6, 1.1], [-140, 46, 0.8]]); things.put('no_vene_b', [[-116.4, 13.8, 0.9], [-147, 58, 0.6], [-152, 62, 0.8], [-100, 1.6, 0.4], [66, -11, 1.0], [-20, 63.6, 1.3], [-196, 70, 0.4], [33.6, 65.8, 0.3]]);
}
function roads(things: Things) {
  /* what one can take cover behind along the roads and on the shelf */ const skip = (a: number, b: number) => onWay(a, b) < 2.3; const wall = (...p: P2[]) => things.row('feldmauer', p, 3.9, { skip });
  wall([-112, -7.6], [-101, -11], [-90, -12.8]); wall([-50, -28.6], [-36, -29]); wall([-14, -27.4], [6, -27]); wall([44, -23], [54, -20.6]); wall([-60, -68], [-44, -68.6]); wall([-116, -80], [-104, -80]); wall([74, -50], [90, -56]); wall([108, -58], [120, -61]); wall([80, -2], [90, 0.4]); wall([160, -80], [176, -74]); wall([190, -50], [206, -46]); wall([196, -8], [206, -12]); wall([132, 38], [136, 46]);
  for (const [n, x, z, a] of [['nest', -30, -26.4, F(-1, 0)], ['nest', 20, -27, F(-1, 0)], ['nest', 68, 1.6, F(-1, -0.4)], ['nest', -98, -87, F(-1, 0.3)], ['nest', -58, -72, F(1, 0.3)], ['nest', 100, 3, F(-1, 0)], ['nest', 140, 60, F(-1, -0.4)], ['nest', 26, 74, F(-0.3, -1)], ['nest', -20, 73.4, F(-0.4, -1)], ['sandbags', 3, 40.8, S], ['sandbags', 9.4, 43.4, S], ['sandbags', 33, 47.6, E], ['sandbags', -19, 47, E]] as const) things.add(n, x, z, a);
  things.put('stapel', [[-84, -27.4, 0.1], [2, -33, 0], [120, 21, 1.2], [-126, -18.4, 0.2]]); things.put('lumberstack', [[78, 0.2, 0.7], [-46, -20.2, 0.1], [36, -17, 0.1]]);
  /* poles for the telegraph beside the road */ let run = 0; const p: P2[] = [[-184, -10.2], [-170, -16], [-146, -8], [-120, -10], [-96, -15], [-72, -18], [-42, -20], [-8, -18.2], [24, -17], [50, -13]]; for (let i = 1; i < p.length; i++) { const [a, b] = p[i - 1], [c, d] = p[i], L = Math.hypot(c - a, d - b); for (let u = 32 - run; u < L; u += 32) things.add('telegraph', a + ((c - a) * u) / L, b + ((d - b) * u) / L, F(d - b, a - c)); run = (run + L) % 32; }
}
function camps(things: Things) {
  /* landed this morning: boats on the beach, crates carried up behind the first wall */ const { uk, de } = BASES; things.add('lcvp', -238, 95.6, N, { y: SEA - 0.35 }); things.add('lcvp', -250, 97, N + 0.12, { y: SEA - 0.4 }); things.add('lcvp', -222, 96.4, N - 0.1, { y: SEA - 0.4 });
  for (const [n, x, z, a] of [['no_laatikot', uk.x - 6, uk.z + 9, 0.3], ['crate_supply', uk.x - 8.4, uk.z - 6, 0.4], ['crate_supply', uk.x - 7.2, uk.z - 6.6, 1.1], ['radio', uk.x - 2, uk.z + 11, 0.2], ['maptable', uk.x + 3, uk.z - 9, 0.4], ['paarit', uk.x - 10, uk.z + 2, 1.2], ['bagpile', uk.x + 7, uk.z + 9.6, 0.2], ['nest', uk.x + 14, uk.z - 10, F(1, -0.6)], ['nest', uk.x + 15, uk.z + 7, F(1, 0)], ['no_vene_b', uk.x + 5, uk.z + 14, 0.4]] as const) things.add(n, x, z, a);
  for (const [n, x, z, a] of [['no_koia', de.x + 6, de.z - 14, S], ['kisten_de', de.x + 9, de.z - 2, E], ['kisten_de', de.x + 9.4, de.z + 3, E], ['fieldkitchen', de.x + 6, de.z + 10, 2.2], ['drums', de.x - 3, de.z - 11.6, 0.4], ['stapel', de.x - 1, de.z + 13, 0.1], ['maptable', de.x + 2, de.z - 7.6, 0.2], ['nest', de.x - 14, de.z + 8, F(-1, 0.4)], ['nest', de.x - 15, de.z - 8, F(-1, 0)], ['radio', de.x + 7.4, de.z + 6.4, 1.5]] as const) things.add(n, x, z, a);
}
function rocks(things: Things, land: Land) {
  const r = new Rng(911), busy = (x: number, z: number, d: number) => things.items.some((t) => Math.hypot(t.x - x, t.z - z) < d + (/tran|kirkko|fjos|lofthus|regelbau/.test(t.n) ? 13 : /rorbu|hjell|koia|naust|stabbur|kehto/.test(t.n) ? 6 : 1.6)); let n = 0;
  for (let k = 0; k < 9000 && n < 620; k++) { const x = r.range(-270, 270), z = r.range(-126, 100), d = inside(x, z), q = islet(x, z), h = land.height(x, z), w = onWay(x, z), wall = z - foot(x); if (h < -0.9 || covered(x, z) || wall < 2 || (z < -40 && Math.abs(x) > 262)) continue;
    const shore = (d > -4 && d < 7 && !(x > 74 && x < 118 && z > 4)) || (q > -3 && q < 3), scree = wall < 18, bare = land.surf[land.index(x, z)] === 4, m = noise(x / 13, z / 13, 961); if (r.next() > (shore ? 0.55 : scree ? 0.6 : bare ? 0.3 : meadow(x, z) > 0.4 ? 0.01 : 0.10) * (0.5 + m)) continue;
    const big = r.next() < (scree ? 0.34 : 0.16); if (w < (big ? 4 : 2.6) || (Math.hypot(x - BASES.uk.x, z - BASES.uk.z) < 16 || Math.hypot(x - BASES.de.x, z - BASES.de.z) < 17) || busy(x, z, big ? 2.6 : 1.4)) continue; n++; things.stone(big ? (r.next() < 0.5 ? 'rockC' : 'rockA') : r.next() < 0.7 ? 'rockB' : 'rockA', x, z, big ? r.range(1.0, 1.9) : r.range(0.45, 0.95)); }
}
export function dress(m: Lofoten) { const { things, land } = m; village(things, land); farm(things); church(things); battery(things, land); camps(things); roads(things); racks(things, land); rocks(things, land); }
