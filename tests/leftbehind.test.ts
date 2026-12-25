import { expect, test } from 'vitest';
import { warWorld } from './warworld';
import type { Fighter } from '../src/battle/Bot';
/** A tank you climbed out of on the battlefield does not stay there: someone of that side takes it over. */
test('a tank left in a field is taken over by a bot nearby, but you have time to get back in first', async () => {
  const { war, step, hf, nav, hulls } = await warWorld(6, 3), h = hulls.find((q) => q.v.def.side === 'su')!, you: Fighter = { id: 1000, hit: { id: 9000, team: 1, active: false } as never, team: 1, name: 'You', role: 'Rifleman', you: true, hp: 100, down: 0, out: false, hurtAt: -99, loud: 0, kills: 0, deaths: 0, flags: 0, points: 0, ride: null, pos: { x: -20, y: hf.height(-20, 186), z: 186 } }, run = (s: number, stop = () => false) => { let i = 0; for (; i < s * 60 && !stop(); i++) step(); return i / 60; };
  war.enlist(you); for (const b of war.bots) if (!b.team) { b.out = true; b.hit.active = false; b.a.body.setSolid(false); war.sense.remove(b.id); } const took: [string, boolean][] = []; war.events.on('board', (e) => { if (e.hull === h) took.push([e.bot.name, e.yours]); });
  const t = h.v.tank, at = { x: 37, z: -19 }, inside = (on: boolean) => { h.you = on; you.ride = on ? h : null; }; t.put({ ...at, y: hf.height(at.x, at.z) + 1.1 }, 1); inside(true); run(0.5); inside(false); let n = 0; for (const b of war.bots) if (b.team && !b.out && n < 3) { b.a.body.teleport(nav.point(nav.nearest({ x: at.x + 12 + n * 4, y: 0, z: at.z + 14 }, 6, 1))); b.brain!.fresh(); n++; }
  run(11); expect(h.crew).toBe(null); // nobody hurries you
  run(1.5); const m = war.bots.find((b) => war.boarding(b) === h); expect(m).toBeDefined(); inside(true); run(1); expect(war.boarding(m!)).toBe(null); run(20); expect(h.crew).toBe(null); // you were quicker, and nobody comes for it while you are in there
  inside(false); expect(run(50, () => !!h.crew)).toBeLessThan(45); expect(took).toEqual([[h.crew!.name, true]]); const from = { ...t.body.translation() }; run(60, () => Math.hypot(t.body.translation().x - from.x, t.body.translation().z - from.z) > 40); expect(Math.hypot(t.body.translation().x - from.x, t.body.translation().z - from.z)).toBeGreaterThan(40);
}, 90000);
