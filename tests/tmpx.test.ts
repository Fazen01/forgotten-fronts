import { test } from 'vitest';
import { anyWorld } from './anyworld';
import { reach } from './floorscan';
import { NavGrid } from '../src/nav/NavGrid';
import { AREAS } from '../src/testrange/areas';
const env = (globalThis as unknown as { process: { env: Record<string, string> } }).process.env;
/** BOX=x0,z0,x1,z1 MAP=id : draws which cells can be reached */
test('x', async () => { const area = (AREAS as never as Record<string, { decks?: (x: number, z: number) => number[]; camps: Record<string, { x: number; z: number }> }>)[env.MAP]; const w = await anyWorld(area as never), nav = new NavGrid(w.hf, 0.75, area.decks!); nav.build(w.ph, 40); const seen = reach(nav, [Object.values(area.camps)[0]]), [a, b, c, d] = env.BOX.split(',').map(Number), L: string[] = []; for (let z = b; z <= d; z += 0.75) { let l = `${z.toFixed(1).padStart(6)} `; for (let x = a; x <= c; x += 0.75) { let i = nav.index(x, z); if (env.Y) { const q = nav.nearest({ x, y: Number(env.Y), z }, 0.4); i = q >= 0 && Math.abs(nav.point(q).y - Number(env.Y)) < 1.3 ? q : -1; } l += i < 0 ? ' ' : !nav.cost[i] ? '#' : seen[i] ? '.' : 'x'; } L.push(l); } throw new Error('\n' + L.join('\n')); }, 100000);
