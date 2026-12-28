import { beforeAll, describe, expect, test } from 'vitest';
import { warWorld } from './warworld';
import { away, field, only, put } from './minds';
import { YOURS } from '../src/battle/Room';
import type { Mind } from '../src/battle/Mind';
import type { Bot } from '../src/battle/Bot';
import type { Nest } from '../src/battle/Dens';
import type { War } from '../src/battle/War';
import { yawOf, type V3 } from '../src/core/math';
/** Your window and your view are yours. */
describe('comrades make room for you', () => {
  let w: Awaited<ReturnType<typeof warWorld>>, a: Bot, n: Nest, at: V3 | null = null, yaw = 0; const mind = (q: Bot) => q.brain as Mind;
  const run = (s: number, stop = () => false) => { let i = 0; for (; i < s * 60 && !stop(); i++) { if (at) w.sense.set({ id: 900, team: 0, pos: at, eye: { x: at.x, y: at.y + 1.6, z: at.z }, yaw, vel: { x: 0, y: 0, z: 0 }, alive: true, camo: 0, stance: 'stand' } as never); else w.sense.remove(900); w.step(); } return i / 60; };
  const inWay = (q: Bot, far: number) => { const x = q.pos.x - at!.x, z = q.pos.z - at!.z, f = -x * Math.sin(yaw) - z * Math.cos(yaw), s = Math.abs(x * Math.cos(yaw) - z * Math.sin(yaw)); return f > 0.1 && f < far && s < 0.6; };
  beforeAll(async () => { w = await warWorld(4, 3, false); const { war } = w; w.step(); a = war.bots.find((q) => !q.team)!; only(war, [a]); run(0.2); war.you = { id: 900, team: 0, name: 'You', you: true, hp: 100, hurtAt: -99, loud: 0, pos: { x: 0, y: 0, z: 0 }, down: 0, out: false, ride: null, kills: 0, deaths: 0, flags: 0, points: 0 } as unknown as War['you']; const o = war.battle.points[2]; war.squadOf(a).order = o; n = war.dens!.near(o, 60).filter((k) => k.panes.length && k.up < 2)[0]; }, 60000);
  test('a bot at a window gives it to you when you walk up to it, stays away while you are there, and may have it again later', () => {
    const { war } = w, door = n.den.door(n.node); (a as { cls: string }).cls = 'sniper'; const was = war.pals.lookout; war.pals.lookout = () => ({ pos: n.pos, cover: n, stance: 'stand' }); put(w, a, door.x, door.z); mind(a).ordered(); expect(run(30, () => mind(a).lodged)).toBeLessThan(30); war.pals.lookout = was; expect(n.taken).toBe(a.id);
    at = { x: n.pos.x - n.out.x * 0.75, y: n.pos.y, z: n.pos.z - n.out.z * 0.75 }; yaw = yawOf(n.out.x, n.out.z); expect(run(3, () => n.taken === YOURS)).toBeLessThan(3); expect(mind(a).nest).not.toBe(n); expect(run(8, () => away(a.pos, n.pos) > 0.9 && !inWay(a, 4))).toBeLessThan(8); let bad = 0; run(25, () => { if (a.a.arrived && inWay(a, 4)) bad++; if (a.cover === n) bad += 999; return false; }); expect(bad).toBeLessThan(90); at = null; run(1); expect(n.taken).toBe(0); expect(war.room.kept.size).toBe(0);
  });
  for (const wits of ['classic', 'real'] as const) test(`a comrade who stands right in front of you steps aside (${wits})`, () => { const { war } = w; war.useWits(wits); (a as { cls: string }).cls = 'rifle'; const f = field(w, 42), x = (f.b.x - f.a.x) / 42, z = (f.b.z - f.a.z) / 42; put(w, a, f.a.x + x * 1.6, f.a.z + z * 1.6, f.b); const k = a.brain!, th = k.think; k.think = () => {}; /* he has nothing else to do */ at = { x: f.a.x, y: w.hf.height(f.a.x, f.a.z), z: f.a.z }; yaw = yawOf(x, z); expect(inWay(a, 3)).toBe(true); expect(run(4, () => !inWay(a, 3))).toBeLessThan(4); run(3); expect(inWay(a, 3)).toBe(false); expect(away(a.pos, at)).toBeLessThan(5); k.think = th; at = null; run(0.5); });
});
