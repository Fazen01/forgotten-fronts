import { expect, test } from 'vitest';
import { Daylight } from '../src/render/Daylight';
import { put } from './green';
import { greenModels } from './models';
/** Floors that end up under open sky must not stay as dark as they were indoors; closed rooms must not change at all. */
test('daylight falls on the floor only where walls and roof are gone', async () => {
  for (const name of ['talo', 'koulu', 'asema', 'barn']) {
    const { ph, d, s } = await put(name), m = greenModels.get(name)!, light = new Daylight(s, m.parts), run = () => { let t = 0; for (; t < 4000 && !light.idle; t++) light.step(ph, 1 / 60); return t; }, look = () => m.parts.filter((p) => p.set !== 'glass').map((p) => { const was = p.geo.getAttribute('surf').array as Uint8Array, out = was.slice(); light.apply(p, was, out); return { p, was, out }; });
    expect(light.spots.length, name).toBeGreaterThan(20); for (const { was, out } of look()) expect(out.every((v, i) => v === was[i]), `${name}: whole house`).toBe(true);
    const west = s.pieces.filter((p) => p.def.kind !== 'fixed' && p.def.kind !== 'rubble' && p.box.max.x < 0.5); for (const p of west) (d as unknown as { set: (...a: unknown[]) => void }).set(p, 'gone'); ph.refresh(); for (const p of west) light.gone(p); const n = run(); expect(n, name).toBeLessThan(400);
    let up = 0, far = 0; for (const { p, was, out } of look()) { const P = p.geo.getAttribute('position').array; for (let v = 0; v < was.length / 4; v++) { const a = was[v * 4 + 1], b = out[v * 4 + 1]; expect(b).toBeGreaterThanOrEqual(a); for (const k of [0, 2, 3]) if (out[v * 4 + k] !== was[v * 4 + k]) far++; if (b > a + 20) { up++; if (P[v * 3] > 5.6) far++; } } } expect(up, `${name}: corners that got lighter`).toBeGreaterThan(60); expect(far, `${name}: light where it does not belong`).toBe(0);
  }
}, 60000);
