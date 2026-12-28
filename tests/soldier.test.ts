import { beforeAll, describe, expect, test } from 'vitest';
import { warWorld } from './warworld';
import { away, field, only, put, still } from './minds';
import { Soldier } from '../src/battle/Soldier';
import { TEMPERS } from '../src/battle/Temper';
import { Panzer } from '../src/battle/Panzer';
import type { Bot, Fighter } from '../src/battle/Bot';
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
    let ready = 0; for (let k = 0; k < 3 && !ready; k++) { fresh(); const p = w.nav.point(w.nav.nearest({ x: o.x - 60, y: 0, z: o.z - 75 }, 12, 1)); [a, b, c].forEach((q, i) => put(w, q, p.x + i * 3, p.z)); const t = run(120, () => { ready = Math.max(ready, [a, b, c].filter((q) => mind(q).phase === 'ready').length); return [a, b, c].filter((q) => away(q.pos, o) < o.r).length > 1; }); expect(t).toBeLessThan(120); /* now and then the way to the place leads right past the flag, and then they go in at once */ } expect(ready).toBeGreaterThan(0);
  });
  test('when his heart sinks he runs back out of sight, and comes again', () => {
    fresh(); off(b, c); put(w, a, f.a.x, f.a.z, f.b); put(w, foe, f.b.x, f.b.z, f.a); run(3); const d = away(a.pos, foe.pos); mind(a).nerve = 0; a.scare = 0.6; run(1); expect(mind(a).doing).toMatch(/falls back|breath/); run(12, () => a.a.arrived); expect(away(a.pos, foe.pos)).toBeGreaterThan(d + 5); put(w, foe, 150, 160); a.scare = 0; const at = { ...a.pos }; expect(run(40, () => away(a.pos, at) > 12)).toBeLessThan(40);
  });
  test('while he loads he makes himself small', () => {
    let up = 0, n = 0; for (let k = 0; k < 2; k++) { fresh(); off(b, c); put(w, a, f.a.x, f.a.z, f.b); put(w, foe, f.b.x, f.b.z, f.a); run(4, () => !!mind(a).c?.visible && a.a.arrived); a.gun.rounds = 0; w.war.reload(a); run(0.6); run(3, () => { if (a.gun.loading && a.a.arrived) { n++; if (a.a.body.stance === 'stand') up++; } return !a.gun.loading; }); } expect(n).toBeGreaterThan(20); expect(up / n).toBeLessThan(0.2);
  });
});
describe('every class has its job', () => {
  let w: Awaited<ReturnType<typeof warWorld>>, f: ReturnType<typeof field>; const run = (s: number, stop = () => false) => { let i = 0; for (; i < s * 60 && !stop(); i++) w.step(); return i / 60; };
  beforeAll(async () => { w = await warWorld(12, 5, true, { wits: ['real', 'real'] }); while (w.war.lore!.learn(100)); w.step(); f = field(w, 60); }, 90000);
  const alone = (q: Bot, foe: Bot) => { only(w.war, [q, foe]); for (const k of [q, foe]) { k.out = false; k.down = 0; k.hp = 100; k.scare = 0; k.hurtAt = -99; k.hit.active = true; k.a.body.setSolid(true); } foe.hp = 1e6; run(0.1); q.temper = { ...TEMPERS.calm, slip: 0, jumpy: 0 }; still(foe); put(w, q, f.a.x, f.a.z, f.b); put(w, foe, f.b.x, f.b.z, f.a); };
  test('a sniper is somewhere else after a few shots', () => {
    const { war } = w, s = war.bots.find((q) => !q.team && q.cls === 'sniper')!, foe = war.bots.find((q) => q.team === 1 && q.cls === 'rifle')!; alone(s, foe); let shots = 0, from: { x: number; z: number } | null = null, moved = 0; war.events.on('fire', ({ bot }) => { if (bot !== s) return; if (from && away(from, s.pos) > 5) moved++; from = { ...s.pos }; shots++; }); run(60, () => moved > 0); expect(shots).toBeGreaterThan(1); expect(moved).toBeGreaterThan(0);
  });
  test('a submachine gunner does not lie down to shoot at somebody far away', () => { const { war } = w, s = war.bots.find((q) => !q.team && q.cls === 'smg')!, foe = war.bots.find((q) => q.team === 1 && q.cls === 'smg')!; alone(s, foe); const k = s.brain as Soldier, bothers = (k as unknown as { bothers(now: number, d: number): boolean }).bothers.bind(k); expect(bothers(war.time, 60)).toBe(false); expect(bothers(war.time, 25)).toBe(true); });
});
describe('realistic tanks', () => {
  test('a tank waits for its infantry before a flag that the enemy holds, but not for ever', async () => {
    const w = await warWorld(4, 3, true, { wits: ['real', 'real'] }), { war, step, hulls } = w, h = hulls.find((q) => q.v.def.side === 'su')!, run = (s: number, stop = () => false) => { let i = 0; for (; i < s * 60 && !stop(); i++) step(); return i / 60; }; while (war.lore!.learn(100)); step(); const b = war.bots.find((q) => q.team === 1 && !q.down)!; only(war, [b]); run(0.3); if (b.ride !== h) war.board(b, h); const crew = war.crews.get(h) as Panzer; expect(crew).toBeInstanceOf(Panzer); for (const p of war.battle.points) { p.owner = 0; p.hold = -1; }
    const near = () => Math.min(...war.battle.points.map((p) => away(p, h.v.tank.body.translation()))); const t = run(150, () => /waits/.test(crew.doing)); expect(t).toBeLessThan(150); expect(near()).toBeLessThan(110); expect(near()).toBeGreaterThan(35); const at = { ...h.v.tank.body.translation() }; run(10); expect(away(at, h.v.tank.body.translation())).toBeLessThan(14); expect(run(120, () => !/waits/.test(crew.doing))).toBeLessThan(120);
  }, 120000);
  test('infantry walks behind a tank that goes for the same flag, and it drives no faster than they walk', async () => {
    const w = await warWorld(8, 4, true, { wits: ['real', 'real'] }), { war, step, hulls } = w, h = hulls.find((q) => q.v.def.side === 'su')!; while (war.lore!.learn(100)); step(); const crew = war.bots.find((q) => q.team === 1 && q.cls === 'at')!, men = war.bots.filter((q) => q.team === 1 && q !== crew && /rifle|smg/.test(q.cls)).slice(0, 3); only(war, [crew, ...men]); step(); if (crew.ride !== h) war.board(crew, h); const t = h.v.tank, aim = war.battle.points[2]; for (const s of war.squads) if (s.team === 1) s.order = aim;
    let walked = 0, fast = 0, n = 0, from = { ...t.body.translation() }; for (let i = 0; i < 80 * 60 && walked < 25; i++) { step(); for (const s of war.squads) if (s.team === 1) s.order = aim; if (i % 30) continue; const at = t.body.translation(), by = men.filter((m) => !m.down && (m.brain as Soldier).guide?.h === h && away(m.pos, at) < 20); if (by.length > 1) { n++; walked += away(at, from); if (t.speed > 4.5) fast++; } from = { x: at.x, y: at.y, z: at.z }; }
    expect(walked).toBeGreaterThan(20); expect(fast / n).toBeLessThan(0.35);
  }, 120000);
  test('they also follow a tank you drive, and get out of its way when it suddenly comes back', async () => {
    const w = await warWorld(8, 5, true, { wits: ['real', 'real'] }), { war, step, hulls, hf } = w, h = hulls.find((q) => q.v.def.side === 'su')!, t = h.v.tank, q0 = t.body.translation(), you: Fighter = { id: 1000, hit: { id: 9000, team: 1, active: false } as never, team: 1, name: 'You', role: 'Rifleman', you: true, hp: 1e6, down: 0, out: false, hurtAt: -99, loud: 0, kills: 0, deaths: 0, flags: 0, points: 0, ride: null, pos: { x: q0.x, y: hf.height(q0.x, q0.z), z: q0.z } }; while (war.lore!.learn(100)); war.enlist(you); step(); h.you = true; you.ride = h;
    const men = war.bots.filter((q) => q.team === 1 && !q.out && /rifle|smg|mg/.test(q.cls)).slice(0, 4), aim = war.battle.points[2]; only(war, men); let with_ = 0, over = 0, close = 0; const at = t.world({ x: 0, y: 0, z: 9 }); men.forEach((m, i) => put(w, m, at.x + i * 2.2 - 3, at.z, aim));
    for (let i = 0; i < 60 * 60; i++) { for (const s of war.squads) if (s.team === 1) s.order = aim; const p = t.body.translation(), yaw = Math.atan2(-(aim.x - p.x), -(aim.z - p.z)), off = Math.atan2(Math.sin(yaw - t.yaw), Math.cos(yaw - t.yaw)), k = (i / 60) % 12; t.throttle = k < 7 ? (t.speed > 2.6 ? 0 : 0.5) : k < 8 ? 0 : -0.8; t.steer = k < 7 ? Math.max(-1, Math.min(1, -off * 2)) : 0; step(); if (men.some((m) => !m.down && t.runsOver(m.pos) && Math.abs(t.speed) > 1.2)) over++; if (men.some((m) => { const l = t.local(m.pos); return Math.abs(l.x) < 1.5 && l.z > 0 && l.z < t.def.half.z + 1.2; })) close++; if (i % 30 === 0) with_ += men.filter((m) => !m.down && (m.brain as Soldier).guide?.h === h).length; }
    expect(with_).toBeGreaterThan(60); expect(over).toBe(0); expect(close).toBeLessThan(60);
  }, 120000);
  test('when you run in past those who wait for the attack, they come along', async () => {
    const took: number[] = []; for (const go of [false, true]) {
      const w = await warWorld(6, 7, false, { wits: ['real', 'real'] }), { war, hf, nav } = w, aim = war.battle.points[2], you: Fighter = { id: 1000, hit: { id: 9000, team: 1, active: false } as never, team: 1, name: 'You', role: 'Rifleman', you: true, hp: 1e6, down: 0, out: false, hurtAt: -99, loud: 0, kills: 0, deaths: 0, flags: 0, points: 0, ride: null, pos: { x: 0, y: 0, z: 0 } }; while (war.lore!.learn(100)); war.enlist(you); w.step();
      const a = war.bots.find((q) => q.team === 1 && !q.out && q.cls === 'rifle')!, k = a.brain as Soldier, step = () => { for (const s of war.squads) if (s.team === 1) s.order = aim; w.step(); }; only(war, [a]); let i = 0; for (; i < 120 * 60 && k.phase !== 'ready'; i++) step(); expect(k.phase).toBe('ready'); const at = { ...a.pos }, x = aim.x - at.x, z = aim.z - at.z, l = Math.hypot(x, z); k.party!.first = war.time; let t = 0;
      for (i = 0; i < 14 * 60 && k.phase === 'ready'; i++) { if (go) { const m = Math.min(l - 6, (i / 60) * 5), p = { x: at.x + (x / l) * m, y: 0, z: at.z + (z / l) * m }; p.y = nav.point(nav.nearest({ ...p, y: hf.height(p.x, p.z) }, 4)).y; Object.assign(you.pos, p); war.sense.set({ id: you.id, team: 1, pos: p, eye: { ...p, y: p.y + 1.6 }, vel: { x: (x / l) * 5, y: 0, z: (z / l) * 5 }, yaw: 0, stance: 'stand', alive: true }); } step(); t = i / 60; } took.push(t); }
    expect(took[1]).toBeLessThan(4.5); expect(took[0]).toBeGreaterThan(took[1] + 3);
  }, 120000);
});
