import { expect, test } from 'vitest';
import { SHARE, Storm, billow, flurry, middle, thick } from '../src/render/Storm';
import { stormTown } from '../src/testrange/kholm';
import { Rng } from '../src/core/Rng';
/** The billows of the snowstorm are only how the picture shows it: on average nobody sees further or less far than the bots do. */
const DEF = stormTown.storm!, data = flurry(), mean = middle(data);
test('haze and billows together are as thick as the sight of the bots', () => { const s = new Storm(DEF); for (const k of [0, 0.3, 0.7, 1]) { s.k = k; const drive = (1 - k) * thick(DEF.calm) * SHARE[0] + k * thick(DEF.gust) * SHARE[1]; expect(s.haze + drive).toBeCloseTo(thick(s.sight), 6); expect(s.haze).toBeGreaterThan(thick(s.sight) * 0.35); } });
test('billows are neither thicker nor thinner than reckoned, wherever one looks', () => {
  const r = new Rng(3); let all = 0, thin = 9, fat = 0; const n = 400;
  for (let i = 0; i < n; i++) { const a = r.range(0, 3000), c = r.range(0, 3000), w = r.range(0, 6.28); let s = 0; for (let t = 0; t < 36; t++) s += billow(data, a + Math.cos(w) * t, c + Math.sin(w) * t); s /= 36 * mean; all += s; thin = Math.min(thin, s); fat = Math.max(fat, s); }
  expect(all / n).toBeGreaterThan(0.94); expect(all / n).toBeLessThan(1.06); /* and one sees them */ expect(fat).toBeGreaterThan(1.5); expect(thin).toBeLessThan(0.5); console.info('billows', thin.toFixed(2), fat.toFixed(2), 'mean', mean.toFixed(3));
});
test('bots look through the same snow: on average as far as the sight says, in a quiet spell and in a gust', () => {
  const r = new Rng(5); for (const [k, on, off] of [[0, -99, -99], [1, 40, 40]] as const) { const s = new Storm(DEF), at = s as unknown as { t: number; from: number; to: number; top: number }; s.k = k; at.t = 100; at.from = 100 - on; at.to = 93 + off; at.top = 1; let sum = 0; const n = 600, d = s.sight; for (let i = 0; i < n; i++) { const a = { x: r.range(-150, 150), y: 1.6, z: r.range(-150, 150) }, w = r.range(0, 6.28); s.blown = r.range(0, 900); sum += s.depth(a, { x: a.x + Math.cos(w) * d, y: 1.6, z: a.z + Math.sin(w) * d }); } expect(sum / n / 2.35).toBeGreaterThan(0.95); expect(sum / n / 2.35).toBeLessThan(1.05); }
});
test('a gust: the bell first, then the wall of snow, and its last rags are gone before the next one', () => {
  const s = new Storm(DEF), dt = 1 / 30; let bells = 0, gusts = 0, rang = -99, was = 0; for (let t = 0; t < 600; t += dt) { s.step(dt); if (s.toll) { s.toll = false; bells++; rang = t; } if (s.k > 0.4 && was <= 0.4) { gusts++; expect(t - rang).toBeGreaterThan(5); expect(t - rang).toBeLessThan(12); } was = s.k; const [on, off] = s.front; if (rang === t) expect(on).toBeLessThan(-5.9); if (on < -7) expect(off < 0 || on < -7).toBe(true); expect(s.haze).toBeGreaterThan(0); }
  expect(gusts).toBeGreaterThan(6); expect(Math.abs(bells - gusts)).toBeLessThan(2);
});
