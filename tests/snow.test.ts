import { describe, expect, it } from 'vitest';
import { Heightfield, SURFACE } from '../src/physics/Heightfield';
import { Print, SOFT, SOIL, Snow } from '../src/physics/Snow';
import { Physics } from '../src/physics/Physics';
import { Character, type MoveIntent } from '../src/physics/Character';
import { walk } from './world';
import { NavGrid } from '../src/nav/NavGrid';
import { Rng } from '../src/core/Rng';
/** Flat ground 64 m wide: snow, with a road along x = 0 and ice for z < -20. */
const land = () => { const n = 65, h = new Float32Array(n * n), s = new Uint8Array(n * n); for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) s[j * n + i] = j - 32 < -20 ? 2 : Math.abs(i - 32) < 4 ? 1 : 0; return new Heightfield(n, 64, h, s); };
const snowy = () => { const hf = land(); hf.snow = new Snow(hf); return hf; };
it('knows every kind of ground', () => { const n = Object.keys(SURFACE).length; for (const l of [SOFT, SOIL]) { expect(l.length).toBe(n); expect(l.every(Number.isFinite)).toBe(true); } });
const mark = (s: Snow, x: number, z: number) => s.collect(x - 0.1, z - 0.1, x + 0.1, z + 0.1, []);
describe('snow', () => {
  it('is deep off the road, thin on the road and gone on the ice', () => { const s = snowy().snow!; for (const [x, z] of [[15, 5], [-20, 12], [22, -8]]) { expect(s.sink(x, z)).toBeGreaterThan(0.1); expect(s.sink(x, z)).toBeLessThan(0.22); } expect(s.sink(0, 5)).toBeLessThan(0.04); expect(s.sink(0, 5)).toBeGreaterThan(0.008); expect(s.sink(15, -27)).toBe(0); });
  it('keeps no print on ice and a shallow one on the road', () => { const s = snowy().snow!, r = new Rng(1), f = () => r.next(); expect(s.boot(15, -27, 0, true, 0, f)).toBe(0); expect(s.total).toBe(0); expect(s.boot(0, 5, 0, true, 0, f)).toBeLessThan(0.05); expect(s.boot(15, 5, 0, true, 0, f)).toBeGreaterThan(0.09); });
  it('presses down where the foot was and nowhere else', () => { const s = snowy().snow!; s.press(Print.Boot, 15, 5, 0.4, 0.16, 0.055, 0.15); expect(s.dent(15, 5)).toBeCloseTo(0.15, 2); expect(s.dent(16, 5)).toBe(0); s.press(Print.Boot, 15, 5, 0.4, 0.16, 0.055, 0.05); expect(s.dent(15, 5)).toBeCloseTo(0.15, 2); });
  it('finds every mark again, once, also across the borders of its bins', () => { const s = snowy().snow!; for (let i = 0; i < 40; i++) s.press(Print.Track, i * 0.5 - 10, 4, 1.2, 0.24, 0.155, 0.1); const all = s.collect(-12, 2, 12, 6, []); expect(all.length).toBe(40); expect(new Set(all).size).toBe(40); expect(mark(s, 0, 4).length).toBeGreaterThan(0); expect(mark(s, 0, 9).length).toBe(0); });
  it('stays quick and keeps the newest marks after a very long battle', () => { const s = snowy().snow!, r = new Rng(3); for (let i = 0; i < 130000; i++) s.press(Print.Boot, r.range(-30, 30), r.range(-18, 30), 0, 0.16, 0.05, 0.1); s.press(Print.Boot, 12.3, 4.5, 0, 0.16, 0.05, 0.1); const last = (s.total - 1) % 60000; expect(mark(s, 12.3, 4.5)).toContain(last); expect(s.fresh.length).toBeLessThan(8100); const t = performance.now(); for (let i = 0; i < 200; i++) s.collect(-25, -18, 25, 30, []); expect((performance.now() - t) / 200).toBeLessThan(12); });
  it('turns into a beaten track when enough people walk there', () => { const s = snowy().snow!, r = new Rng(5), f = () => r.next(); expect(s.pack(15, 5)).toBe(0); const fresh = s.speed(15, 5), cost = s.cost(15, 5); s.trail([[15, -10], [15, 20]], 8, f, () => true); expect(s.pack(15, 5)).toBeGreaterThan(0.6); expect(s.speed(15, 5)).toBeGreaterThan(fresh + 0.08); expect(s.cost(15, 5)).toBeLessThan(cost - 0.15); expect(s.speed(0, 5)).toBeGreaterThan(0.94); expect(fresh).toBeLessThan(0.82); });
  it('gives craters that reach the soil but not deeper than the snow and a bit', () => { const s = snowy().snow!, r = new Rng(6); const d = s.crater(15, 5, 1.4, () => r.next()); expect(d).toBeGreaterThan(s.sink(15, 5)); expect(d).toBeLessThanOrEqual(0.32); expect(s.crater(15, -27, 1.4, () => 0.5)).toBe(0); });
});
describe('walking in snow', () => {
  const go: MoveIntent = { x: 0, z: -1, sprint: false, jump: false, stance: 'stand' };
  /** Speed in metres per second once under way. */
  const pace = (c: Character, m = go) => { for (let i = 0; i < 60; i++) c.step(1 / 60, m); const a = c.pos.z; for (let i = 0; i < 90; i++) c.step(1 / 60, m); return Math.abs(c.pos.z - a) / 1.5; };
  const place = async () => { const hf = snowy(), ph = await Physics.create(); ph.addTerrain(hf); ph.refresh(); return { hf, ph, at: (x: number, z: number) => new Character(ph, { x, y: hf.height(x, z) + 0.05, z }) }; };
  it('sinks in, sees from lower down and is slower than on the road or in a trail', async () => {
    const { hf, at } = await place(), r = new Rng(7), road = at(0, 24), deep = at(15, 24), a = pace(road), b = pace(deep); expect(deep.soil).toBe(true); expect(deep.sunk).toBeGreaterThan(0.1); expect(road.sunk).toBeLessThan(0.04); expect(road.eye - deep.eye).toBeGreaterThan(0.07); expect(b / a).toBeGreaterThan(0.7); expect(b / a).toBeLessThan(0.88);
    hf.snow!.trail([[15, 28], [15, -5]], 9, () => r.next(), () => true); expect(pace(at(15, 24)) / a).toBeGreaterThan(b / a + 0.07);
  });
  it('does not sink on a floor above the snow', async () => { const { ph } = await place(); ph.addBox({ x: 15, y: 0.5, z: 15 }, { x: 4, y: 0.1, z: 4 }); ph.refresh(); const c = new Character(ph, { x: 15, y: 0.7, z: 15 }); walk(ph, c, {}, 1); expect(c.pos.y).toBeCloseTo(0.6, 1); expect(c.soil).toBe(false); expect(c.sunk).toBeLessThan(0.005); });
  it('tires a runner sooner in fresh snow', async () => { const { at } = await place(), run = { ...go, sprint: true }, left = (c: Character) => { for (let i = 0; i < 180; i++) c.step(1 / 60, run); return c.stamina; }; expect(left(at(15, 26))).toBeLessThan(left(at(0, 26)) - 0.05); });
  it('lets bots prefer roads and beaten tracks', async () => {
    const { hf, ph } = await place(), nav = new NavGrid(hf, 0.5), r = new Rng(9); nav.build(ph, 1); const c = (x: number, z: number) => nav.cost[nav.index(x, z)]; expect(c(15, 5)).toBeGreaterThan(c(0, 5) + 4); const was = c(15, 5); hf.snow!.onTrod = (x, z) => nav.tread(x, z); hf.snow!.trail([[15, 20], [15, -5]], 8, () => r.next(), () => true); let now = 0; for (let z = 0; z < 10; z += 0.5) now += c(15, z) / 20; expect(now).toBeLessThan(was - 2); expect(c(22, 5)).toBeGreaterThan(c(0, 5) + 4);
  });
});
