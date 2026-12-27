import { expect, test } from 'vitest';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { existsSync, readFileSync } from 'node:fs';
import * as THREE from 'three';
import { SUMMER_AFTERNOON, WINTER_AFTERNOON, tint } from '../src/render/Atmosphere';
import { CLOUD_N, cloudOver, looks } from '../src/render/SkyLight';
import { DEFAULT_KEYS } from '../src/core/Input';
import { SETTINGS } from '../src/ui/settings';
const airs = { winter: WINTER_AFTERNOON, summer: SUMMER_AFTERNOON };
test('the old look is exactly what it was, however often you switch', () => {
  for (const [n, a] of Object.entries(airs)) {
    expect(a.fresh, n).toBeTruthy(); tint(a, true); const fresh = looks.slice(); expect(fresh[0]).toBe(1); expect(fresh[2]).toBeGreaterThan(0); expect(fresh[2]).toBeLessThan(0.6);
    for (let k = 0; k < 3; k++) {
      const d = tint(a, false), h = new THREE.Color(a.horizon), g = new THREE.Color(a.glow); for (const w of ['sun', 'sunPower', 'exposure', 'fogDensity', 'ambient', 'zenith', 'horizon', 'glow'] as const) expect(d[w], n + ' ' + w).toBe(a[w]);
      expect([looks[0], looks[2], looks[3]], n + ': nothing of the new look').toEqual([0, 0, 0]); [h.r, h.g, h.b].forEach((v, i) => expect(looks[12 + i]).toBeCloseTo(v, 5)); [g.r, g.g, g.b].forEach((v, i) => expect(looks[16 + i]).toBeCloseTo(v, 5));
      tint(a, true); expect([...looks], n + ': the same new look again').toEqual([...fresh]);
    }
  }
});
test('both maps have a painted sky of the size the game expects', () => {
  for (const [n, a] of Object.entries(airs)) { const f = `public/assets/textures/${a.fresh!.picture}`; expect(existsSync(f), f).toBe(true); const b = readFileSync(f), at = b.indexOf('ispe'); expect(at, n).toBeGreaterThan(0); const w = b.readUInt32BE(at + 8), h = b.readUInt32BE(at + 12); expect(w, n).toBe(h * 4); expect(w, n).toBeLessThanOrEqual(8192); expect(b.length, n).toBeLessThan(2.5e6); }
});
test('L switches the look, nothing else uses L, and the start page offers both', () => {
  expect(Object.entries(DEFAULT_KEYS).filter(([, k]) => k.includes('KeyL')).map(([a]) => a)).toEqual(['look']); const row = SETTINGS.flatMap((g) => g.rows).find((r) => r.key === 'oldlook')!; expect('options' in row && row.options).toEqual([[0, 'New'], [1, 'Old']]);
});
test('cloud shadows are big, soft and slow', () => {
  const n = CLOUD_N, d = new Uint8ClampedArray(n * n * 4), rnd = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })(); for (let i = 0; i < n * n; i++) d[i * 4] = Math.round(rnd() * 255); /* the worst picture there could be */
  for (const a of [SUMMER_AFTERNOON, WINTER_AFTERNOON]) { const k = a.fresh!.patch!, shade = a.fresh!.shade!; expect(shade).toBeLessThanOrEqual(0.3); let step = 0; for (let x = 0; x < 900; x += 1.2) for (const z of [0, 77, 200]) step = Math.max(step, Math.abs(cloudOver(d, (x + 1.2) * k, z * k) - cloudOver(d, x * k, z * k)) * shade); /* one second of drifting */ expect(step).toBeLessThan(0.05); }
  expect(cloudOver(d, 0.3, 0.6)).toBeCloseTo(cloudOver(d, 1.3, -0.4), 6); d.fill(0); expect(cloudOver(d, 0.2, 0.2)).toBe(0); d.fill(255); expect(cloudOver(d, 0.2, 0.2)).toBe(1);
});
