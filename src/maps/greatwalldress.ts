import type { Land, Things } from './Land';
import { BASES, BREACH, BRIDGE, FACE, HOUSES, LADDERS, LAMPS, RAIL, RAILS, TOWER_AT, TOWER_HATCH, TOWER_Y, TUNNEL, YARD, beyond, fromTower, fromTunnel } from './greatwall';
import type { P2 } from './shapes';
/** Everything on the Great Wall map that is not land, Wall or plant: courtyards, the station, the yard of the fortress, the railway, rubble. */
const N = Math.PI / 2, H = Math.PI;
export function dress(land: Land, things: Things) {
  const T = (n: string, x: number, z: number, yaw = 0, y?: number) => things.add(n, x, z, yaw, y === undefined ? {} : { y }), both = (n: string, x: number, z: number, yaw = 0, y?: number, twin = n) => { T(n, x, z, yaw, y); T(twin, -x, -z, yaw + H, y); };
  /** Wall of a courtyard along a line, in lengths of four metres (or two). */
  const wall = (n: string, ...p: P2[]) => { for (let q = 0; q + 1 < p.length; q++) { const [ax, az] = p[q], [bx, bz] = p[q + 1], dx = bx - ax, dz = bz - az, L = Math.hypot(dx, dz), yaw = Math.atan2(-dz, dx); let a = 0; while (a < L - 0.9) { const w = L - a > 3 ? 4 : 2, m = Math.min(a + w / 2, L - w / 2); T(w === 4 ? n : 'qiang_b', ax + (dx / L) * m, az + (dz / L) * m, yaw); a += w; } } };
  for (const [n, x, z, yaw] of HOUSES) T(n, x, z, yaw);
  // ---- Willow Village: the big courtyard north of the road
  T('menlou', -110, -4.7, 0); wall('qiang_a', [-119.9, -4.7], [-111.8, -4.7]); wall('qiang_a', [-108.2, -4.7], [-100.2, -4.7]); T('kiinapenkki', -112.6, -11.2, 0.3); T('ruukut', -103.2, -14.2, 1.2); T('maissi', -115.6, -15.2); T('korit', -106.4, -14.2, 0.6); T('leijona_a', -112.6, -3.5, 0); T('leijona_b', -107.4, -3.5, 0);
  // the hall in its garden, with the round gate
  T('yuemen', -87.5, -4.4, 0); wall('qiang_a', [-95.4, -4.4], [-89.6, -4.4]); T('qiang_c', -83.4, -4.4, 0); wall('qiang_a', [-95.4, -20.4], [-95.4, -12.4]); T('ruukut', -93.4, -10.8, 0.2); T('maissi', -82.8, -11.4); T('pyhakko', -95.0, -23.2, 0.4);
  // round the square
  T('mylly_kivi', -97.4, 12.4, 0.8); T('karry', -92.6, 12.6, 1.9); T('maissi', -91.4, 8.6); T('korit', -97.8, 8.8, 1); T('stele', -101.2, -2.6, 0.2); T('ruukut', -109.4, 9.6, 2.2); T('kiinapenkki', -99.4, 1.2, 1.1);
  // the farm south of the line
  wall('qiang_a', [-112.4, 45.8], [-112.4, 37.8]); T('qiang_c', -98.0, 45.9, 0.05); T('olkiaita', -106.2, 46.2, 0); T('olkiaita', -109.4, 46.4, 0.05); T('karry', -99.2, 42.2, 0.5); T('haystack', -96.6, 37.0, 0.5); T('korit', -108.6, 34.2, 2); T('maissi', -110.2, 42.4);
  // ---- the station: square, platform, train
  for (const x of [87, 93, 99, 105]) T('asemalaituri', x, -21.6, H, 0.5); T('laituriluiska', 108, -21.6, 0, 0.5); T('laituriluiska', 84, -21.6, H, 0.5); T('asemakyltti', 86.6, -20.4, 0, 0.86); T('jp_laatikot', 103.6, -21.2, 0.2, 0.9); T('kello', 91.2, -20.2, 0, 0.9); T('menlou', 110, 21.0, H); wall('qiang_a', [100.2, 21.0], [108.2, 21.0]); wall('qiang_a', [111.8, 21.0], [119.9, 21.0]); T('kiinapenkki', 112.6, 13.6, 0.3); T('ruukut', 107.8, 13.4, 0.4); T('maissi', 115.4, 11.0); T('korit', 106.4, 11.6, 0.6); T('leijona_a', 107.4, 22.3, H); T('leijona_b', 112.6, 22.3, H);
  T('yuemen', 86.5, 13.8, 0); wall('qiang_a', [78.6, 13.8], [84.4, 13.8]); T('qiang_c', 90.6, 13.8, H); wall('qiang_a', [94.6, 18.0], [94.6, 26.0]); T('maissi', 81.6, 16.6); T('ruukut', 91.6, 17.0, 1.8); T('pyhakko', 95.2, 28.6, H + 0.4);
  T('karry', 90.8, -9.2, -1.2); T('mylly_kivi', 108.6, -9.4, 0.8); T('stele', 101.4, 2.6, H + 0.2); T('korit', 82.4, 1.8, 1); T('ruukut', 108.8, -15.6, 0.6); T('karry', 99.0, -43.4, 2.8); T('haystack', 96.6, -37.0, 0.5); wall('qiang_a', [112.4, -37.8], [112.4, -45.8]); T('qiang_c', 98.0, -45.9, H); T('olkiaita', 106.2, -46.2, 0); T('olkiaita', 109.4, -46.4, 0.05); T('maissi', 110.2, -42.4);
  // ---- the railway: track through both cuttings and the tunnel, a goods train that never left, a tipped waggon as cover in the dark
  const along = (l: P2[], step: number, f: (x: number, z: number, yaw: number, i: number) => void) => { let d = step / 2, i = 0; for (let k = 0; k + 1 < l.length; k++) { const [ax, az] = l[k], [bx, bz] = l[k + 1], L = Math.hypot(bx - ax, bz - az); while (d < L) { f(ax + ((bx - ax) * d) / L, az + ((bz - az) * d) / L, Math.atan2(az - bz, bx - ax), i++); d += step; } d -= L; } };
  for (const l of RAILS) along([...l].reverse(), 5.95, (x, z, yaw) => T('rata', x, z, yaw, land.height(x, z) - 0.02)); { const n = 8, L = TUNNEL.long; for (let i = 0; i < n; i++) { const [x, z] = fromTunnel(((i + 0.5) / n - 0.5) * L, 0); T('rata', x, z, Math.atan2(-TUNNEL.dz, TUNNEL.dx), RAIL - 0.02); } }
  const onTrack = (n: string, x: number, o = 0) => { const l = RAILS[1]; for (let k = 0; k + 1 < l.length; k++) if ((l[k][0] - x) * (l[k + 1][0] - x) <= 0 && l[k][0] !== l[k + 1][0]) { const t = (x - l[k][0]) / (l[k + 1][0] - l[k][0]), z = l[k][1] + (l[k + 1][1] - l[k][1]) * t; T(n, x, z, Math.atan2(l[k][1] - l[k + 1][1], l[k + 1][0] - l[k][0]) + o, land.height(x, z)); return; } };
  onTrack('umpivaunu', 112); onTrack('avovaunu', 121.4); onTrack('hiilivaunu', 130.4); onTrack('umpivaunu', 139.6); for (const [x, y, z] of LAMPS) T('tunnelilamppu', x, z, 0, y); both('kmkivi', -58, 13.4, 0.3);
  both('kavelysilta', BRIDGE.x, BRIDGE.z, Math.atan2(-BRIDGE.dz, BRIDGE.dx), land.height(BRIDGE.x, BRIDGE.z) - 0.02);
  // ---- the yard of the fortress
  { const [x, z] = fromTunnel(-3.8, 3.5), yaw = Math.atan2(TUNNEL.dx, TUNNEL.dz); both('katos', x, z, yaw, YARD); }
  T('ting', 10.2, 7.6, 0, YARD); T('kiinapenkki', 10.2, 7.6, 0.4, YARD + 0.02); T('kiinapenkki', -9.4, -5.8, 0.2, YARD); T('pyhakko', 5.2, -11.0, 0, YARD); T('stele', -4.4, 10.9, -N, YARD); T('ruukut', 12.6, -11.4, 0.3, YARD); T('ruukut', -11.4, 11.5, 2.2, YARD); both('sandbags', -10.6, -1.2, 1.35, YARD); both('sandbags', -1.6, -9.0, 0.15, YARD); both('raunio_b', -12.4, 3.2, 0.4, YARD); T('laatikot_cn', -7.4, -9.2, 0.08, YARD); T('laatikot_cn', -98, -6, 0.6); /* Willow Village */ T('jp_laatikot', 5.4, 9.1, Math.PI + 0.1, YARD);
  // lions on both sides of each gate, and one leaf of the gate still in its hinges
  both('leijona_a', -22.9, -8.2, -N); both('leijona_b', -22.9, -1.8, -N); both('porttiovi', -16.75, -7.0, 0.06, YARD);
  // ---- the breaches: pieces of the Wall lie where they rolled
  for (const q of [1, -1]) for (const [n, s, off, a] of [['lohkare', 30, 6.2, 0.5], ['lohkare', 40.5, -6.4, 2.2], ['raunio_a', 35, 5.8, 0.2], ['raunio_a', 33.5, -6.0, 1.9], ['raunio_b', 38.4, 8.4, 1.1], ['raunio_b', 29.6, -8.8, 0.4], ['tiilia', 36.6, 3.0, 0.8], ['tiilia', 32.4, -2.8, 2], ['tiilia', 34.6, 10.4, 0.4], ['tiilia', 36.4, -10.6, 1.4], ['lohkare', 37.5, 14.5, 1.2], ['lohkare', 31.5, -15.0, 0.2]] as const) { const m = beyond(BREACH.s + (s - 34.5), off); T(n, m.x * q, m.z * q, a + Math.atan2(-m.dz, m.dx) + (q < 0 ? H : 0)); }
  // ---- the towers: a ladder up to each roof; on one stands the beacon, on the other a pavilion, so that one always knows which is which
  { const [x, z] = fromTower(TOWER_HATCH.foot, TOWER_HATCH.v), yaw = Math.atan2(TOWER_AT.dx, TOWER_AT.dz), [a, b] = fromTower(-0.6, 0.9); both('tornitikas', x, z, yaw, TOWER_Y.room); both('merkkituli', a, b, yaw, TOWER_Y.roof + 0.44, 'ting'); }
  { const at = (u: number, v: number, a: number): [number, number, number] => { const [x, z] = fromTower(u, v); return [x, z, Math.atan2(TOWER_AT.dx, TOWER_AT.dz) + a]; }, room = TOWER_Y.room + 0.02; both('laatikot_cn', ...at(3.7, 1.2, 0), room, 'jp_laatikot'); both('ruukut', ...at(-4.0, 3.9, -N), room); both('korit', ...at(-3.9, -4.1, 0.3), room); both('vartiopaikka', ...at(0.1, -3.45, H), room); const [x, z] = fromTower(3.55, 2.1); T('tulikori', -x, -z, 0.4, TOWER_Y.roof + 0.45); }
  // ---- storm ladders
  for (const [s, side, n, far] of LADDERS) for (const q of [1, -1]) { const w = beyond(s, side * (FACE + 0.06)), f = beyond(s, side * (FACE + far)); T(n, w.x * q, w.z * q, Math.atan2((f.x - w.x) * q, (f.z - w.z) * q), land.height(f.x * q, f.z * q)); }
  // ---- the camps
  const c = BASES.cn, tent = [[-12, -8, 1.5], [-12.5, 1.5, 1.6], [-11.5, 10.5, 1.75]] as const; for (const [x, z, a] of tent) both('tent_fi', c.x + x, c.z + z, a, undefined, 'teltta_jp'); both('campfire', c.x - 3, c.z + 3); both('karry', c.x + 6, c.z + 10.5, 0.6); both('laatikot_cn', c.x - 6, c.z - 12, 0.3, undefined, 'jp_laatikot'); both('fieldkitchen', c.x + 4, c.z - 12, 2.4); both('sandbags', c.x + 15, c.z - 8, N + 0.1); both('sandbags', c.x + 15, c.z + 9, N - 0.1);
}
