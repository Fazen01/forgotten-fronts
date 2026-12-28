import { expect, test } from 'vitest';
import { warWorld } from './warworld';
import { away, field, only, still } from './minds';
import { Mind } from '../src/battle/Mind';
import { Panzer } from '../src/battle/Panzer';
import { Soldier } from '../src/battle/Soldier';
import { Tanker } from '../src/battle/Tanker';
import { wrapAngle, yawOf } from '../src/core/math';
test('one can change between classic and realistic soldiers at any time, for both sides or one', async () => {
  const { war, step } = await warWorld(6, 7), run = (s: number) => { for (let i = 0; i < s * 60; i++) step(); }; run(8); expect(war.bots.some((b) => b.brain instanceof Soldier)).toBe(false); war.useWits('real'); expect(war.bots.every((b) => b.brain instanceof Soldier)).toBe(true); expect([...war.crews.values()].every((c) => c instanceof Panzer)).toBe(true); run(8); expect(war.squads.every((q) => !!q.order)).toBe(true); war.useWits('classic', 1); expect(war.bots.every((b) => b.brain instanceof Soldier === (b.team === 0))).toBe(true); run(8); expect(war.squads.every((q) => !!q.order)).toBe(true); const at = war.bots.map((b) => ({ ...b.pos })); run(5); expect(war.bots.filter((b, i) => b.ride || b.down || away(b.pos, at[i]) > 3).length).toBeGreaterThan(5);
}, 90000);
test('a tank that took a bad hit backs away and keeps its front toward the enemy', async () => {
  const w = await warWorld(4, 3), { war, step, hulls, hf } = w, h = hulls.find((q) => q.v.def.side === 'su')!, run = (s: number, stop = () => false) => { let i = 0; for (; i < s * 60 && !stop(); i++) step(); return i / 60; }; step(); const b = war.bots.find((q) => q.team === 1 && !q.down)!, foe = war.bots.find((q) => q.team === 0)!; only(war, [b, foe]); run(0.3); still(foe); const f = field(w, 48), t = h.v.tank; if (b.ride !== h) war.board(b, h); expect(war.crews.get(h)).toBeInstanceOf(Tanker);
  t.put({ x: f.a.x, y: hf.height(f.a.x, f.a.z) + 1.1, z: f.a.z }, yawOf(f.b.x - f.a.x, f.b.z - f.a.z)); foe.a.body.teleport({ x: f.b.x, y: hf.height(f.b.x, f.b.z) + 0.05, z: f.b.z }); foe.hp = 1e6; run(0.4); const q = t.body.translation(), d = away(q, f.b); h.by = foe.hit.id; h.v.hp = 38; run(0.1); expect((war.crews.get(h) as Tanker).backing).toBe(true); let turn = 0; run(6, () => { turn = Math.max(turn, Math.abs(wrapAngle(t.yaw - yawOf(f.b.x - t.body.translation().x, f.b.z - t.body.translation().z)))); return away(t.body.translation(), f.b) > d + 9; }); expect(away(t.body.translation(), f.b)).toBeGreaterThan(d + 8); expect(turn).toBeLessThan(1);
}, 90000);
