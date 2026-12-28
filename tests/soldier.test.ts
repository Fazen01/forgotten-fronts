import { beforeAll, describe, expect, test } from 'vitest';
import { warWorld } from './warworld';
import { away, field, only, put, still } from './minds';
import { Soldier } from '../src/battle/Soldier';
import { TEMPERS } from '../src/battle/Temper';
import type { Bot } from '../src/battle/Bot';
import type { Point } from '../src/battle/rules';
/** One realistic soldier at a time, on the real map: does he do what somebody would do who wants to live? */
describe('the realistic soldiers', () => {
  let w: Awaited<ReturnType<typeof warWorld>>, a: Bot, b: Bot, c: Bot, foe: Bot, o: Point, f: ReturnType<typeof field>; const run = (s: number, stop = () => false) => { let i = 0; for (; i < s * 60 && !stop(); i++) w.step(); return i / 60; }, mind = (q: Bot) => q.brain as Soldier;
  beforeAll(async () => { w = await warWorld(4, 3, false, { wits: ['real', 'real'] }); const { war } = w; while (war.lore!.learn(100)); w.step(); [a, b, c] = war.bots.filter((q) => !q.team); foe = war.bots.find((q) => q.team === 1 && q.cls === 'rifle')!; only(war, [a, b, c, foe]); run(0.2); still(foe); f = field(w, 42); o = war.battle.points[2]; }, 90000);
  const fresh = () => { w.war.lore!.forget(); for (const q of [a, b, c, foe]) { q.hp = 100; q.scare = 0; q.hurtAt = -99; q.hit.active = true; q.down = 0; q.temper = { ...TEMPERS.calm, slip: 0, jumpy: 0 }; q.gun.rounds = q.gun.def.mag; } foe.hp = 1e6; for (const q of [a, b, c]) { for (const id of [...w.sense.contacts(q.id).keys()]) (w.sense.contacts(q.id) as Map<number, unknown>).delete(id); w.war.squadOf(q).via = null; w.war.squadOf(q).order = o; } o.owner = 1; o.hold = 1; put(w, foe, 150, 160); }, off = (...l: Bot[]) => { for (const q of l) put(w, q, -150 + q.id * 3, -160); };
  test('they really are other soldiers than the classic ones', () => { for (const q of [a, b, c]) expect(q.brain).toBeInstanceOf(Soldier); });
  test('nobody stands up in the open to shoot: first down or behind something', () => {
    let upright = 0, shots = 0; const count = w.war.events.on('fire', ({ bot }) => { if (bot !== a) return; shots++; if (a.a.body.stance === 'stand' && !a.cover) upright++; }); for (let k = 0; k < 3; k++) { fresh(); off(b, c); put(w, a, f.a.x, f.a.z, f.b); put(w, foe, f.b.x, f.b.z, f.a); run(9); } expect(shots).toBeGreaterThan(5); expect(upright / shots).toBeLessThan(0.15); void count;
  });
  test('whoever is badly hurt gets out of sight or lies down, and goes on when he is better', () => {
    fresh(); off(b, c); put(w, a, f.a.x, f.a.z, f.b); put(w, foe, f.b.x, f.b.z, f.a); run(1.5); a.hp = 24; a.hurtAt = w.war.time; a.from = { ...foe.pos }; const low = run(7, () => a.a.arrived && (a.a.body.stance === 'prone' || !w.sense.open({ x: foe.pos.x, y: foe.pos.y + 1.6, z: foe.pos.z }, { x: a.pos.x, y: a.pos.y + 1, z: a.pos.z }))); expect(low).toBeLessThan(7); put(w, foe, 150, 160); a.hp = 100; run(4); expect(run(30, () => !a.a.arrived)).toBeLessThan(30);
  });
  test('on the way he stops behind things when it is dangerous, and still arrives', () => {
    fresh(); off(b, c); const e = o.x > 0 ? -1 : 1, k = w.nav.nearest({ x: o.x + e * 70, y: 0, z: o.z - 60 }, 12, 1), p = w.nav.point(k); put(w, a, p.x, p.z); let stops = 0, was = false, covered = 0; const t = run(120, () => { const s = a.a.arrived && away(a.pos, p) > 6 && away(a.pos, o) > o.r; if (s && !was) { stops++; if (a.cover) covered++; } was = s; return away(a.pos, o) < o.r; }); expect(t).toBeLessThan(120); expect(stops).toBeGreaterThan(1); expect(covered).toBeGreaterThan(0);
  });
  test('those who go for the same flag gather before they go in, and nobody waits for ever', () => {
    fresh(); const k = w.nav.nearest({ x: o.x - 60, y: 0, z: o.z - 75 }, 12, 1), p = w.nav.point(k); [a, b, c].forEach((q, i) => put(w, q, p.x + i * 3, p.z)); let ready = 0; const t = run(120, () => { ready = Math.max(ready, [a, b, c].filter((q) => mind(q).phase === 'ready').length); return [a, b, c].filter((q) => away(q.pos, o) < o.r).length > 1; }); expect(t).toBeLessThan(120); expect(ready).toBeGreaterThan(0);
  });
  test('when his heart sinks he runs back out of sight, and comes again', () => {
    fresh(); off(b, c); put(w, a, f.a.x, f.a.z, f.b); put(w, foe, f.b.x, f.b.z, f.a); run(3); const d = away(a.pos, foe.pos); mind(a).nerve = 0; a.scare = 0.6; run(1); expect(mind(a).doing).toMatch(/falls back|breath/); run(12, () => a.a.arrived); expect(away(a.pos, foe.pos)).toBeGreaterThan(d + 5); put(w, foe, 150, 160); a.scare = 0; const at = { ...a.pos }; expect(run(40, () => away(a.pos, at) > 12)).toBeLessThan(40);
  });
  test('while he loads he makes himself small', () => {
    let up = 0, n = 0; for (let k = 0; k < 2; k++) { fresh(); off(b, c); put(w, a, f.a.x, f.a.z, f.b); put(w, foe, f.b.x, f.b.z, f.a); run(4, () => !!mind(a).c?.visible && a.a.arrived); a.gun.rounds = 0; w.war.reload(a); run(0.6); run(3, () => { if (a.gun.loading && a.a.arrived) { n++; if (a.a.body.stance === 'stand') up++; } return !a.gun.loading; }); } expect(n).toBeGreaterThan(20); expect(up / n).toBeLessThan(0.2);
  });
});
