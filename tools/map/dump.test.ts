// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import * as H from '../../src/maps/honkajarvi';
import * as R from '../../src/maps/ruiskoski';
import { models, greenModels, foot as Fp } from '../../tests/models';
/** Writes the map to a file so picture.py can draw it from above. */
test('dump', () => {
  const t0 = performance.now(), green = process.env.MAP === 'ruiskoski', { FLAGS, BASES, SIZE } = green ? R : H, m = green ? R.ruiskoski() : H.honkajarvi(), hf = m.land.field(), ms = performance.now() - t0, foot: Record<string, number[]> = {}, all = green ? greenModels : models; for (const n of all.keys()) { const f = Fp(n, 1e9, all); foot[n] = [f.x0, f.x1, f.z0, f.z1]; }
  const need = new Set(m.things.items.map((i) => i.n)), missing = [...need].filter((n) => !all.has(n.split('@')[0])), nan = [...hf.h].filter((v) => !Number.isFinite(v)).length;
  writeFileSync(process.env.OUT!, JSON.stringify({ size: SIZE, ms, missing, nan, h: [...hf.h].map((v) => +v.toFixed(2)), s: [...hf.surf], trees: m.trees.map((t) => [+t.x.toFixed(1), +t.z.toFixed(1), t.kind]), items: m.things.items.map((i) => [i.n, i.x, i.z, i.yaw, i.y]), stones: m.things.stones.map((i) => [i.n, i.x, i.z, i.s]), foot, flags: FLAGS, bases: BASES, poles: m.poles, river: [...hf.h].map((v, i) => ('tide' in m.land && m.land.tide && m.land.tide[i] > v ? 1 : 0)), burnt: green ? R.ruiskoski().burnt.map((b) => [b.n, b.x, b.z, b.yaw]) : [], hulks: green ? R.HULKS.map((b) => [b.x, b.z, b.yaw]) : [] }));
});
