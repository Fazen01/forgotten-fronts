import { expect, test } from 'vitest';
import { warWorld } from './warworld';
import type { Fighter } from '../src/battle/Bot';
/** "One life", chosen in the menu: the player's death loses the battle at once, everything else is as always. */
test('one life: the battle is lost when you fall, also when your side loses, and won when your side wins', async () => {
  const { war, step, hf } = await warWorld(8, 5), pos = { x: -20, y: hf.height(-20, -186), z: -186 }, hit = { id: 9000, team: 0, active: false } as unknown as Fighter['hit'], blow = { by: 0, arm: 'Mosin 91/30', at: null, push: { x: 0, y: 0, z: 0 } };
  const you: Fighter = { id: 1000, hit, team: 0, name: 'You', role: 'Rifleman', you: true, hp: 100, down: 0, out: false, hurtAt: -99, loud: 0, kills: 0, deaths: 0, flags: 0, points: 0, ride: null, pos }; war.enlist(you); let ends = 0, shown = false, born = 0; war.battle.events.on('end', () => ends++); war.events.on('died', (e) => { if (e.who.you) shown = !war.battle.over; }); war.events.on('born', () => born++);
  const someone = (t: number) => war.bots.find((b) => b.team === t && !b.down && !b.out && !b.ride)!, rise = () => { you.down = 0; you.hp = 100; };
  // a normal battle goes on when you fall
  war.kill(you, someone(1), blow); step(); expect(war.battle.over).toBe(null); rise();
  war.once = true; war.restart(); rise(); const n = war.battle.tickets[0];
  // bots of both sides fall and come back as always
  for (const t of [0, 1]) war.kill(someone(t), null, blow); for (let i = 0; i < 12 * 60; i++) step(); expect(war.battle.over).toBe(null); expect(born).toBeGreaterThanOrEqual(2); expect(war.battle.tickets[0]).toBeLessThan(n);
  // you fall: first everybody sees it, then the battle is over, at once and only once
  war.kill(you, someone(1), blow); expect(shown).toBe(true); expect(war.battle.over).toEqual({ winner: 1, why: 'fell' }); for (let i = 0; i < 60; i++) step(); expect(ends).toBe(1);
  // another try begins like the first one, and is lost with the side or won with it
  for (const [t, w] of [[0, 1], [1, 0]] as const) { war.restart(); rise(); expect(war.battle.over).toBe(null); expect(war.once).toBe(true); step(); war.battle.tickets[t] = 0.0001; for (const b of war.bots) if (b.team === t && !b.down && !b.out) { war.kill(b, null, blow); break; } step(); expect(war.battle.over).toEqual({ winner: w, why: 'tickets' }); expect(you.down).toBe(0); }
  // the player of the other side
  you.team = 1; war.enlist(you); war.restart(); rise(); war.kill(you, null, blow); expect(war.battle.over).toEqual({ winner: 0, why: 'fell' });
}, 120000);
