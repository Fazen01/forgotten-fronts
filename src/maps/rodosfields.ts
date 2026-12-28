import { Rng } from '../core/Rng';
import { smoothstep } from '../core/math';
import type { Land, Things } from './Land';
import { ABBEY, BASES, FLAGS, toBay } from './rodosplan';
import { ROCK } from './rodosclay';
import { YARD } from './rodossites';
import type { P2 } from './shapes';
/** The small fields between the town, the castle and the monastery and north of the vineyard: crooked four-sided plots with dry stone walls between them, some of yellow stubble, some of red ploughed soil, some with olives, some left to the thorns. */
export type Plot = 'stubble' | 'red' | 'olives' | 'fallow';
const TURN = 0.22, W = 37, D = 29, C = Math.cos(TURN), S = Math.sin(TURN), N0 = -11, N1 = 11, KINDS: readonly Plot[] = ['stubble', 'red', 'olives', 'stubble', 'fallow', 'red', 'olives'];
const wob = (i: number, j: number, k: number) => { const s = Math.sin(i * 127.1 + j * 311.7 + k * 74.7) * 43758.5453; return s - Math.floor(s); };
/** A corner of the plots. */
export const corner = (i: number, j: number): P2 => { const u = (i + 0.62 * (wob(i, j, 1) - 0.5)) * W, v = (j + 0.6 * (wob(i, j, 2) - 0.5)) * D; return [u * C + v * S, -u * S + v * C]; };
const quad = (i: number, j: number): P2[] => [corner(i, j), corner(i + 1, j), corner(i + 1, j + 1), corner(i, j + 1)];
const holds = (q: P2[], x: number, z: number) => { let inn = false; for (let a = 0, b = 3; a < 4; b = a++) if (q[a][1] > z !== q[b][1] > z && x < ((q[b][0] - q[a][0]) * (z - q[a][1])) / (q[b][1] - q[a][1]) + q[a][0]) inn = !inn; return inn; };
export const kindOf = (i: number, j: number) => KINDS[Math.floor(wob(i, j, 3) * KINDS.length)];
/** Which plot a place lies in. */
export function plotAt(x: number, z: number): [number, number] { const u = (x * C - z * S) / W, v = (x * S + z * C) / D, i0 = Math.floor(u), j0 = Math.floor(v); for (const [a, b] of [[0, 0], [-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, 1], [1, -1], [-1, 1]]) if (holds(quad(i0 + a, j0 + b), x, z)) return [i0 + a, j0 + b]; return [i0, j0]; }
/** Set by the map: how far from the sea a place lies, how strongly it belongs to the terraces, the vineyard or the lemon grove, how far the next way is. */
export interface Lie { inside: (x: number, z: number) => number; other: (x: number, z: number) => number; way: (x: number, z: number) => number; ridge: (x: number, z: number) => number }
/** 1 where fields are. */
export const tilled = (l: Lie, x: number, z: number) => { const [r, a] = toBay(x, z); if ((r < 113 && a > -92 && a < 84) || Math.abs(x) > 285 || z < -156) return 0; const yard = Math.max(YARD.x0 - x, x - YARD.x1, YARD.z0 - z, z - YARD.z1); return smoothstep(15, 22, l.inside(x, z)) * smoothstep(0.35, 0.1, l.other(x, z)) * smoothstep(26, 32, l.ridge(x, z)) * smoothstep(48, 53, Math.hypot(x - ROCK.x, (z - ROCK.z) * 1.12)) * smoothstep(5, 9, yard) * Math.min(1, ...Object.values(BASES).map((b) => smoothstep(17, 22, Math.hypot(x - b.x, z - b.z)))); };
/** The walls between the plots. */
export function walls(things: Things, land: Land, l: Lie) {
  const r = new Rng(907), ok = (x: number, z: number) => tilled(l, x, z) > 0.6 && l.way(x, z) > 2.7 && !FLAGS.some((f) => Math.hypot(f.x - x, f.z - z) < 8), had = things.items.slice(), free = (x: number, z: number) => !had.some((t) => (t.x - x) ** 2 + (t.z - z) ** 2 < 9);
  for (let i = N0; i <= N1; i++) for (let j = N0; j <= N1; j++) for (const [a, b] of [[1, 0], [0, 1]]) {
    if (wob(i, j, 4 + a) > 0.80) continue; const p = corner(i, j), q = corner(i + a, j + b), L = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.floor((L - 1.4) / 2.6), hole = Math.floor(r.range(0.2, 0.8) * n), ux = (q[0] - p[0]) / L, uz = (q[1] - p[1]) / L, from = (L - n * 2.6) / 2;
    for (let k = 0; k < n; k++) { const s = from + (k + 0.5) * 2.6, x = p[0] + ux * s, z = p[1] + uz * s; if (k === hole || k === hole + 1 || r.next() < 0.07 || !ok(x, z) || !ok(x + ux * 1.3, z + uz * 1.3) || !ok(x - ux * 1.3, z - uz * 1.3) || !free(x, z) || Math.abs(land.height(x + ux * 1.3, z + uz * 1.3) - land.height(x - ux * 1.3, z - uz * 1.3)) > 1.3) continue; const w = r.next(); things.row(w < 0.55 ? 'aita_ra' : w < 0.88 ? 'aita_rb' : 'aita_rc', [[x - ux * 1.3, z - uz * 1.3], [x + ux * 1.3, z + uz * 1.3]], 2.6); }
  }
}
void ABBEY;
