import type { Land, Things } from './Land';
import { GROVE, gapAt, groveAt, onWay, slopeAt, type Rodos } from './rodos';
import { outcrops, props } from './rodosprops';
import { abbey, castle, mills } from './rodossites';
import { town } from './rodostown';
import type { P2 } from './shapes';
/** The walls that hold the olive terraces: each follows its line of equal height; gaps where one can walk up. */
export function pengers(things: Things, land: Land) {
  const { step: s, x0, x1, z0, z1 } = GROVE; for (let k = 2; k < 14; k++) {
    const N = k * s, L: (P2 | null)[] = []; for (let z = z0 - 6; z <= z1 + 8; z += 0.5) { let at: P2 | null = null; for (let x = x1 + 6; x > x0 - 8; x -= 0.5) { const a = slopeAt(land, x, z), b = slopeAt(land, x - 0.5, z); if (a < N && b >= N) { at = [x - (0.5 * (N - a)) / (b - a), z]; break; } } L.push(at && groveAt(at[0], at[1]) > 0.75 ? at : null); }
    let run: P2[] = []; const lay = () => { let need = 1.3, i = 0, at = 0; const from: P2[] = []; for (let j = 1; j < run.length; j++) { const l = Math.hypot(run[j][0] - run[j - 1][0], run[j][1] - run[j - 1][1]); while (at + l >= need) { const t = (need - at) / l; from.push([run[j - 1][0] + (run[j][0] - run[j - 1][0]) * t, run[j - 1][1] + (run[j][1] - run[j - 1][1]) * t]); need += 1.3; } at += l; }
      for (; i + 2 < from.length; i += 2) { const a = from[i], b = from[i + 2], m = from[i + 1]; if (gapAt(k, m[1]) > 0.35) continue; const yaw = Math.atan2(b[1] - a[1], a[0] - b[0]), fx = Math.sin(yaw), fz = Math.cos(yaw), back = land.height(m[0] - fx * 0.9, m[1] - fz * 0.9); if (back - land.height(m[0] + fx * 1.2, m[1] + fz * 1.2) < 0.7) continue; things.add(i % 4 ? 'penger_a' : 'penger_b', m[0], m[1], yaw, { y: back }); } run = []; };
    for (const p of L) { const q = run[run.length - 1]; if (!p || (q && Math.abs(p[0] - q[0]) > 1.6)) lay(); if (p) run.push(p); } lay();
  }
}
/** What stands on Rhodes. */
export function dress(m: Rodos) { const { things, land } = m; town(things); castle(things); abbey(things, land); mills(things); pengers(things, land); props(things, land); outcrops(things, land, onWay); }
