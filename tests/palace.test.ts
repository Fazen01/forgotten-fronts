import { expect, test } from 'vitest';
import { newChecks } from './newchecks';
import { BASES, FLAGS, RUIN, STABLES, palace, pond } from '../src/maps/palace';
import { covered, grotto, sculpture } from '../src/maps/palaceclay';
import { hedges, NX, NZ } from '../src/maps/palacesites';
/** The palace in Courland, checked the same way as the other maps. */
const clay = (x: number, z: number) => Math.hypot(x - RUIN.x, z - RUIN.z) < 24;
newChecks('palace', { flags: FLAGS, bases: [BASES.su, BASES.de], way: 760, even: 190, row: /^(p[lpu]_|lt_|tl_|stonewall|fence)/, laid: /^(pu_lehdet|pu_vene)/, houses: /^(pl_|lt_kattila|lt_puutarhuri|tl_)|^tent/, dug: /^(p[lpu]_|lt_|tl_)/, clay, bare: 0.3, rim: 24 });
test('the hidden stair climbs from the grotto into the ruin without a gap', () => { for (let i = 0; i + 1 < grotto.length; i++) { const [a, b, c] = grotto[i], [d, e, f] = grotto[i + 1]; expect(Math.abs(f - c) / Math.hypot(d - a, e - b)).toBeLessThan(0.75); for (let t = 0.05; t < 1; t += 0.1) { const x = RUIN.x + a + (d - a) * t, z = RUIN.z - b - (e - b) * t, y = c + (f - c) * t; expect(sculpture.f(x, y + 1.1, z), `${x.toFixed(1)} ${z.toFixed(1)}`).toBeGreaterThan(0.2); } } });
test('the maze has a way in from every side, and to its heart', () => { const wall = new Set(hedges.filter((h) => h[3] === 1).map((h) => `${h[0]},${h[1]},${h[2]}`)), seen = new Set(['5,4']), q: [number, number][] = [[5, 4]]; const out = new Set<string>(); while (q.length) { const [i, j] = q.pop()!; for (const [di, dj, k] of [[1, 0, `${i + 1},${j},0`], [-1, 0, `${i},${j},0`], [0, 1, `${i},${j + 1},1`], [0, -1, `${i},${j},1`]] as [number, number, string][]) { if (wall.has(k)) continue; const a = i + di, b = j + dj; if (a < 0 || b < 0 || a >= NX || b >= NZ) { out.add(a < 0 ? 'w' : a >= NX ? 'e' : b < 0 ? 'n' : 's'); continue; } if (!seen.has(a + ',' + b)) { seen.add(a + ',' + b); q.push([a, b]); } } } expect([...out].sort()).toEqual(['e', 'n', 's', 'w']); });
test('the map is worked out only once', () => { expect(palace()).toBe(palace()); expect(covered(0, 0)).toBe(false); expect(pond(STABLES.x, STABLES.z)).toBeGreaterThan(20); });
