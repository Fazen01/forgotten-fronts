import { describe, expect, test } from 'vitest';
import { mapWorld } from './mapworld';
import { warWorld } from './warworld';
import { wander } from './wander';
import { Character } from '../src/physics/Character';
import { NavGrid } from '../src/nav/NavGrid';
import { Agent } from '../src/ai/Agent';
import { FLAGS } from '../src/maps/honkajarvi';
import type { Heightfield } from '../src/physics/Heightfield';
/** Nobody, neither you nor a bot, may end up in a place without a way out. */
const DT = 1 / 60;
describe('no way in without a way out', () => {
  test('outhouses: in and out again, however you walk, and bots too', async () => {
    const { ph, hf, placed } = await mapWorld(), c = new Character(ph, { x: 0, y: 50, z: 0 }), nav = new NavGrid(hf as Heightfield, 0.75), houses = placed.filter((p) => p.n === 'outhouse'), bad: string[] = []; nav.build(ph, 40); nav.budgetMs = 50; let inside = 0; expect(houses.length).toBe(3);
    for (const h of houses) {
      const cs = Math.cos(h.yaw), sn = Math.sin(h.yaw), W = (u: number, v: number) => ({ x: h.x + u * cs + v * sn, z: h.z - u * sn + v * cs }), loc = (p: { x: number; z: number }) => ({ u: (p.x - h.x) * cs - (p.z - h.z) * sn, v: (p.x - h.x) * sn + (p.z - h.z) * cs }), go = (du: number, dv: number, stance: 'stand' | 'crouch' | 'prone', sprint = false, jump = false) => { const l = Math.hypot(du, dv) || 1; c.step(DT, { x: (du * cs + dv * sn) / l, z: (-du * sn + dv * cs) / l, sprint, jump, stance }); ph.fixed(DT); };
      for (const mode of ['walk', 'sprint', 'jump', 'crouch', 'prone'] as const) for (const u0 of [-0.5, 0, 0.5]) for (const to of [-0.2, 0.2]) {
        const s = W(u0, 2.2), st = mode === 'crouch' || mode === 'prone' ? mode : 'stand'; c.teleport({ x: s.x, y: hf.height(s.x, s.z) + 0.05, z: s.z }); c.stamina = 1; for (let i = 0; i < (mode === 'prone' ? 330 : 150); i++) { const l = loc(c.pos); go(to - l.u * (l.v > 0.7 ? 1 : 0.4), -0.4 - l.v, st, mode === 'sprint', mode === 'jump' && i % 40 === 20); }
        const l = loc(c.pos); if (Math.abs(l.u) > 0.75 || Math.abs(l.v) > 0.75) continue; inside++; let out = false; for (let i = 0; i < 150 && !out; i++) { go(-loc(c.pos).u * 2, 1, 'stand'); out = loc(c.pos).v > 1.1; } if (!out) bad.push(`${mode} ${u0} ${to}`); }
      const a = new Agent(ph, nav, { ...W(0, 0), y: h.y + 0.15 }, 1), g = W(0, 6); a.moveTo({ x: g.x, y: h.y, z: g.z }); for (let i = 0; i < 300; i++) { nav.fixed(DT); a.step(DT, []); ph.fixed(DT); } if (loc(a.body.pos).v < 3) bad.push('bot'); a.dispose();
    } expect(inside).toBeGreaterThan(80); expect(bad).toEqual([]);
  }, 60000);
  test('lying down in the gap behind the hay, you can get up and out', async () => {
    const { ph, placed } = await mapWorld(), h = placed.find((p) => p.n === 'barn' && Math.hypot(p.x - 122, p.z - 101) < 3)!, cs = Math.cos(h.yaw), sn = Math.sin(h.yaw), at = { x: h.x + 4.47 * cs - 3.38 * sn, y: h.y + 0.13, z: h.z - 4.47 * sn - 3.38 * cs }, c = new Character(ph, { ...at, y: 60 }); for (let i = 0; i < 5; i++) c.step(DT, { x: 0, z: 0, sprint: false, jump: false, stance: 'prone' });
    for (let q = 0; q < 8; q++) { c.teleport(at); for (let i = 0; i < 150; i++) { c.step(DT, { x: Math.cos(q * 0.785), z: Math.sin(q * 0.785), sprint: false, jump: false, stance: 'stand' }); ph.fixed(DT); } expect(c.stance, `direction ${q}`).toBe('stand'); }
  }, 60000);
  test('160 men wander through and over everything, and then all find the way to a flag', async () => {
    const where = wander(await mapWorld(), FLAGS, 160, 4242); expect(where.filter((w) => w.up < 1.5)).toEqual([]); /* upstairs and on roofs bots need help, see below */ expect(where.length).toBeLessThan(4);
  }, 90000);
  test('a bot that ended up upstairs is helped down', async () => {
    const { war, step, hf } = await warWorld(2, 3, false); for (let i = 0; i < 60; i++) step();
    const [a, b] = war.bots.filter((q) => !q.out); a.a.body.teleport({ x: 14.33, y: 6.65, z: 32.4 }); b.a.body.teleport({ x: -23.0, y: 6.5, z: 33.5 }); const high = (q: typeof a) => q.a.body.pos.y - hf.height(q.a.body.pos.x, q.a.body.pos.z) > 1.5; expect(high(a) && high(b)).toBe(true); let t = 0; for (; t < 45 * 60 && ((high(a) && !a.down) || (high(b) && !b.down)); t++) step(); expect(t).toBeLessThan(45 * 60); expect(war.freed).toBeGreaterThan(0);
  }, 90000);
});
