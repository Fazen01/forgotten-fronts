import { expect, test } from 'vitest';
import { AutoScale, QUALITY } from '../src/render/Pipeline';
import { SETTINGS } from '../src/ui/settings';
test('three graphics settings, each painted with fewer dots than the screen has', () => {
  const row = SETTINGS.flatMap((s) => s.rows).find((r) => r.key === 'quality')!; expect('options' in row && row.options).toEqual([[0, 'Low'], [1, 'Medium'], [2, 'High']]); expect(row.d).toBe(2);
  for (const q of Object.values(QUALITY)) { expect(q.dots).toBeGreaterThan(0.6); expect(q.dots).toBeLessThan(0.98); } expect(QUALITY.high.samples).toBe(4); // fewer make thin things flicker
});
test('a slow computer never gets less than half the dots each way', () => {
  for (const q of Object.values(QUALITY)) { const p = { scale: 1, q, setScale(s: number) { this.scale = s; } }, a = new AutoScale(p); for (let t = 0; t < 120; ) { const dt = 0.045 * (0.2 + 0.8 * p.scale * p.scale); a.frame(dt); t += dt; } expect(p.scale * q.dots).toBeGreaterThan(0.499); expect(p.scale).toBeLessThan(1); }
});
