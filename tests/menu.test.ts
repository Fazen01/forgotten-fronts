import { expect, test, vi } from 'vitest';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { existsSync, readFileSync, statSync } from 'node:fs';
import { ALL, FLAG, FRONTS, LANDS, TESTS, frontOf } from '../src/ui/fronts';
import { BOTS, SETTINGS, onSetting, sizesOf, store } from '../src/ui/settings';
import { AREAS, type Area, type AreaName } from '../src/testrange/areas';
import { NATIONS } from '../src/weapons/defs';
test('the menu offers every place of the game exactly once, and says what is true about it', () => {
  expect(ALL.map((f) => f.id).sort()).toEqual(Object.keys(AREAS).sort());
  for (const f of ALL) { const a = AREAS[f.id as AreaName] as Area; expect(f.sides, f.id).toEqual(a.sides ?? ['fi', 'su']); expect(f.flags, f.id).toBe(a.war?.flags.length ?? 0); expect(f.ways === 'None', f.id + ': vehicles').toBe(!a.tanks.length); expect(!!f.test, f.id).toBe(TESTS.includes(f)); expect(sizesOf(f)).toContain(f.crowd); expect(sizesOf(f).length, f.id).toBe(f.crowd > 18 ? 5 : 4); expect(f.tone).toMatch(/^#[0-9a-f]{6}$/); expect(frontOf(f.id)).toBe(f); }
  expect(frontOf('nowhere')).toBeNull(); for (const f of FRONTS) expect(f.flags, f.id).toBeGreaterThanOrEqual(/^big/.test(f.id) ? 6 : 5); expect(FRONTS.map((f) => f.year)).toEqual(FRONTS.map((f) => f.year).sort());
  for (const [n, l] of Object.entries(LANDS)) { expect(l.name).toBe(NATIONS[n as keyof typeof NATIONS].name); expect(FLAG[n as keyof typeof FLAG]).toContain('<svg'); }
});
test('every place has its two pictures, and they are small files', () => { for (const f of ALL) for (const s of ['', '_s']) { const p = `public/assets/menu/${f.id}${s}.avif`; expect(existsSync(p), p).toBe(true); expect(statSync(p).size, p).toBeLessThan(s ? 40e3 : 320e3); } });
test('choosing a map loads nothing: the menu never reaches the code of the game', () => {
  const seen = new Set<string>(), walk = (f: string) => { if (seen.has(f)) return; seen.add(f); const s = readFileSync(f, 'utf8') as string; for (const [, type, from] of s.matchAll(/^import (type )?[^'\n]*'(\.[^']+)'/gm)) if (!type && !/\.(css|svg|json)/.test(from)) walk('src/' + new URL(from, 'http://x/' + f.slice(4)).pathname.slice(1) + '.ts'); }; walk('src/main.ts');
  expect([...seen].sort()).toEqual(['src/main.ts', 'src/ui/el.ts', 'src/ui/fronts.ts', 'src/ui/menu.ts', 'src/ui/settings.ts']);
});
test('settings are remembered, tell who listens, and start with something that can be chosen', () => {
  const heard: string[] = [], stop = onSetting((k) => heard.push(k)); store.set('quality', 1); expect(store.get('quality', 2)).toBe(1); store.setWord('place', 'viipuri'); expect(store.word('place', '')).toBe('viipuri'); stop(); store.set('quality', 2); expect(heard).toEqual(['quality', 'place']); expect(store.get('nothing', 7)).toBe(7);
  const rows = SETTINGS.flatMap((g) => g.rows); expect(new Set(rows.map((r) => r.key)).size).toBe(rows.length); for (const r of rows) if ('options' in r) expect(r.options.map(([v]) => v), r.key).toContain(r.d); else expect(r.d >= r.min && r.d <= r.max).toBe(true);
});
test('two kinds of soldiers, Classic first, one sentence about them, and whoever had the old ones gets Classic', async () => {
  expect(BOTS.options).toEqual([[0, 'Classic'], [2, 'Realistic']]); expect(BOTS.d).toBe(0); expect(BOTS.about!.split('.').filter(Boolean)).toHaveLength(1);
  for (const [had, gets] of [[null, 0], ['0', 0], ['1', 0], ['2', 2]] as const) { const box = new Map<string, string>(had === null ? [] : [['ff.bots', had]]); vi.stubGlobal('localStorage', { getItem: (k: string) => box.get(k) ?? null, setItem: (k: string, v: string) => { box.set(k, v); } }); vi.resetModules(); const again = await import('../src/ui/settings'); expect(again.store.get('bots', 0), `had ${had}`).toBe(gets); } vi.unstubAllGlobals();
});
test('two cores only by themselves where there are at least four, and everybody can choose', async () => {
  for (const [has, gets] of [[undefined, 1], [2, 1], [3, 1], [4, 2], [16, 2]] as const) { vi.stubGlobal('navigator', { hardwareConcurrency: has }); vi.resetModules(); const { CORES, SETTINGS: all } = await import('../src/ui/settings'); expect(CORES.d, `${has} cores`).toBe(gets); expect(CORES.options.map(([v]) => v)).toEqual([1, 2]); expect(all.find((g) => g.title === 'Battle')!.rows).toContain(CORES); }
  vi.unstubAllGlobals(); vi.resetModules();
});
