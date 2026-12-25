import { expect, test } from 'vitest';
import { warWorld } from './warworld';
import type { Fighter } from '../src/battle/Bot';
import { RULES } from '../src/battle/rules';
/** Two minutes of a real battle on the real map, with a player who stands still in his camp. */
test('two sides fight over the flags, fall and come back, and a round ends and starts again', async () => {
  const { war, step, hulls, hf } = await warWorld(10, 5), fell = [0, 0], born = [0, 0]; let taken = 0, drove = 0, shots = 0;
  const pos = { x: -20, y: hf.height(-20, -186), z: -186 }, hit = { id: 9000, team: 0, active: false } as unknown as Fighter['hit'], you: Fighter = { id: 1000, hit, team: 0, name: 'You', role: 'Rifleman', you: true, hp: 100, down: 0, out: false, hurtAt: -99, loud: 0, kills: 0, deaths: 0, flags: 0, points: 0, ride: null, pos };
  war.enlist(you); const count = (t: number) => war.bots.filter((b) => b.team === t && !b.out).length; expect([count(0), count(1)]).toEqual([9, 10]);
  war.events.on('died', (e) => fell[e.who.team]++); war.events.on('born', (e) => born[e.bot.team]++); war.events.on('board', () => drove++); war.events.on('fire', () => shots++); war.battle.events.on('taken', () => taken++);
  for (let i = 0; i < 125 * 60 || (i < 260 * 60 && !(fell[0] && fell[1] && born[0] && born[1] && taken)); i++) step();
  expect(shots).toBeGreaterThan(300); /* how the losses fall in so short a time is luck: usually about seven on each side */ expect(fell[0] + fell[1]).toBeGreaterThan(6); for (const t of [0, 1]) { expect(fell[t]).toBeGreaterThan(0); expect(born[t]).toBeGreaterThan(0); } expect(taken).toBeGreaterThan(0); expect(drove).toBeGreaterThan(0);
  for (const b of war.bots) if (!b.out && !b.down && !b.ride) expect(b.pos.y).toBeGreaterThan(hf.height(b.pos.x, b.pos.z) - 1.5); // nobody has fallen through the ground
  for (const t of [0, 1]) expect(war.battle.tickets[t]).toBeLessThanOrEqual(RULES.tickets - fell[t]);
  // a hit on the player is gentler on easy than on hard, and one that kills costs his side a man
  expect(war.places(0).some((p) => p.id === 'camp')).toBe(true); war.battle.tickets[1] = 0.01; const foe = war.bots.find((b) => b.team === 1 && !b.down && !b.out && !b.ride)!; war.hurt(foe.hit, 999, { by: hit.id, arm: 'M/28-30', at: null, push: { x: 0, y: 0, z: 0 } }); step(); expect(war.battle.over?.winner).toBe(0); expect(you.kills).toBe(1);
  war.restart(); expect(war.battle.over).toBe(null); expect(war.battle.tickets).toEqual([RULES.tickets, RULES.tickets]); step(); expect(you.kills).toBe(0); expect(war.bots.filter((b) => !b.out).every((b) => !b.down)).toBe(true); expect(hulls.every((h) => !h.v.dead)).toBe(true);
}, 120000);
