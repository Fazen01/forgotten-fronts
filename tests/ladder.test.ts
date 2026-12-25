import { describe, expect, test } from 'vitest';
import { Character } from '../src/physics/Character';
import type { Physics } from '../src/physics/Physics';
import type { V3 } from '../src/core/math';
import { greenModels, models } from './models';
import { Destruction, Structure } from '../src/physics/Destruction';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Arsenal } from '../src/weapons/Arsenal';
import { DT, idle, world } from './world';
import { NEW, put } from './green';
/** Walks (or climbs) towards a point as a player would: W held down, looking there. */
function go(ph: Physics, c: Character, to: { x: number; z: number }, secs: number, done: () => boolean, climb = 1) { let i = 0; for (; i < secs * 60 && !done(); i++) { const dx = to.x - c.pos.x, dz = to.z - c.pos.z, l = Math.hypot(dx, dz) || 1; c.step(DT, { ...idle, x: (dx / l) * 0.8, z: (dz / l) * 0.8, grab: true, climb }); ph.fixed(DT); } return i < secs * 60; }
const near = (c: Character, p: { x: number; z: number }, d = 0.35) => () => Math.hypot(c.pos.x - p.x, c.pos.z - p.z) < d;
const free = (ph: Physics, c: Character) => !ph.overlapsCapsule({ x: c.pos.x, y: c.pos.y + 0.95, z: c.pos.z }, 0.55, 0.24, 1, c.body);
describe('ladders', () => {
  test('up the water tower, round the lookout post and down again', async () => {
    const { ph, s } = await put('vesitorni'), c = new Character(ph, { x: 0, y: 0.2, z: 6 }); expect(ph.ladders.length).toBe(1);
    expect(go(ph, c, { x: 0, z: 1.2 }, 8, near(c, { x: 0, z: 1.2 }))).toBe(true); expect(go(ph, c, { x: -1.5, z: -1.5 }, 6, () => c.climbing)).toBe(true); expect(go(ph, c, { x: -1.5, z: -1.5 }, 9, () => !c.climbing && !c.vaulting && c.grounded)).toBe(true); expect(c.pos.y).toBeGreaterThan(6.5); expect(c.pos.y).toBeLessThan(6.8); expect(free(ph, c)).toBe(true);
    for (const p of [{ x: -2.6, z: -0.1 }, { x: -1.0, z: 0.4 }, { x: -0.1, z: 1.85 }, { x: 2.0, z: 1.2 }, { x: 2.72, z: 0 }, { x: 1.4, z: -1.9 }, { x: 0, z: -2.5 }, { x: -1.5, z: -2.5 }, { x: -2.55, z: -1.3 }, { x: -2.6, z: -0.1 }]) { expect(go(ph, c, p, 5, near(c, p)), `to ${p.x}, ${p.z} from ${c.pos.x.toFixed(2)}, ${c.pos.y.toFixed(2)}, ${c.pos.z.toFixed(2)}`).toBe(true); expect(c.pos.y).toBeGreaterThan(6.4); }
    // back over the edge: he takes hold instead of falling six metres
    expect(go(ph, c, { x: -1.2, z: -1.2 }, 5, () => c.climbing)).toBe(true); expect(c.face).not.toBeNull(); expect(go(ph, c, { x: 0, z: 0 }, 9, () => !c.climbing && c.grounded, -1)).toBe(true); expect(c.pos.y).toBeLessThan(0.3); expect(c.takeLanding()).toBeLessThan(3); expect(free(ph, c)).toBe(true); expect(s.pieces.find((p) => p.def.id === 'ladder')!.state).toBe('ok');
  });
  test.each([0, 0.7, 2.1, 3.9])('up to the hay loft of a barn turned by %s, and down', async (yaw) => {
    const ph = await world(), d = new Destruction(ph, new Hitboxes()), s = d.add(models.get('barn')!.def, { x: 0, y: 0, z: 0 }, yaw); ph.refresh(); const at = (x: number, z: number): V3 => s.toWorld({ x, y: 0.2, z }), c = new Character(ph, at(0, 7)); expect(go(ph, c, at(0, 0.45), 8, near(c, at(0, 0.45)))).toBe(true); expect(go(ph, c, at(-1.4, 0.45), 4, () => c.climbing)).toBe(true); expect(go(ph, c, at(-1.4, 0.45), 9, () => !c.vaulting && c.grounded)).toBe(true); expect(c.pos.y).toBeGreaterThan(3.3); expect(free(ph, c)).toBe(true); const win = at(-4.9, 0); expect(go(ph, c, win, 6, near(c, win, 0.5))).toBe(true); expect(c.pos.y).toBeGreaterThan(3.3); /* one can look out of the hatch */ const e = c.eyePos(), o = s.toWorld({ x: -40, y: 1.6, z: 0 }), l = Math.hypot(o.x - e.x, o.y - e.y, o.z - e.z); expect(ph.cast(e, { x: (o.x - e.x) / l, y: (o.y - e.y) / l, z: (o.z - e.z) / l }, 30, 1, c.body)?.dist ?? 99).toBeGreaterThan(20);
    expect(go(ph, c, at(-2.6, 0.45), 6, near(c, at(-2.6, 0.45)))).toBe(true); expect(go(ph, c, at(-1.2, 0.45), 4, () => c.climbing)).toBe(true); expect(go(ph, c, at(0, 0.45), 9, () => !c.climbing && c.grounded, -1)).toBe(true); expect(c.pos.y).toBeLessThan(0.4); expect(free(ph, c)).toBe(true);
  });
  test('Space lets go, and so does a ladder that is shot away', async () => {
    const { ph, d, s } = await put('vesitorni'), c = new Character(ph, { x: -0.6, y: 0.2, z: -0.6 }), up = () => { c.teleport({ x: -0.6, y: 0.2, z: -0.6 }); expect(go(ph, c, { x: -1.5, z: -1.5 }, 4, () => c.climbing)).toBe(true); go(ph, c, { x: -1.5, z: -1.5 }, 1.4, () => false); expect(c.pos.y).toBeGreaterThan(1.5); }; up(); c.step(DT, { ...idle, jump: true, grab: true }); expect(c.climbing).toBe(false); for (let i = 0; i < 90; i++) { c.step(DT, { ...idle, grab: true }); ph.fixed(DT); } expect(c.pos.y).toBeLessThan(0.4); up(); (d as unknown as { set(p: unknown, s: string): void }).set(s.pieces.find((p) => p.def.id === 'ladder'), 'gone'); expect(ph.ladders.length).toBe(0); c.step(DT, { ...idle, grab: true, climb: 1 }); expect(c.climbing).toBe(false);
  });
  test('bots never take hold, and nobody does by walking past', async () => { const { ph } = await put('vesitorni'), c = new Character(ph, { x: 0, y: 0.2, z: 0.5 }); for (let i = 0; i < 200; i++) { c.step(DT, { ...idle, x: -0.6, z: -0.6 }); ph.fixed(DT); } expect(c.climbing).toBe(false); c.teleport({ x: -1.6, y: 0.2, z: -0.2 }); for (let i = 0; i < 90; i++) { c.step(DT, { ...idle, x: 0.6, z: -0.6, grab: true, climb: 1 }); ph.fixed(DT); expect(c.climbing).toBe(false); } });
  test('the ladder behind the farmhouse leads onto the roof, and back', async () => {
    const { ph, d } = await put('talo'); d.add(greenModels.get('tikkaat')!.def, { x: -2.6, y: 0, z: -4.19 }, Math.PI); ph.refresh(); const c = new Character(ph, { x: -2.6, y: 0.2, z: -8 }); expect(go(ph, c, { x: -2.6, z: 0 }, 6, () => c.climbing)).toBe(true); expect(go(ph, c, { x: -2.6, z: 0 }, 9, () => !c.vaulting && c.grounded)).toBe(true); expect(c.pos.y).toBeGreaterThan(3.4); expect(free(ph, c)).toBe(true);
    for (const p of [{ x: -3.9, z: -1 }, { x: -3.6, z: -3.2 }]) expect(go(ph, c, p, 6, near(c, p))).toBe(true); expect(go(ph, c, { x: -2.6, z: -5 }, 8, () => c.climbing)).toBe(true); expect(go(ph, c, { x: -2.6, z: -8 }, 8, () => !c.climbing && c.grounded, -1)).toBe(true); expect(c.pos.y).toBeLessThan(0.6); expect(c.takeLanding()).toBeLessThan(3);
  });
  test('an ammunition box fills the pouches, and only what was missing', () => { for (const n of ['fi', 'su'] as const) for (const c of ['rifle', 'mg', 'at', 'smg', 'sniper']) { const k = new Arsenal(n, c), full = () => k.items.map((i) => (i.kind === 'gun' ? i.w.reserve : i.w.count)), was = full(); expect(k.refill()).toBe(false); for (const i of k.items) if (i.kind === 'gun') i.w.reserve = 0; else i.w.count = 0; expect(k.refill()).toBe(true); expect(full()).toEqual(was); } });
  test('every ladder in the models is one', () => { for (const m of [greenModels, models]) for (const [n, q] of m) for (const p of new Structure(q.def, { x: 0, y: 0, z: 0 }).pieces) if (p.def.id.endsWith('ladder')) expect(p.def.boxes.length, n).toBe(1); expect(NEW.length).toBeGreaterThan(5); });
});
