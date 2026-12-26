import { expect, test } from 'vitest';
import { gunClip } from '../src/weapons/clips';
import { NATIONS, THROWS, WEAPONS as ALL, type WeaponDef } from '../src/weapons/defs';
import { Weapon, type Ev, type Situation } from '../src/weapons/Weapon';

const WEAPONS: Record<string, WeaponDef> = ALL;
const calm: Situation = { trigger: false, aim: false, reload: false, blocked: false, speed: 0, stance: 'stand', grounded: true, rested: false };
/** Runs a gun that has so many rounds left until its reload is over. */
const reload = (id: string, rounds: number, reserve = WEAPONS[id].reserve) => {
  const w = new Weapon(WEAPONS[id]), ev: Ev[] = []; w.rounds = rounds; w.reserve = reserve; let t = 0;
  ev.push(...w.step(1 / 60, { ...calm, reload: true })); expect(w.reloading, id).toBe(true);
  while (w.reloading && t < 20) { ev.push(...w.step(1 / 60, calm)); t += 1 / 60; }
  return { w, ev, t, count: (type: Ev['type']) => ev.filter((e) => e.type === type).length };
};
test('Lee-Enfield: two strips when empty, one strip for five, else round by round', () => {
  const empty = reload('smle', 0), five = reload('smle', 5), two = reload('smle', 8), last = reload('smle', 0, 7);
  expect([empty.w.rounds, five.w.rounds, two.w.rounds, last.w.rounds]).toEqual([10, 10, 10, 5]); expect(last.w.reserve).toBe(2);
  expect(empty.t).toBeGreaterThan(five.t + 0.8); expect(empty.t).toBeLessThan(5.5);
});
test('Carcano: the whole clip goes in, and nothing rings out after the last shot', () => {
  const a = reload('carcano', 0), b = reload('carcano', 2); expect([a.w.rounds, b.w.rounds]).toEqual([6, 6]); expect(a.count('dropclip')).toBe(0); expect(b.count('dropclip')).toBe(1);
  const w = new Weapon(WEAPONS.carcano), ev: Ev[] = []; for (let t = 0; t < 12; t += 1 / 60) ev.push(...w.step(1 / 60, { ...calm, trigger: Math.floor(t * 2) % 2 === 0 })); expect(ev.some((e) => e.type === 'sound' && e.name === 'ping')).toBe(false); expect(ev.some((e) => e.type === 'dropclip')).toBe(false);
});
test('revolver: no case flies away while shooting, all fired ones fall out when it tips open', () => {
  const w = new Weapon(WEAPONS.enfield2), ev: Ev[] = []; for (let k = 0; k < 4; k++) { ev.push(...w.step(1 / 60, { ...calm, trigger: true })); for (let i = 0; i < 40; i++) ev.push(...w.step(1 / 60, calm)); }
  expect(w.rounds).toBe(2); expect(ev.some((e) => e.type === 'eject')).toBe(false); const r = reload('enfield2', 2); expect(r.count('eject')).toBe(4); expect(r.w.rounds).toBe(6);
});
test('Breda: a strip of twenty into its box, and the handle only when it was empty', () => { const a = reload('breda30', 0), b = reload('breda30', 7); expect([a.w.rounds, b.w.rounds]).toEqual([20, 20]); expect(a.t).toBeGreaterThan(b.t + 0.4); expect(b.t).toBeLessThan(3.6); });
test('every kit of Britain and Italy has its own guns and grenades, with clean movements', () => {
  const own = new Set<string>(); for (const n of ['uk', 'it'] as const) for (const c of NATIONS[n].classes) { for (const g of c.guns) own.add(g); for (const [t] of c.throws) expect(['mills', 'srcm', 'carica', 'tnt'], t).toContain(t); }
  expect([...own].sort()).toEqual(['breda30', 'bren', 'carcano', 'carcanos', 'enfield2', 'm34', 'mab38', 'smle', 'smles', 'sten']); expect(THROWS.carica.set).toBe('throws48');
  for (const id of own) for (const n of ['draw', 'load', 'loadEmpty', 'cycle'] as const) {
    if (n === 'cycle' && WEAPONS[id].mode !== 'bolt') continue; if ((n === 'load' || n === 'loadEmpty') && WEAPONS[id].load === 'single') continue; const c = gunClip(WEAPONS[id], n);
    for (const tr of [c.gun, c.R, c.L, ...Object.values(c.parts), c.show]) for (let i = 1; i < tr.length; i++) expect(tr[i][0], `${id} ${n}`).toBeGreaterThanOrEqual(tr[i - 1][0] as number);
    for (const e of c.ev) expect(e[0], `${id} ${n} ${e[1]}`).toBeLessThan(c.dur);
  }
});
