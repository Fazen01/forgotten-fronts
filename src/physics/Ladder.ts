import type { V3 } from '../core/math';
import { turn, type Quat } from './Chunks';
/** Something to climb. foot = middle of the lowest end, up = along the rungs' sides, n = level direction from the rungs to whoever climbs. */
export interface Ladder { owner: unknown; foot: V3; up: V3; n: V3; side: V3; len: number; /** It leans on something: only the upper side can be used. */ leans: boolean; gone: boolean }
/** How far from the rungs the climber's middle is. */
export const REACH = 0.42;
/** A ladder is a long flat box: the longest side goes up, the thinnest is the way one looks at it. */
export function ladderOf(owner: unknown, b: { c: V3; h: V3; q: Quat }): Ladder {
  const ax = [['x', b.h.x], ['y', b.h.y], ['z', b.h.z]].sort((p, q) => (p[1] as number) - (q[1] as number)).map((q) => q[0] as 'x' | 'y' | 'z'), dir = (a: 'x' | 'y' | 'z') => turn(b.q, { x: a === 'x' ? 1 : 0, y: a === 'y' ? 1 : 0, z: a === 'z' ? 1 : 0 }); let up = dir(ax[2]), n = dir(ax[0]); const side = dir(ax[1]), len = b.h[ax[2]] * 2; if (up.y < 0) up = { x: -up.x, y: -up.y, z: -up.z }; const leans = Math.abs(n.y) > 0.04; if (n.y < 0) n = { x: -n.x, y: -n.y, z: -n.z };
  const l = Math.hypot(n.x, n.z) || 1; return { owner, foot: { x: b.c.x - (up.x * len) / 2, y: b.c.y - (up.y * len) / 2, z: b.c.z - (up.z * len) / 2 }, up, n: { x: n.x / l, y: 0, z: n.z / l }, side, len, leans, gone: false };
}
/** Where the feet are after climbing s metres. sg = which side of the ladder. */
export const rung = (l: Ladder, s: number, sg: number): V3 => ({ x: l.foot.x + l.up.x * s + l.n.x * REACH * sg, y: l.foot.y + l.up.y * s, z: l.foot.z + l.up.z * s + l.n.z * REACH * sg });
