import { expect, test } from 'vitest';
import { warWorld } from './warworld';
import type { Fighter } from '../src/battle/Bot';
/** Where one may come into the battle: the first minute only at the camp, later at a flag as long as no enemy is close to it. */
test('the first minute everybody starts at the camp; a flag under attack is named and shut, not swapped for the camp', async () => {
  const { war, step, hf } = await warWorld(8, 3, false), P = war.battle.points, mine = P.filter((p) => p.owner === 0); expect(mine.length).toBeGreaterThan(0); const pos = { x: -20, y: hf.height(-20, -186), z: -186 }, hit = { id: 9000, team: 0, active: false } as unknown as Fighter['hit']; war.enlist({ id: 1000, hit, team: 0, name: 'You', role: 'Rifleman', you: true, hp: 100, down: 0, out: false, hurtAt: -99, loud: 0, kills: 0, deaths: 0, flags: 0, points: 0, ride: null, pos });
  expect(war.early).toBe(true); expect(war.places(0).map((p) => p.id)).toEqual(['camp']); expect(war.places(1).map((p) => p.id)).toEqual(['camp']); expect(war.ways(0).filter((p) => p.shut === 'early').map((p) => p.id)).toEqual(mine.map((p) => p.id));
  const born: string[] = [], camp = [0, 1].map((t) => war.ways(t as 0 | 1)[0]); war.events.on('born', (e) => { if (war.early) born.push(Math.hypot(e.bot.pos.x - camp[e.bot.team].x, e.bot.pos.z - camp[e.bot.team].z) < 45 ? 'camp' : 'elsewhere'); }); for (const b of war.bots.slice(0, 6)) war.hurt(b.hit, 999, { by: 0, arm: '', at: null, push: { x: 0, y: 0, z: 0 } });
  for (let i = 0; i < 61 * 60; i++) step(); expect(born.length).toBeGreaterThan(0); expect(born.every((b) => b === 'camp')).toBe(true); expect(war.early).toBe(false);
  // now a flag of ours with nobody near is open; one enemy close to it shuts it, and it stays in the list with the reason
  const f = P.find((p) => p.owner === 0 && Math.abs(p.hold) > 0.95)!; expect(f).toBeDefined(); const foe = war.bots.find((b) => b.team === 1 && !b.down && !b.out)!, others = war.bots.filter((b) => b.team === 1 && b !== foe); for (const b of others) (b as unknown as { out: boolean }).out = true; const was = f.men; f.men = [0, 0]; const at = foe.pos, put = (x: number, z: number) => { Object.assign(at, { x, z }); };
  put(f.x + 200, f.z + 200); const far = war.ways(0).find((p) => p.id === f.id)!; if (Math.hypot(foe.pos.x - f.x, foe.pos.z - f.z) > 100) expect(far.shut).toBeUndefined(); f.men = [0, 1]; const near = war.ways(0).find((p) => p.id === f.id)!; expect(near.shut).toBe('foe'); expect(war.places(0).some((p) => p.id === f.id)).toBe(false); expect(war.places(0)[0].id).toBe('camp'); f.men = was;
}, 90000);
