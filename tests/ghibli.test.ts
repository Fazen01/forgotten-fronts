import { expect, test } from 'vitest';
import { conduct, Ghibli, share, type DustDef } from '../src/battle/Ghibli';
const DEF: DustDef = { speed: 14, calm: 72, gust: 36, when: [[0.42, 0.55], [0.74, 0.84]], last: [112, 135], idle: [150, 240], seed: 6, clear: [[60, -20, 90, 0, 7]] }, dir: [number, number] = [0.47, -0.8827], make = () => new Ghibli(DEF, dir, 0.42);
const at = (g: Ghibli, s: number, y = 1.6) => ({ x: g.dir[0] * s, y, z: g.dir[1] * s });
/** A battle in which both sides lose men at a steady pace, one a little faster. */
const play = (seconds: number, a: number, b: number, g = make()) => { const battle = { tickets: [220, 220], time: 0, over: null, rules: { tickets: 220, limit: 1500 } }, came: number[] = [], calls: number[] = []; let was = true; for (let t = 0; t < seconds && Math.min(...battle.tickets) > 0; t += 0.5) { battle.time = t; battle.tickets = [220 - a * t, 220 - b * t]; g.step(0.5); conduct(g, { battle, assault: { with: (s) => { calls.push(s); } } }); const here = g.here({ x: 0, z: 0 }) > 0; if (here && !was) came.push(share(battle)); was = here; } return { came, calls, g }; };
test('the storm comes when about half of the battle is over, a second one only when both sides can still win', () => {
  const close = play(900, 0.26, 0.28); expect(close.came).toHaveLength(2); expect(close.came[0]).toBeGreaterThan(0.38); expect(close.came[0]).toBeLessThan(0.62); expect(close.came[1]).toBeGreaterThan(0.7); expect(close.came[1]).toBeLessThan(0.98);
  expect(play(900, 0.12, 0.28).came).toHaveLength(1); expect(close.calls.length).toBeGreaterThan(20); expect(Math.min(...close.calls)).toBeGreaterThan(6);
});
test('it is announced a minute and a half ahead, and a new battle starts in clear air', () => {
  const g = make(), battle = { tickets: [100, 110], time: 400, over: null, rules: { tickets: 220, limit: 1500 } }; g.follow(share(battle), true, 0); g.follow(0.5, true, 400); expect(g.near).toBe(true); expect(g.due({ x: 0, z: 0 })).toBeGreaterThan(95); g.step(60); expect(g.word({ x: 0, z: 0 })).toMatch(/^Sandstorm in \d+ s$/); g.follow(0, true, 0); expect(g.near).toBe(false); expect(g.word({ x: 0, z: 0 })).toBe('');
});
test('one sees a man at thirty metres in the worst gust, nobody at a hundred and twenty; the air under the ground stays clear', () => {
  const g = make(); g.call(-60); for (let i = 0; i < 400; i++) { g.step(0.1); const a = at(g, 0), near = g.depth(a, at(g, 27)), far = g.depth(a, at(g, 120)); expect(near).toBeLessThan(2.35 * 1.05); expect(far).toBeGreaterThan(2.35 * 1.1); expect(g.sight).toBeGreaterThanOrEqual(36); }
  expect(g.depth({ x: 65, y: 3, z: -10 }, { x: 85, y: 3, z: -5 })).toBe(0); const one = g.depth(at(g, 0), at(g, -30)), other = g.depth(at(g, -30), at(g, 0)); expect(Math.max(one, other) / Math.min(one, other)).toBeLessThan(1.35); // nobody sees much better than the one he looks at
});
test('its shadow is there before the dust, and the sun is back when it has gone', () => {
  const g = make(), p = at(g, 0, 0); g.call(20); expect(g.here(p)).toBe(0); expect(g.sun(p)).toBeLessThan(0.3); g.call(100); expect(g.sun(p)).toBe(1); g.call(-250); expect(g.sun(p)).toBe(1); expect(g.here(p)).toBe(0);
});
