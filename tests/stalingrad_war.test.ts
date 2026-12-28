import { expect, test } from 'vitest';
import { warWorld } from './warworld';
import { FLAGS } from '../src/maps/stalingrad';
const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
/** A real battle in the steel works on the Volga, twenty-four on each side, three and a half minutes or up to seven when it starts slowly: flags change hands, both sides lose men, nobody falls through the world or hangs somewhere. SEED and MIN (minutes) make it another or a longer one. */
test('a battle in the steel works', async () => {
  const mins = Number(env.MIN ?? 3.5), { war, step, hf } = await warWorld(24, Number(env.SEED ?? 8), false, {}, 'stalingrad'), fell = [0, 0], took: string[] = [], lost = new Map<number, number>(), stuck: string[] = [], where = new Map<string, number>(); let i = 0;
  expect(war.battle.tickets[0]).toBe(war.battle.tickets[1]); war.events.on('died', (e) => fell[e.who.team]++); war.battle.events.on('taken', (e) => took.push(`${Math.round(i / 60)}s ${JSON.stringify(e).slice(0, 90)}`));
  for (; i < mins * 3600 || (took.length < 2 && i < 420 * 60); i++) { step(); if (i % 30) continue; for (const b of war.bots) if (!b.down) { if (b.pos.y < hf.height(b.pos.x, b.pos.z) - 1.5) expect.fail(`${b.name} fell through the ground at ${b.pos.x}, ${b.pos.z}`); lost.set(b.id, b.a.lost > 10 ? (lost.get(b.id) ?? 0) + 1 : 0); if (lost.get(b.id) === 60) stuck.push(`${b.name} at ${b.pos.x.toFixed(1)}, ${b.pos.y.toFixed(1)}, ${b.pos.z.toFixed(1)}`); if (i % 300 === 0) { const f = FLAGS.map((q) => [Math.hypot(q.x - b.pos.x, q.z - b.pos.z), q.id] as const).sort((p, q) => p[0] - q[0])[0], k = f[0] < 32 ? f[1] : 'between'; where.set(k, (where.get(k) ?? 0) + 1); } } }
  console.log(JSON.stringify({ seed: env.SEED ?? 8, min: +(i / 3600).toFixed(1), tickets: war.battle.tickets.map(Math.round), fell, stuck, where: Object.fromEntries(where), took }));
  expect(stuck).toEqual([]); expect(took.length).toBeGreaterThan(1); expect(fell[0]).toBeGreaterThan(2); expect(fell[1]).toBeGreaterThan(2);
}, 600000);
