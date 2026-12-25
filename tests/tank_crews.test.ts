import { expect, test } from 'vitest';
import type { Fighter } from '../src/battle/Bot';
import { warWorld } from './warworld';
/** No tank may stand still in its camp while the battle goes on. They used to: the trucks took everybody to the front first, an empty tank stood in the way of the next one, and one waited for ever behind a player who stood still. */
for (const map of ['honkajarvi', 'ruiskoski'] as const) for (const you of ['nobody', 'fi', 'su'] as const) test(`tanks leave the camp on ${map}, ${you === 'nobody' ? 'without a player' : `with a player of ${you} standing in front of one`}`, async () => {
  const { war, step, hulls, hf } = await warWorld(12, 5, true, {}, map), tanks = hulls.filter((h) => !h.v.def.room), from = tanks.map((h) => ({ ...h.v.tank.body.translation() })), crew = tanks.map(() => 0), off = tanks.map(() => 0); let near = 99; const kept = tanks.findIndex((h) => h.v.def.side === you);
  if (you !== 'nobody') { const f = tanks.filter((h) => h.v.def.side === you).pop()!.v.tank.world({ x: 0.4, y: 0, z: -6 }), pos = { x: f.x, y: hf.height(f.x, f.z), z: f.z }; war.enlist({ id: 9999, hit: { id: 9999 }, you: true, team: you === 'su' ? 1 : 0, name: 'You', pos, down: 0, out: false, hp: 100, hurtAt: -99, loud: 0, ride: null, kills: 0, deaths: 0, flags: 0, points: 0 } as unknown as Fighter); }
  for (let i = 0; i < 60 * 60; i++) { step(); tanks.forEach((h, k) => { const q = h.v.tank.body.translation(); if (h.crew && !crew[k]) crew[k] = war.time; if (Math.hypot(q.x - from[k].x, q.z - from[k].z) > 15 && !off[k]) off[k] = war.time; if (h.crew && war.you) near = Math.min(near, h.v.tank.gap(war.you.pos)); }); if (off.every(Boolean)) break; }
  const say = tanks.map((h, k) => `${h.v.def.name}: crew after ${crew[k].toFixed(0)} s, away after ${off[k].toFixed(0)} s`).join('; '); expect(near, 'runs into the player').toBeGreaterThan(0.1);
  tanks.forEach((_, k) => { expect(off[k], say).toBeGreaterThan(0); if (k === kept) { expect(crew[k], 'one tank waits for the player a while: ' + say).toBeGreaterThan(19); expect(off[k], say).toBeLessThan(50); } else { expect(crew[k], say).toBeLessThan(15); expect(off[k], say).toBeLessThan(30); } });
}, 240000);
