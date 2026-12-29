import { expect, test } from 'vitest';
import { greenModels } from './models';
import { Structure } from '../src/physics/Destruction';
import { NEW } from './green';
import { houseChecks } from './housechecks';
/** The houses of the summer map. */
test('every summer model is complete and nothing falls down by itself', () => {
  expect(greenModels.size).toBeGreaterThan(150); for (const [n, m] of greenModels) { expect(new Set(m.def.pieces.map((p) => p.id)).size, n).toBe(m.def.pieces.length); for (const p of m.def.pieces) { expect(p.boxes.length, `${n} ${p.id}`).toBeGreaterThan(0); for (const b of p.boxes) expect(Object.values(b.c).concat(Object.values(b.h), Object.values(b.q)).every(Number.isFinite), `${n} ${p.id}`).toBe(true); } for (const q of m.parts) { const v = q.geo.getAttribute('position').count; let top = 0; for (const i of q.index) if (i > top) top = i; expect(top, n).toBeLessThan(v); }
    const s = new Structure(m.def, { x: 0, y: 0, z: 0 }, 0.4), ok = s.stable(); expect(s.pieces.filter((p) => p.state !== 'hidden' && !ok[p.i]).map((p) => p.def.id), n).toEqual([]); }
}, 60000);
houseChecks(NEW, ['kellari']);
