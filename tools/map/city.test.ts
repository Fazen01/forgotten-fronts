// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import * as V from '../../src/maps/viipuri';
import { greenModels, foot as Fp } from '../../tests/models';
/** Writes the city to a file so city.py can draw it from above. */
test('dump', { timeout: 60000 }, () => {
  const t0 = performance.now(), m = V.viipuri(), hf = m.town.hf, ms = performance.now() - t0, foot: Record<string, number[]> = {}, low: Record<string, number[]> = {}; for (const n of greenModels.keys()) { const f = Fp(n, 1e9, greenModels), l = Fp(n, 2.6, greenModels); foot[n] = [f.x0, f.x1, f.z0, f.z1]; low[n] = [l.x0, l.x1, l.z0, l.z1]; }
  writeFileSync(process.env.OUT!, JSON.stringify({ size: V.SIZE, ms, missing: [...new Set(m.things.map((i) => i.n.split('@')[0]))].filter((n) => !greenModels.has(n)), spare: V.spare.filter((q) => q[1] < -0.05 || q[1] > 2.2), h: [...hf.h].map((v) => +v.toFixed(2)), s: [...hf.surf], fine: [...hf.fine!], trees: m.trees.map((t) => [+t.x.toFixed(1), +t.z.toFixed(1), t.kind]), items: m.things.map((i) => [i.n, i.x, i.z, i.yaw]), lots: V.lots.map((h) => [h.n, h.x, h.z, h.yaw, h.hw, h.hd]), foot, low, flags: V.FLAGS, bases: V.BASES, edge: V.EDGE, burnt: V.burnt.map((b) => [b.n, b.x, b.z, b.yaw]), hulks: V.HULKS.map((b) => [b.x, b.z, b.yaw]) }));
});
