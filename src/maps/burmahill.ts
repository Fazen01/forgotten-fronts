import type { Burma } from './burma';
import { HILL, FLIGHT, stairAt } from './burmaplan';
/** What stands on the hill: the court with the great pagoda, the four ways up, the ring path halfway. */
const W = -Math.PI / 2, PI = Math.PI;
/** The three stairways: which way they climb, and where one stands who is s metres from the middle and v to the right of the axis (looking up). */
export const WAYS = [{ id: 'w', yaw: W, at: (s: number, v = 0) => [HILL.x - s, HILL.z + v] as const }, { id: 'e', yaw: -W, at: (s: number, v = 0) => [HILL.x + s, HILL.z - v] as const }, { id: 's', yaw: 0, at: (s: number, v = 0) => [HILL.x + v, HILL.z + s] as const }] as const;
export function hillside({ things: m }: Burma) {
  const { x: X, z: Z, half: H, top: Y } = HILL, { start, up, down, land: L, run } = FLIGHT;
  for (let i = 0; i < 7; i++) for (let j = 0; j < 7; j++) m.add('b_piha', X - 24 + 8 * i, Z - 24 + 8 * j, 0, { y: Y }); m.add('b_pagoda', X, Z, 0, { y: Y });
  /* the wall round the court: from each corner to the gates */
  for (const [k, yaw] of [[0, 0], [1, PI / 2], [2, PI], [3, -PI / 2]] as const) {
    const at = (u: number): [number, number] => [X + u * Math.cos(yaw) + H * Math.sin(yaw), Z - u * Math.sin(yaw) + H * Math.cos(yaw)], put = (n: string, u: number) => m.add(n, ...at(u), yaw, { y: Y });
    if (k === 0) for (const s of [-1, 1]) { for (let i = 0; i < 5; i++) put('b_muuri', s * (26 - 4 * i)); put('b_muuri_m', s * 6.375); } else if (k === 2) for (let i = 0; i < 14; i++) put(i === 9 ? 'b_muuri_o' : 'b_muuri', -26 + 4 * i); else for (const s of [-1, 1]) { for (let i = 0; i < 6; i++) put('b_muuri', s * (26 - 4 * i)); put('b_muuri_k', s * 3.365); }
  }
  for (const [sx, sz, yaw] of [[1, 1, -PI / 2], [-1, 1, 0], [-1, -1, PI / 2], [1, -1, PI]] as const) { void yaw; m.add('b_kulma', X + sx * H, Z + sz * H, sx < 0 && sz > 0 ? 0 : sx > 0 && sz > 0 ? PI / 2 : sx > 0 ? PI : -PI / 2, { y: Y }); m.add('b_tazaung', X + sx * 21.2, Z + sz * 21.2, 0, { y: Y }); }
  /* the stairways */
  for (const w of WAYS) {
    const open = w.id === 's', put = (n: string, s: number, y = stairAt(s)) => m.add(n, ...w.at(s), w.yaw, { y });
    for (let i = 1; i <= up; i++) put(open ? 'b_avoporras' : (w.id === 'w' && i === 2) || (w.id === 'e' && i === 3) ? 'b_porras_r' : 'b_porras', start + run * i); put(open ? 'b_avotasanne' : 'b_tasanne', start + run * up + L, HILL.ring);
    for (let i = 1; i <= down; i++) put(open ? 'b_avoporras' : w.id === 'e' && i === 1 ? 'b_porras_r' : 'b_porras', start + run * up + L + run * i); put(open ? 'b_avotasanne' : 'b_tasanne', start + run * (up + down) + 2 * L, HILL.foot); put(open ? 'b_portti_s' : 'b_portti', start, Y);
  }
  for (const s of [-1, 1]) m.add('b_leijona', X + s * 7.4, Z + 78.5, 0, { y: HILL.foot - 0.1 });
}
