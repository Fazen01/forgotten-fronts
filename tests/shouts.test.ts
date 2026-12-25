import { expect, test } from 'vitest';
import { warWorld } from './warworld';
import type { Line } from '../src/battle/Shouts';
test('soldiers call out what happens in a battle, but not everything at once', async () => {
  const { war, step } = await warWorld(12, 5), said: { what: Line; t: number; id: number; team: number; x: number; z: number }[] = []; war.events.on('say', ({ bot, what }) => said.push({ what, t: war.time, id: bot.id, team: bot.team, x: bot.pos.x, z: bot.pos.z })); const kinds = () => new Set(said.map((s) => s.what)).size; for (let i = 0; i < 150 * 60 && !(kinds() > 7 && war.time > 60); i++) step(); expect(kinds()).toBeGreaterThan(7); const mins = war.time / 60; expect(said.length / mins).toBeGreaterThan(8); expect(said.length / mins).toBeLessThan(130);
  for (let i = 1; i < said.length; i++) for (let k = i - 1; k >= 0 && said[i].t - said[k].t < 0.95; k--) { const a = said[k], b = said[i]; if (a.team === b.team && Math.hypot(a.x - b.x, a.z - b.z) < 60 && !['pain', 'nade', 'friend'].includes(b.what)) throw new Error(`${a.what} and ${b.what} at once`); }
  for (const s of new Set(said.map((q) => q.id))) expect(war.bots.some((b) => b.id === s)).toBe(true);
}, 120000);
