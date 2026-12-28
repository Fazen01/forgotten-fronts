import { Things, type Land } from './Land';
import { ABBEY, CASTLE, MILLS, SEA } from './rodosplan';
import { INNER, ROCK, SHAFTS, along, type Path } from './rodosclay';
import type { P2 } from './shapes';
/** The castle on its rock, the monastery, the windmills and the walls of the olive terraces. */
const { PI, atan2, hypot, cos, sin } = Math, N = PI / 2;
/** The four corners of the castle, middle of the walls. */
export const WALLS = { x0: 64, x1: 110.8, z0: -76, z1: -44 } as const;
export const TEMPLE = { x: 97.6, z: -62.4, y: ROCK.top + 1.04 } as const;
export function castle(things: Things) {
  const Y: number = ROCK.top, W = WALLS, T = (n: string, x: number, z: number, yaw = 0, y = Y) => things.add(n, x, z, yaw, { y });
  for (let i = 0; i < 5; i++) { T('l_muuri', W.x0 + 7.4 + 8 * i, W.z1, 0); T(i === 3 ? 'l_takaportti' : 'l_muuri', W.x0 + 7.4 + 8 * i, W.z0, PI); }
  const mid = (W.z0 + W.z1) / 2; T('l_portti', W.x0, mid, -N); for (const s of [-1, 1]) T('l_muuri', W.x0, mid + s * 8.7, -N); T('l_muuri', W.x1, mid + 8.3, N); T('l_aukko', W.x1, mid, N); T('l_murtunut', W.x1, mid - 8.5, N);
  T('l_paatorni', W.x0, W.z1, 0); T('l_torni', W.x1, W.z1, 0); T('l_torni', W.x1, W.z0, N); T('l_torni', W.x0, W.z0, PI); T('l_portaat', 78.6, W.z1 - 1.74, PI); T('l_portaat', 80, W.z0 + 1.74, 0);
  // the temple, looking west over the town; what fell lies beside it
  const P = TEMPLE; T('l_temppeli', P.x, P.z); T('l_pylvaat', P.x - 7.1, P.z, -N, P.y); T('l_pylvas', P.x - 4.1, P.z - 4.05, 0.3, P.y); T('l_tynka', P.x - 1.2, P.z - 4.05, 1, P.y); T('l_tynka', P.x - 4.1, P.z + 4.05, 2, P.y); T('l_pylvas', P.x + 7.2, P.z - 4.05, 1.4, P.y); T('l_pylvas', P.x + 4.4, P.z - 4.05, 2.4, P.y); T('l_rummut', P.x + 0.6, P.z + 7.2, 0.12); T('l_rummut', P.x - 11.2, P.z - 6.2, 1.9);
  SHAFTS.forEach(([x, z], i) => T('l_kaivo', x, z, 0.2 + i));
  // low walls on both sides of the open stairs down to the cistern
  { const w = INNER.hidden as Path, L = along(w, 94, -47.9)[3], at = (s: number): [number, number, number] => { let q = s; for (let i = 0; i + 1 < w.p.length; i++) { const [ax, az] = w.p[i], [bx, bz] = w.p[i + 1], l = hypot(bx - ax, bz - az); if (q <= l || i === w.p.length - 2) return [ax + ((bx - ax) * q) / l, az + ((bz - az) * q) / l, atan2(-(bz - az), bx - ax)]; q -= l; } return [0, 0, 0]; }; for (const s of [L - 3.4, L - 5.9, L - 8.2]) for (const k of [-1, 1]) { const [x, z, a] = at(s); T('l_kaide', x + sin(a) * 1.42 * k, z + cos(a) * 1.42 * k, a); } const [x, z, a] = at(L - 10.0); T('l_kaide', x, z, a + N); }
}
/** The yard of the monastery: x0, z0, x1, z1. */
export const YARD = { x0: ABBEY.x - 21, x1: ABBEY.x + 21, z0: ABBEY.z - 15, z1: ABBEY.z + 15 } as const;
export function abbey(things: Things, land: Land) {
  const Q = YARD, H = land.height(ABBEY.x, ABBEY.z), T = (n: string, x: number, z: number, yaw = 0, y?: number) => things.add(n, x, z, yaw, y === undefined ? {} : { y }), y = H + 0.02;
  for (let i = 0; i < 5; i++) { const z = Q.z0 + 3 + 6 * i; T(i === 2 ? 'portti_r' : 'm_muuri', Q.x0, z, -N, y); T(i === 1 ? 'm_ovi' : 'm_muuri', Q.x1, z, N, y); } for (let i = 0; i < 7; i++) { const x = Q.x0 + 3 + 6 * i; T(i === 4 ? 'm_ovi' : 'm_muuri', x, Q.z1, 0, y); T(i === 5 ? 'm_aukko' : 'm_muuri', x, Q.z0, PI, y); }
  for (const x of [Q.x0, Q.x1]) for (const z of [Q.z0, Q.z1]) T('m_pilari', x, z, 0, y); T('kirkko_r@red', 211.5, 6.6, -N, y); T('sellit', 201.5, Q.z0 + 4.2, 0, y); T('tupa_r', 219.6, 15.4, PI, y); T('kaivo_r', 194.6, 13.2, 0.5, y);
}
export const ALONI = { x: -214, z: 10 } as const;
export const MILL = [[-205.5, -46, 0.6, 'mylly_r'], [-203, -2.5, -0.5, 'mylly_r'], [-199.5, 24, 0.2, 'mylly_r'], [-212, -30.5, 1.8, 'mylly_rb']] as const;
export function mills(things: Things) { for (const [x, z, yaw, n] of MILL) things.add(n, x, z, yaw + 1.2); things.add('tupa_r', -221, -14.5, N); things.add('aloni', ALONI.x, ALONI.z, 0.4); things.add('olkikasa', ALONI.x - 7.4, ALONI.z + 5.2, 0.8); }
void MILLS; void CASTLE; void SEA; export type { P2 };
