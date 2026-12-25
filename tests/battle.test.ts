import { describe, expect, test } from 'vitest';
import { Battle, RULES, reserves, type Presence } from '../src/battle/rules';
import { BotGun } from '../src/battle/BotGun';
import { RoadNet } from '../src/battle/roads';
import { WEAPONS } from '../src/weapons/defs';
import { Rng } from '../src/core/Rng';
const flags = [{ id: 'a', name: 'A', x: 0, z: 0, side: 'fi' as const }, { id: 'b', name: 'B', x: 100, z: 0, side: 'su' as const }, { id: 'c', name: 'C', x: 200, z: 0, side: 'none' as const }];
const run = (b: Battle, s: number, who: Presence[] = []) => { for (let i = 0; i < s * 10; i++) b.step(0.1, who); };
const man = (id: number, team: 0 | 1, x: number): Presence => ({ id, team, x, z: 2 });
describe('rules of the battle', () => {
  test('one man lowers an enemy flag, then raises his own', () => { const b = new Battle(flags), log: string[] = []; b.events.on('lost', (e) => log.push(`lost ${e.point.id} ${e.team} ${e.men}`)); b.events.on('taken', (e) => log.push(`taken ${e.point.id} ${e.team} ${e.men}`)); run(b, RULES.take - 1, [man(7, 1, 0)]); expect(b.points[0].owner).toBe(0); run(b, 2, [man(7, 1, 0)]); expect(b.points[0].owner).toBe(-1); run(b, RULES.take, [man(7, 1, 0)]); expect(b.points[0].owner).toBe(1); expect(log).toEqual(['lost a 0 7', 'taken a 1 7']); });
  test('more men are quicker, and equal numbers stop it', () => { const t = (n: number) => { const b = new Battle(flags); let s = 0; while (b.points[2].owner < 0 && s < 100) { b.step(0.1, Array.from({ length: n }, (_, i) => man(i, 0, 200))); s += 0.1; } return s; }; expect(t(1)).toBeCloseTo(RULES.take, 0); expect(t(3)).toBeLessThan(t(1) * 0.6); const b = new Battle(flags); run(b, 60, [man(1, 0, 200), man(2, 1, 200)]); expect(b.points[2].owner).toBe(-1); expect(b.points[2].hold).toBe(0); expect(b.points[2].contested).toBe(true); });
  test('a half lowered flag goes back up when nobody is there', () => { const b = new Battle(flags); run(b, 6, [man(1, 1, 0)]); const h = b.points[0].hold; expect(h).toBeGreaterThan(-1); run(b, 40); expect(b.points[0].hold).toBe(-1); expect(b.points[0].owner).toBe(0); });
  test('deaths and fewer flags cost men, and the last man ends it', () => { const b = new Battle(flags); b.died(0); expect(b.tickets).toEqual([RULES.tickets - 1, RULES.tickets]); run(b, 20); expect(b.tickets[1]).toBe(RULES.tickets); run(b, RULES.take + 1, [man(1, 1, 200)]); const t = b.tickets[0]; run(b, 16, []); expect(b.tickets[0]).toBeCloseTo(t - 16 / RULES.bleed, 0); while (!b.over) b.died(0), b.step(0.1, []); expect(b.over).toEqual({ winner: 1, why: 'tickets' }); const [x, y] = b.tickets; b.died(1); run(b, 5); expect(b.tickets).toEqual([x, y]); });
  test('when the time is up, most men left wins', () => { const b = new Battle(flags, { ...RULES, limit: 5 }); b.died(1); run(b, 6); expect(b.over).toEqual({ winner: 0, why: 'time' }); const c = new Battle(flags, { ...RULES, limit: 5 }); run(c, 6); expect(c.over!.winner).toBe(-1); });
});
describe('how bots use a weapon', () => {
  const shots = (id: keyof typeof WEAPONS, d: number, secs = 30) => { const g = new BotGun(WEAPONS[id]), r = new Rng(3); let n = 0, best = 0, run = 0, last = -9; for (let i = 0; i < secs * 60; i++) { g.step(1 / 60); if (g.pull(d, r)) { n++; run = i / 60 - last < 0.2 ? run + 1 : 1; best = Math.max(best, run); last = i / 60; } } return { n, best }; };
  test('nobody shoots faster than the weapon can', () => { for (const w of Object.values(WEAPONS)) { const g = new BotGun(w), r = new Rng(1); let n = 0; for (let i = 0; i < 600; i++) { g.step(1 / 60); if (g.pull(10, r)) n++; } expect(n, w.id).toBeGreaterThan(2); expect(n, w.id).toBeLessThanOrEqual((w.rpm / 60) * 10 + 2); } });
  test('automatic fire comes in bursts, a bolt rifle one at a time', () => { const lmg = Object.values(WEAPONS).find((w) => w.kind === 'lmg')!, bolt = Object.values(WEAPONS).find((w) => w.mode === 'bolt')!; expect(shots(lmg.id as never, 60).best).toBeGreaterThan(3); expect(shots(lmg.id as never, 60).best).toBeLessThan(12); expect(shots(bolt.id as never, 60).best).toBe(1); });
});
describe('the roads as a net', () => {
  const line = (x0: number, z0: number, x1: number, z1: number) => Array.from({ length: 41 }, (_, i) => ({ x: x0 + ((x1 - x0) * i) / 40, z: z0 + ((z1 - z0) * i) / 40 })), net = () => new RoadNet([line(0, 0, 100, 0), line(100, 0, 100, 100), line(0, 0, 0, 100), line(0, 100, 100, 100)]);
  test('finds the way, and goes round trouble', () => { const n = net(), p = n.path({ x: 2, y: 0, z: 1 }, { x: 100, z: 60 }); expect(p.some((q) => Math.hypot(q.x - 100, q.z) < 4)).toBe(true); expect(Math.hypot(p[p.length - 1].x - 100, p[p.length - 1].z - 60)).toBeLessThan(4); n.trouble(60, 0, 7, 400); const q = n.path({ x: 2, y: 0, z: 1 }, { x: 100, z: 60 }); expect(q.some((k) => Math.hypot(k.x, k.z - 100) < 4)).toBe(true); for (let i = 0; i < 600; i++) n.forget(1); expect(n.nodes.every((k) => k.bad === 0)).toBe(true); });
});
test('with 18 on each side there are more men behind them, and nothing changes for the smaller sizes', () => { for (const n of [8, 12, 16]) expect(reserves(160, n)).toBe(160); expect(reserves(160, 18)).toBe(210); expect(reserves(120, 18)).toBe(160); });
