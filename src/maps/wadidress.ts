import { Rng } from '../core/Rng';
import { GARDENS, JESSOUR, LOTS } from './wadi';
import { FORUM, FRONT_ROOMS, HILL, KSAR, PITS, ROOMS, TOMB, TOWER, atTower } from './wadiclay';
import { Things, type Land } from './Land';
import type { P2 } from './shapes';
/** Everything in the desert that is not land, clay or plant: the white village, the Roman stones, breastworks, wrecks, the camps. */
const N = Math.PI / 2, H = Math.PI;
/** The seats of the theatre lean against the northern edge of the square, so that one can walk up over them. */
export const THEATRE = { x: 84, z: -27.4, r: 9.6 } as const;
/** Breastworks of loose stones: x, z, which way they look. Each has a small level place. */
export const SANGARS: readonly (readonly [number, number, number])[] = [[0.6, -54.6, 0.3], [27.0, -55.4, -0.3], [-9.0, -78.0, 0.7], [41.0, -82.5, -0.5], [-24.5, -5.5, -1.4], [-23.0, 11.0, -1.9], [24.5, -9.5, 1.4], [25.5, 9.0, 1.8], [-58.0, -18.0, 1.7], [-60.5, 10.5, 1.4], [54.5, -26.0, -1.6], [57.5, 31.0, -1.5], [-34.0, -31.0, 0.6], [33.0, -36.0, -2.4], [-2.0, 38.0, 0.2], [-62.0, 58.0, 1.8], [50.5, 66.5, -1.6], [116.0, -42.0, -1.2], [-112.0, 44.0, 1.5], [-128.0, 74.0, 1.2], [-92.0, 84.0, 0.4], [-146.0, 50.0, 1.7], [-104.0, 100.0, 0.2], [126.0, -62.0, -1.2], [146.0, -34.0, -1.7], [106.0, -82.0, -0.5], [142.0, 44.0, -1.8], [-148.0, -40.0, 1.6], [122.0, 52.0, -1.4]];
export function dress(land: Land, things: Things) {
  const T = (n: string, x: number, z: number, yaw = 0, y?: number) => things.add(n, x, z, yaw, y === undefined ? {} : { y }), R = (n: string, x: number, z: number, yaw = 0) => T(n, x, z, yaw, FORUM.y);
  /** Wall along a line in lengths of four metres; `last`: what stands at its end instead, fallen down. */
  const wall = (n: string, p: P2, q: P2, last?: string, half = n.replace(/_a$/, '_b')) => { const dx = q[0] - p[0], dz = q[1] - p[1], L = Math.hypot(dx, dz), yaw = Math.atan2(-dz, dx); let a = 0; while (a < L - 0.9) { const w = L - a > 3 ? 4 : 2, m = Math.min(a + w / 2, L - w / 2); T(last && a + w >= L - 0.9 ? last : w === 4 ? n : half, p[0] + (dx / L) * m, p[1] + (dz / L) * m, yaw); a += w; } };
  for (const [n, x, z, yaw] of LOTS) T(n, x, z, yaw);
  // ---- the lane: a gate, white walls with gaps, cloth over it, the market
  T('kujaportti', 15.6, 32.4, 0.42); wall('kuja_a', [12.8, 33.7], [8.9, 35.4]); T('kuja_c', 6.3, 37.2, 0.62); wall('kuja_a', [18.5, 31.1], [22.4, 31.6]); T('kuja_c', 25.4, 33.0, -0.55); wall('kuja_a', [27.6, 36.0], [28.6, 39.8]);
  T('varjo_a', 17.7, 41.4, 0.04); T('varjo_b', 17.4, 48.0, -0.06); T('varjo_a', 13.4, 57.0, -0.62); T('koju', 20.7, 37.4, -N + 0.1); T('koju', 9.0, 60.6, N + 0.5); T('mattonaru', 20.2, 54.0, 0.35); T('mattonaru', 29.9, 44.4, N + 0.2); T('penkka', 21.9, 43.6, -N); T('penkka', 11.6, 34.9, 0.42);
  T('wadikaivo', 17.0, 61.6); T('tabuna', 32.6, 63.6, -1.9); T('aasikarry', 9.9, 38.0, 2.2); T('aasikarry', 29.6, 66.6, 0.7); for (const [x, z, a] of [[21.2, 40.4, 0], [12.4, 50.6, 1.1], [16.6, 44.8, 2], [28.9, 56.2, 0.6], [18.0, 55.4, 2.6], [-4.4, 78.6, 1], [15.2, 63.0, 0.4]]) T('wadiruukut', x, z, a);
  wall('kuja_a', [30.6, 58.9], [28.9, 63.8], 'kuja_c'); wall('kuja_a', [33.6, 46.5], [40.0, 46.1], 'kuja_c'); T('kuja_c', 13.6, 66.4, -0.3);
  // ---- low clay walls round the little fields: on every side a way in
  GARDENS.forEach(([x, z, a, b], i) => { const w = a + 0.7, l = b + 0.7; wall('savi_a', [x - w, z - l], [x + w - (i % 2 ? 2.6 : 0), z - l], i % 3 ? undefined : 'savi_c'); wall('savi_a', [x - w + (i % 2 ? 0 : 2.4), z + l], [x + w, z + l], i % 3 === 1 ? 'savi_c' : undefined); wall('savi_a', [x - w, z + l - 1.8], [x - w, z - l]); wall('savi_a', [x + w, z - l + (i % 2 ? 0 : 2)], [x + w, z + l - (i % 2 ? 2 : 0)], 'savi_c'); });
  // ---- the dry walls of the terraces
  for (const [x, z, a, L] of JESSOUR) for (let u = -L / 2 + 2, k = 0; u < L / 2 - 1; u += 4, k++) if (k !== 3) T(k === 2 || k === 4 ? 'kiviaita_b' : 'kiviaita_a', x + u * Math.cos(a), z - u * Math.sin(a), a + (k === 4 ? H : 0));
  // ---- the Roman town
  R('temppeli', 98.4, 1.6, -N); R('kaari', 64.2, 1.6, N); R('pylvasrivi', 71.4, -15.7); R('pylvasrivi', 97.6, -15.7, H); for (const [x, z] of [[68, 7.4], [71.6, 7.4]]) R('romapylvas', x, z); R('tynka', 75.2, 7.4); R('tynka', 64.6, -5.6); R('romapylvas', 64.6, -9.4); R('tynka', 64.6, -13.2);
  R('rummut', 81.4, 3.8, 0.5); R('rummut', 69.4, -5.0, -0.35); R('kivet', 73.6, 2.0, 0.9); R('kivet', 86.6, 6.2, -0.4); R('kivet', 86.2, -12.6, 0.2); R('ruina_c', 94.9, -9.0, N); T('ruina_d', 94.9, -12.2, N, FORUM.y); R('ruina_b', 97.2, -5.6, H); R('ruina_a', 103.2, -12.2, -N); R('ruina_b', 103.2, -8.0, -N); R('mosaiikki', 99.0, -9.9); R('mosaiikki', 69.0, 3.9, N);
  T('teatteri', THEATRE.x, THEATRE.z, H); T('tynka', 77.4, -33.8, 0.4); T('kivet', 97.6, -31.6, 1.2); T('rummut', 72.6, -23.6, 1.4);
  // ---- the pit houses: doors, benches at the end of the rooms, carpets, jars; an oven, a well and shade in the yards
  ROOMS.forEach(([p, a, L, w], i) => { const q = PITS[p], c = Math.cos((a * Math.PI) / 180), s = Math.sin((a * Math.PI) / 180), at = (n: string, far: number, side = 0, turn = 0) => T(n, HILL.x + q.x + c * (q.r + far) - s * side, HILL.z + q.z + s * (q.r + far) + c * side, Math.atan2(-c, -s) + turn, HILL.floor); if (i % 3 !== 2) at('kuoppaovi', 1.02); const by = [0, 0, -1, 0, 1, 0, -1][i] ?? 0; /* where a passage leads on from the end of the room the bed stands at the side */ if (by) at('vuode_wadi', L - 0.62, by * (w + 0.04), -by * N); else at('vuode_wadi', 0.95 + L - 0.12 + w * 0.12); at(i % 2 ? 'matto_a' : 'matto_b', 2.9); if (i % 2 === 0) at('wadiruukut', 1.9 + (i % 4) * 0.3, (w - 0.45) * (i % 4 ? (i === 6 ? 1 : -1) : 1), i); });
  FRONT_ROOMS.forEach((r, i) => { const at = (n: string, far: number, side = 0, turn = 0) => T(n, r.x + r.c * far - r.s * side, r.z + r.s * far + r.c * side, Math.atan2(-r.c, -r.s) + turn, HILL.floor); at('vuode_wadi', r.L - 0.05); at(i % 2 ? 'matto_b' : 'matto_a', 1.9); if (i % 2) at('wadiruukut', 1.2, -0.95, i); });
  { const P = (n: string, k: number, a: number, r: number, turn = 0) => { const q = PITS[k], c = Math.cos((a * Math.PI) / 180), s = Math.sin((a * Math.PI) / 180); T(n, HILL.x + q.x + c * r, HILL.z + q.z + s * r, Math.atan2(-c, -s) + turn, HILL.floor); };
    P('palmukatos', 0, 162, 5.66); P('sakit', 0, 128, 4.4, 0.2); P('wadiruukut', 0, -66, 4.9, 1); P('penkka', 0, -118, 5.2); P('varasto_uk', 0, -171, 4.2, N); P('tabuna', 1, -140, 3.6); P('wadiruukut', 1, 118, 3.9, 2); P('sakit', 1, 178, 3.3, 0.3); P('wadikaivo', 2, -138, 2.9); P('palmukatos', 2, -80, 4.56); P('penkka', 2, 22, 4.1); P('wadiruukut', 3, 40, 3.6, 0.6); P('sakit', 3, 200, 3.0, -0.4); }
  /* the tomb of a holy man on top of the hill */ T('kubba', TOMB.x, TOMB.z, 2.5, TOMB.y);
  // ---- the Ksar: carpets hung out of the upper doors, hoisting beams, an oil mill, sacks and jars
  { const K = KSAR, f1 = K.floor + K.storey, f2 = f1 + K.storey, f3 = f2 + K.storey, n1 = -K.yz - K.back, n2 = -K.yz - 2 * K.back; for (const [n, i] of [['kilimi_a', -3], ['kilimi_c', -1], ['kilimi_b', 0]] as const) T(n, (i + 0.5) * 2.9, n1 - 0.02, 0, f2 - 0.22); for (const [n, i] of [['kilimi_b', -4], ['kilimi_a', 1]] as const) T(n, (i + 0.5) * 2.9, -K.yz - 0.02, 0, f1 - 0.2);
    for (const [n, i] of [['kilimi_a', -4], ['kilimi_b', -2], ['kilimi_c', -1], ['kilimi_a', 1]] as const) T(n, (i + 0.5) * 2.9, K.yz + 0.02, H, f2 - 0.3); T('ksartikut', 0, n1, 0, f2 - 0.35); T('ksartikut', 0, n2, 0, f3 - 0.42); T('ksartikut', 0, K.yz, H, f2 - 0.38);
    for (const [i, side] of [[-2, -1], [1, -1], [0, 1], [1, 1]] as const) T('ksarovi', i * 2.9, side * (K.yz + 0.36), side < 0 ? 0 : H, K.floor); T('ksarovi', -2.9, n1 - 0.36, 0, f1); T('ksarovi', 2.9, K.yz + 0.36, H, f1);
    T('oljymylly', -5.6, 1.7, 0.7, K.floor); T('sakit', 4.4, -3.6, 0.25, K.floor); T('aasikarry', -19.8, 5.4, 1.3); T('varjo_b', 4.9, -3.7, 0.05, K.floor); T('tabuna', 0.6, 4.9, -0.3, K.floor); for (const [x, z, y] of [[-9.6, -3.6, K.floor], [0.55, -10.9, K.floor], [-5.3, 10.9, K.floor], [6.3, 10.9, K.floor], [-8.2, -11.0, f1], [3.4, 11.0, f1]] as const) T('wadiruukut', x, z, x, y); }
  // ---- the watchtower: an outpost of the Italians in the yard and under the vaults
  { const W = (n: string, u: number, v: number, turn = 0) => T(n, ...atTower(u, v), turn + 0.19, TOWER.foot); W('telo_it', 8.2, -4.2, -0.3); W('bensakanat', -8.6, 9.6, 0.8); W('wadiruukut', -2.9, -2.6, 1); W('sakit', 2.6, 0.2, N); W('sakit', -9.4, 0.4, 1.4); W('penkka', 5.4, -5.6, H); W('wadikaivo', -7.8, 6.6 - 11.4, 0.4); }
  // ---- breastworks: below the watchtower and the Ksar, at the heads of the crossings
  for (const [x, z, to] of SANGARS) T('sangar', x, z, to);
  // ---- what the fighting left on the plain
  T('truck_burnt', -29.0, 23.4, 1.25); T('truck_shot', 52.4, 9.0, -1.0); T('sherman_d', -66.0, -37.0, 1.9); T('panzer_d', 31.0, 34.0, -1.2); T('jeep', -132.0, 11.0, 1.2); T('truck_burnt', 78.0, 41.0, 2.3);
  // ---- the dunes in the two far corners: a sheepfold with a well, and a place where the Romans broke their stone. Few come here, but whoever goes round this way finds something to hide behind
  wall('kiviaita_a', [-112, 70], [-104, 66]); wall('kiviaita_a', [-101, 69], [-98, 77]); wall('kiviaita_a', [-101, 82], [-109, 84]); wall('kiviaita_a', [-114, 80], [-114.6, 74]); T('wadikaivo', -120, 88, 0.4); T('aasikarry', -117, 84.6, 2.0); T('truck_shot', -138, 86, 0.8);
  T('rummut', 118, -72, 0.6); T('kivet', 124, -76, 1.8); T('rummut', 132, -58, 2.4); T('kivet', 112, -56, 0.2); T('tynka', 121, -66.5); T('romapylvas', 114, -66.5); T('kivet', 138, -48, 2.8); T('truck_burnt', 150, -58, 1.9);
  { const r = new Rng(77), near = (x: number, z: number) => things.items.some((t) => Math.hypot(t.x - x, t.z - z) < 4.5); for (let k = 0; k < 900; k++) { const x = r.range(-168, 168), z = r.range(-110, 110), out = Math.max(Math.abs(x) / 1.55, Math.abs(z)), a = r.next(), n = Math.floor(r.range(1, 4)); if (a > (out > 68 ? 0.34 : 0.05) || land.surf[land.index(x, z)] === 9 || land.surf[land.index(x, z)] === 6 || land.wet[land.index(x, z)] || Math.hypot(x + 14, z - 74) < 44 || Math.hypot(x + 88, z) < 40 || Math.hypot(x, z) < 30 || (x > 58 && x < 108 && z > -40 && z < 14) || Math.abs(x) > 138 && Math.abs(z) < 24 || near(x, z)) continue; for (let i = 0; i < n; i++) { const u = x + r.range(-1.6, 1.6) * i, v = z + r.range(-1.6, 1.6) * i; things.stone(i ? 'rockB' : 'rockC', u, v, i ? r.range(0.6, 1.2) : r.range(0.9, 1.35)); } } }
  // ---- ammunition within reach of every flag (that of the pit houses stands in their big yard): the watchtower, the oasis, the Ksar, the square of the Roman town
  T('varasto_it', ...atTower(-7.6, 12.2), 2.5, TOWER.foot); T('varasto_uk', -25.4, 69.0, 1.7); T('varasto_it', 8.4, 7.4, -1.9); T('varasto_it', 87.6, 9.6, 2.8);
  // ---- the camps
  for (const [cx, cz, s] of [[-152, 4, 1], [152, -4, -1]] as const) {
    // u = towards the front, v = to the side; f = where the front of a thing looks, in the same measures
    const uk = s > 0, P = (n: string, u: number, v: number, fu: number, fv: number) => T(n, cx + u * s, cz + v * s, Things.face(fu * s, fv * s)), S = uk ? 'uk' : 'it';
    P(`kuorma_${S}`, 3.5, -11.5, 1, 0.12); P(`kuorma_${S}`, -4.5, 13.6, 0.96, -0.3); P(`teltta_${S}`, -9.5, -9.0, 0.9, 0.55); P(`varasto_${S}`, -2.6, -9.2, 0.25, 1); P(`varasto_${S}`, -11.6, -1.4, 1, 0.1);
    P('varjokatos', -8.6, 7.2, 1, 0.08); P('maptable', -8.4, 7.0, 1, 0.2); P('bensakanat', -4.6, 9.9, 1, 0.4); P('viitta_wadi', 9.5, 5, 1, 0.3);
    if (uk) { P('teltta_uk', -13.6, 3.6, 1, 0); P('varasto_uk', 7.4, -13.8, -0.4, 1); P('bensakanat', -5.4, -6.6, 0.4, 1); }
    else { P('telo_it', -12.2, 3.4, 1, 0); P('telo_it', 5.2, 12.8, -0.35, -1); P('telo_it', 1.4, 13.9, -0.2, -1); P('varasto_it', 8.6, 10.9, -0.6, -1); }
  }
  void land;
}
/** Floors of the houses that lie over another floor, in the measures of tools/blender/wadi.py: x0, x1, y0, y1, height; stairs: from height 0 at y0 to `up` at y1 in so many steps. */
interface Floor { x0: number; x1: number; y0: number; y1: number; z: number; from?: number; n?: number }
const FLOORS: Record<string, Floor[]> = {
  menzel: [{ x0: -4.2, x1: 4.2, y0: -3.4, y1: 3.4, z: 3 }, { x0: 4.2, x1: 5.75, y0: -2.9, y1: 1.15, z: 3, from: 0, n: 15 }, { x0: 4.2, x1: 5.75, y0: 1.15, y1: 2.65, z: 3 }],
  dar: [{ x0: -4.5, x1: 4.5, y0: -0.18, y1: 4.5, z: 3.05 }, { x0: -4.5, x1: -1.6, y0: -4.5, y1: -0.18, z: 3.05 }, { x0: 2.68, x1: 4.18, y0: -3.3, y1: -0.18, z: 3.05, from: 0, n: 12 }],
  ghorfa: [{ x0: -2.8, x1: 2.8, y0: -2.8, y1: 2.8, z: 2.7 }, { x0: 2.8, x1: 4.4, y0: 2.34, y1: -1.3, z: 2.7, from: 0, n: 13 }, { x0: 2.8, x1: 4.4, y0: -2.9, y1: -1.3, z: 2.7 }],
};
export function storeys(houses: readonly { n: string; x: number; y: number; z: number; yaw: number }[], x: number, z: number): number[] {
  const out: number[] = []; for (const t of houses) { const l = FLOORS[t.n], dx = x - t.x, dz = z - t.z; if (!l || dx * dx + dz * dz > 64) continue; const c = Math.cos(t.yaw), s = Math.sin(t.yaw), a = dx * c - dz * s, b = -(dx * s + dz * c); if (t.n === 'dar' && Math.hypot(a - 0.75, b - 2.75) < 1.72) continue; for (const f of l) { const v = (b - f.y0) / (f.y1 - f.y0); if (a < f.x0 || a > f.x1 || v < 0 || v > 1) continue; const h = f.n ? (Math.ceil(v * f.n) / f.n) * f.z : f.z; if (h > 0.1) out.push(t.y + h); break; } }
  return out;
}
