import { expect, test } from 'vitest';
import { Assault } from '../src/battle/Assault';
import { Battle, type Team } from '../src/battle/rules';
import type { War } from '../src/battle/War';

const FLAGS = [{ id: 'a', name: 'A', x: -100, z: 0, side: 'fi' }, { id: 'b', name: 'B', x: 0, z: 0, side: 'none' }, { id: 'c', name: 'C', x: 100, z: 0, side: 'su' }] as const;
const O = { first: [10, 10], every: [20, 20], gather: 5, last: 30 } as const;
interface Man { id: number; team: Team; down: number; out: boolean; pos: { x: number; y: number; z: number }; points: number }
/** Just enough of a battle for the attacks: flags, men who stand where they are put, and points. */
const world = (seed: number) => {
  const battle = new Battle(FLAGS as never), men: Man[] = [0, 1, 0, 1, 0, 1].map((t, id) => ({ id, team: t as Team, down: 0, out: false, pos: { x: 500, y: 0, z: 500 }, points: 0 }));
  const war = { plan: { seed, camps: { fi: { x: -150, z: 0 }, su: { x: 150, z: 0 } } }, battle, fighters: men, award: (f: Man, n: number) => (f.points += n), rethink: () => {} } as unknown as War, a = new Assault(war, O as never), log: { t: number; what: string; team: Team; at: string }[] = []; let t = 0;
  a.events.on('gather', (e) => { log.push({ t, what: 'gather', team: e.team, at: e.at.id }); }); a.events.on('begin', (e) => { log.push({ t, what: 'begin', team: e.team, at: e.at.id }); }); a.events.on('end', (e) => { log.push({ t, what: e.won ? 'won' : 'failed', team: e.attack.team, at: e.attack.at.id }); });
  return { a, battle, men, log, run: (s: number) => { for (let i = 0; i < s * 10; i++) { t += 0.1; a.fixed(0.1); } } };
};
test('an attack is announced, begins, and is called off when nobody gets there', () => {
  const w = world(3); w.run(200); expect(w.log.slice(0, 3).map((l) => l.what)).toEqual(['gather', 'begin', 'failed']); expect(w.log[1].t - w.log[0].t).toBeCloseTo(5, 0); expect(w.log.filter((l) => l.what === 'gather').length).toBeGreaterThan(1);
});
test('no side storms three times in a row', () => {
  for (let seed = 1; seed < 12; seed++) { const w = world(seed); (w.battle.tickets as number[])[0] = 20; /* far behind: it gets most of the attacks, but not all */ w.run(1500); const l = w.log.filter((e) => e.what === 'gather').map((e) => e.team); expect(l.length).toBeGreaterThan(5); for (let i = 2; i < l.length; i++) expect(l[i] === l[i - 1] && l[i] === l[i - 2]).toBe(false); expect(l.filter((t) => t === 0).length).toBeGreaterThanOrEqual(l.filter((t) => t === 1).length); }
});
test('it goes on as long as enough of them stand at the flag, and ends when the flag is theirs', () => {
  const w = world(5); w.run(10.5 + 5); const at = w.a.now!, mine = w.men.filter((m) => m.team === at.team); for (const m of mine) m.pos = { x: at.at.x + 20, y: 0, z: 0 }; w.run(at.last + 20); expect(w.a.now).toBe(at); at.at.owner = at.team; w.run(0.5); expect(w.a.now).toBeNull(); expect(w.log.at(-1)!.what).toBe('won'); expect(mine.every((m) => m.points === 15)).toBe(true);
});
test('they gather at their own flag that is nearest to the one they want', () => {
  const w = world(7); w.battle.points[1].owner = 0; w.battle.points[1].hold = -1; for (let i = 0; i < 4000 && !(w.a.now?.team === 0 && w.a.now.at.id === 'c'); i++) w.run(0.1); expect(w.a.now?.from?.id).toBe('b');
});
