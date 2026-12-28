import { Rng } from '../core/Rng';
import { Things, type Land } from './Land';
import { BASES, BAY, HARBOUR, MILLS, QUAY, RISERS, fromBay, level } from './rodosplan';
import { WALLS, YARD } from './rodossites';
import { ROCK } from './rodosclay';
import { MOLES, SPOTS, WIDE } from './rodostown';
/** The small things of Rhodes: boats at the quay, nets, tables, pots, carts, washing, and what the two armies brought. */
const RAD = Math.PI / 180, N = Math.PI / 2;
export function props(things: Things, land: Land) {
  const r = new Rng(77), at = (n: string, R: number, a: number, y: number, turn = 0) => { const [x, z] = fromBay(R, a); things.add(n, x, z, -a * RAD + turn, { y }); }, T = (n: string, x: number, z: number, yaw = 0, y?: number) => things.add(n, x, z, yaw, y === undefined ? {} : { y });
  // ---- boats: big ones along the quay, small ones between them
  for (const [n, a, t] of [['kaiki_a', -57, 0.02], ['kaiki_b', -34, 3.16], ['kaiki_a', 9, 3.1], ['kaiki_b', 33, 0], ['kaiki_a', 66, 0.03]] as const) at(n, BAY.r - 1.95, a, 0, t); for (const [a, R, t] of [[-46.5, 43.6, 0.3], [-20, 44.2, 1.4], [-13, 43.8, 1.75], [21.5, 44.1, 0.1], [47, 43.6, 1.3], [52.5, 43.9, 1.6], [79, 43.8, 0.2], [-74, 40, 0.8]] as const) at('soutuvene', R, a, 0.02, t);
  for (const [n, x, z, yaw, up] of [['soutuvene', 201, 88.6, 0.4, 0.22], ['soutuvene', 192.6, 85.2, 0.9, 0.22], ['kaiki_b', 32.5, -124.4, 1.1, 0.5]] as const) T(n, x, z, yaw, land.height(x, z) + up);
  // ---- the quay: bollards, lamps, boats on trestles, nets, boxes, tables under awnings
  for (let i = -7; i <= 7; i++) at('pollari_r', BAY.r + 0.75, i * 12 + 5.4, QUAY); for (let i = -3; i <= 3; i++) at('lyhtypylvas', BAY.r + 2.1, i * 25 + 2, QUAY);
  for (const [n, a, R, t] of [['pukkivene', 47.5, 51.6, 0.25], ['pukkivene', -29, 51.4, -0.2], ['pukkivene', 77, 52.2, 1.2], ['verkkoteline', 58, 50.6, 0.3], ['verkkoteline', 63.4, 52.8, -0.4], ['verkkoteline', -41, 50.4, 0.1], ['verkkoteline', -5, 50.2, 0.5], ['verkkoteline', 84, 55.4, 1.4], ['kalalaatikot', 53, 49.6, 0.2], ['kalalaatikot', -50, 49.4, 0.1], ['kalalaatikot', -35.4, 52.6, 1.2], ['kalalaatikot', 13.6, 49.6, 0], ['kalalaatikot', 28.4, 52, 1.0], ['kalalaatikot', 70, 49.8, 2.2], ['karryt', -16.4, 52.2, 0.7], ['karryt', 37.6, 53.4, 2.4], ['crate_supply', -52.4, 50.1, 0.4], ['crate_supply', 12.0, 50.8, 0.9], ['crate_supply', 71.6, 51.2, 0.2], ['penkki_r', -23.4, 50.2, 0], ['penkki_r', 4.4, 50.4, 0], ['penkki_r', 22, 50.4, 0], ['fueldrum', -36.6, 50.6, 0], ['drums', 80.6, 50.4, 0.5]] as const) at(n, R, a, QUAY, t);
  for (const [a, R] of [[-66.6, 53.6], [-62.2, 53.8], [0.6, 54.0], [-9.6, 53.8]] as const) { at('aurinkokatos', R, a, QUAY, 0.03); at('kahvipoyta', R, a, QUAY, 0.5); } at('kahvipoyta', 50.2, -64.6, QUAY, 1.1); at('kahvipoyta', 50.6, -6.0, QUAY, 2.1);
  for (const { a, b } of MOLES) { const t = 0.62; T('kalalaatikot', a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0.7, QUAY); }
  // ---- beside the front doors
  const CORNER = ['iso_ruukku', 'tinarivi', '', 'ruukut_r', 'iso_ruukku', '', 'penkki_r', 'tinarivi', ''] as const; SPOTS.forEach((s, i) => { const w = WIDE[s.n.split('@')[0]]; if (!w || s.n.startsWith('holvit') || s.n.startsWith('kahvio')) return; const y = level(s.ring), k = CORNER[(i * 5 + s.ring) % CORNER.length], R = RISERS[s.ring].r - 8.6 - (k === 'ruukut_r' ? 0.85 : k === 'penkki_r' ? 0.45 : 0.62), side = i % 2 ? 1 : -1, u = side * (w / 2 - (k === 'penkki_r' ? 1.1 : k === 'ruukut_r' ? 1.0 : 0.55)); if (k) at(k, Math.hypot(R, u), s.a + Math.atan(u / R) / RAD, y, Math.atan(u / R)); });
  for (const [n, k, a, off, t] of [['pyykki_r', 1, -47, 0.55, 0], ['pyykki_r', 2, -36.6, 0.55, 0], ['pyykki_r', 4, -15.6, 2.6, 0.3], ['crate_supply', 1, -66, 2.2, 0.3], ['crate_supply', 4, 44, 2.4, 1.0], ['kaivo_r', 4, 14, 5.6, 0.4], ['penkki_r', 4, 21, 0.8, 0], ['penkki_r', 4, 2, 0.8, 0]] as const) at(n, RISERS[k - 1].r + off, a, level(k), t);
  // ---- the square: fountain, tables of the coffee house, benches round the plane tree
  at('lahde', 86.2, 22.6, level(2), 0.3); at('kahvipoyta', 85.2, 17.4, level(2), 0.2); at('kahvipoyta', 83.2, 18.3, level(2), 1.4); at('penkki_r', 87.4, 31.4, level(2), 0.1); at('penkki_r', 84.6, 33.2, level(2), 1.67); at('karryt', 81.2, 33.6, level(2), 0.2); at('kalalaatikot', 89.4, 28.6, level(2), 0.1);
  // ---- the castle yard, the monastery, the mills
  for (const [n, x, z, t] of [['crate_supply', 70.6, -52, 0.3], ['crate_ammo_de', 0, 0, 0], ['penkki_r', 72.4, -46.4, 0], ['drums', 71, -72.4, 0.4], ['crate_supply', 90, -73.6, 0.1], ['kanisterit_r', 104.4, -73.4, 0.1], ['karryt', 74.4, -69.2, 0.8]] as const) if (x) T(n, x, z, t, ROCK.top); for (const [x, z, t] of [[107.4, -54.2, -N], [70.4, -65.4, N]] as const) T('sandbags', x, z, t, ROCK.top);
  { const y = land.height(205, 5) + 0.02, Q = YARD; for (const [n, x, z, t] of [['iso_ruukku', 189.4, 0.6, 0], ['iso_ruukku', 189.4, 9.4, 0], ['ruukut_r', Q.x1 - 2.2, 2.0, 1], ['penkki_r', 203.6, 6.6, N], ['penkki_r', 196.4, 18.8, 0], ['karryt', 191.4, 17.0, 0.5], ['crate_supply', 223.6, 9.6, 0.2], ['tinarivi', 215.6, 17.6, 0], ['pyykki_r', 220, -6.6, 0.1], ['drums', 187, -7, 0.2]] as const) T(n, x, z, t, y); }
  for (const [n, x, z, t] of [['karryt', -209.6, -39.4, 0.8], ['crate_supply', -200, 1.8, 0.4], ['ruukut_r', -216.8, -11.6, 1.2], ['pyykki_r', -222.4, -20.6, 0.4], ['kaivo_r', -213.4, -20.6, 0], ['penkki_r', -201.2, -9.2, 0]] as const) T(n, x, z, t);
  // ---- dry walls over the ridge and the fields
  const dry = (l: readonly (readonly [number, number])[], hole = 0.12) => { const from = things.items.length; things.row('aita_ra', l as [number, number][], 2.6, { skip: () => r.next() < hole }); for (let i = from; i < things.items.length; i++) { const q = r.next(); if (q > 0.45) things.items[i].n = q > 0.88 ? 'aita_rc' : 'aita_rb'; } };
  dry([[-222, -58], [-216, -47], [-216, -36]]); dry([[-196, -58], [-193, -40], [-191, -26]], 0.2); dry([[-190, -8], [-187, 8], [-185, 24]], 0.2); dry([[-222, -4], [-227, 8], [-225, 24]]); dry([[-207, 34], [-192, 40]], 0.1); dry([[-210, 60], [-196, 56], [-186, 58]], 0.15); dry([[-232, -30], [-241, -22]], 0); dry([[-196, 6], [-204, 14]], 0);
  T('kappeli_r', -72, -97, 2.4); T('kappeli_r', 98, 24, -2.2); T('kaivo_r', 146, 40, 0.4); T('karryt', 139, 46, 1.2); T('crate_supply', 108, 40.4, 0.4); T('tupa_r', 128, 77.5, Math.PI + 0.1); T('tupa_r', -118.6, -92.6, 0.3); T('olkikasa', -106, -97, 1);
  // ---- the camps; u = towards the front, v = to the side
  for (const [side, b, s] of [['de', BASES.de, 1], ['it', BASES.it, -1]] as const) { const de = side === 'de', P = (n: string, u: number, v: number, fu: number, fv: number) => T(n, b.x + u * s, b.z + v * s, Things.face(fu * s, fv * s)); P(de ? 'teltta_rd' : 'teltta_ri', -6.6, -9, 1, 0.2); P(de ? 'teltta_rd' : 'teltta_ri', -7, 7.4, 1, -0.1); P(de ? 'varasto_rd' : 'varasto_ri', 1.4, -10.4, 0.3, 1); P(de ? 'varasto_rd' : 'varasto_ri', 3.4, 9.6, 0.2, -1); P('kanisterit_r', -1.4, 11.2, 1, 0.4); P('maptable', -5.6, -0.4, 1, 0.1); P('sandbags', 12, 5.4, 1, 0); P('sandbags', 11.4, -6.6, 1, 0.1); }
  void HARBOUR; void MILLS; void WALLS;
}
/** Grey limestone that breaks through the thin soil: groups of boulders on the ridge, on the slopes round the town and above the coves. Most are high enough to kneel behind. */
export const OUTCROPS: readonly (readonly [number, number, number, number])[] = [
  /* x, z, how wide, how many: the ridge */ [-226, -46, 9, 7], [-190, -52, 7, 6], [-222, 26, 9, 7], [-200, 50, 8, 6], [-174, 84, 9, 7], [-238, -76, 9, 6], [-184, -76, 7, 5], [-244, 24, 7, 5], [-252, -28, 6, 4],
  /* the slopes north of the town */ [-96, -50, 8, 6], [-66, -38, 7, 5], [-18, -78, 9, 7], [6, -30, 6, 4], [-128, -66, 8, 6], [-40, -84, 6, 4], [-4, -98, 8, 6], [22, -92, 7, 5], [-150, -112, 9, 7], [-86, -112, 8, 5],
  /* between town, castle and monastery */ [92, -2, 7, 5], [66, 16, 6, 5], [104, 6, 6, 4], [86, 48, 8, 6], [60, 46, 6, 4], [116, -26, 7, 6], [164, -30, 8, 6], [166, 22, 6, 5], [178, 34, 7, 5], [196, 38, 6, 4], [160, 74, 7, 5], [118, 82, 7, 5], [74, 90, 7, 5], [214, -34, 8, 6], [238, 14, 7, 5], [244, 44, 9, 7], [190, -66, 8, 6], [236, -72, 9, 7], [172, 60, 6, 4], [232, 66, 8, 6], [142, -52, 6, 4],
];
export function outcrops(things: Things, land: Land, way: (x: number, z: number) => number) {
  const r = new Rng(431), near = (x: number, z: number, d: number) => things.items.some((t) => (t.x - x) ** 2 + (t.z - z) ** 2 < d * d);
  for (const [cx, cz, w, n] of OUTCROPS) for (let i = 0, k = 0; i < n && k < 40; k++) { const a = r.range(0, 6.283), q = w * Math.sqrt(r.next()) * (i ? 1 : 0.2), x = cx + Math.cos(a) * q, z = cz + Math.sin(a) * q * 0.7, big = i < 2 + n / 4; if (way(x, z) < (big ? 3.4 : 2.4) || near(x, z, big ? 3.6 : 2.4) || land.height(x, z) < 1) continue; i++; things.stone(big ? (r.next() < 0.6 ? 'rockC' : 'rockA') : 'rockB', x, z, big ? r.range(0.95, 1.7) : r.range(0.5, 1.0)); }
}
