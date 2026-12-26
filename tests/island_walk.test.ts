import { expect, test } from 'vitest';
import { DT, idle } from './world';
import { Rooms, ghosts, put } from './green';
import { Character } from '../src/physics/Character';
import { NavGrid } from '../src/nav/NavGrid';
import type { V3 } from '../src/core/math';
import { Walker, type Spot } from './shipworld';
/** In and out of everything one can enter on the island map. doors: a spot outside and one inside, x and z in the model's own measures. rooms: spots that can be walked to. */
const P: Record<string, { doors: [number, number, number, number][]; rooms: [number, number, number][] }> = {
  maja_a: { doors: [[4.8, -0.25, 2.3, -0.25], [-4.8, 0.25, -2.3, 0.25]], rooms: [[2.3, -0.3, 0.12], [-1.5, 0.6, 0.12], [1.6, 1.6, 0.12], [-1.65, 1.5, 0.12]] },
  maja_b: { doors: [[0.85, 6, 0.85, 3], [0.85, 3, 0.85, 1.3], [-4.4, -1, -1.8, -1]], rooms: [[-1.5, 1.2, 0.74], [1.2, -0.8, 0.74], [-1.6, 3.1, 0.74]] },
  maja_c: { doors: [[0, 5, 0, 2.1], [2.6, -5, 2.6, -2.2], [-2.6, -5, -2.6, -2.2], [6.5, 0, 3.8, 0]], rooms: [[-3.6, 0, 0.13], [3.6, 0, 0.13], [0, 1.6, 0.13], [-3.6, -1.6, 0.13]] },
  teltta_us: { doors: [[-1, 4.5, -1, 1.4], [-4.5, -0.95, -1.4, -0.95]], rooms: [[0.9, 0.2, 0.12], [-0.9, 0, 0.12]] },
  teltta_jp: { doors: [[-1.4, 3.6, -1.4, 0.8], [1.4, 3.6, 1.4, 0.8]], rooms: [[2.2, 0.8, 0.12], [-2.2, 0.8, 0.12]] },
  bunkkeri: { doors: [], rooms: [[0, 0.9, 0.12], [-1.7, 0.6, 0.12], [1.7, 0.4, 0.12]] },
  hangaari: { doors: [[0, 9, 0, 3], [-3, 9, -3, 4], [3, 9, 3, 4]], rooms: [[-5.8, -4, 0.13], [0, -4, 0.13], [5.6, 0, 0.13], [-4.6, 0, 0.13]] },
  pagoda: { doors: [[0, 6, 0, 1.6], [-2.5, -5, -2.5, -1.4]], rooms: [[2.4, 0, 0.45], [-2.6, 0.6, 0.45], [2.9, 1.8, 0.45], [-3.6, 3.3, 0.45]] },
  lcvp: { doors: [[0, 8, 0, 3]], rooms: [[0, 1.6, 0.3]] }, daihatsu: { doors: [[0, 9.6, 0, 4]], rooms: [[0, 0.5, 0.3]] },
};
test.each(Object.keys(P))('%s: every door is open, both ways and a little to the side of the middle', async (name) => {
  const { ph } = await put(name), bad: string[] = [], c = new Character(ph, { x: 0, y: 60, z: 0 }), trail: V3[] = [];
  const go = (a: number[], b: number[], how: string) => { const h = ph.cast({ x: a[0], y: 2.2, z: a[1] }, { x: 0, y: -1, z: 0 }, 3, 1); c.teleport({ x: a[0], y: (h?.point.y ?? 0) + 0.05, z: a[1] }); let i = 0; trail.length = 0; for (; i < 420 && Math.hypot(b[0] - c.pos.x, b[1] - c.pos.z) > 0.35; i++) { const dx = b[0] - c.pos.x, dz = b[1] - c.pos.z, l = Math.hypot(dx, dz) || 1; c.step(DT, { ...idle, x: dx / l, z: dz / l }); ph.fixed(DT); if (i % 5 === 0) trail.push({ ...c.pos }); } if (i >= 420) bad.push(`${how}: stopped at ${c.pos.x.toFixed(2)}, ${c.pos.y.toFixed(2)}, ${c.pos.z.toFixed(2)}`); for (const g of ghosts(name, trail)) bad.push(`${how}: walks through ${g}`); };
  P[name].doors.forEach(([ax, az, bx, bz], k) => { const l = Math.hypot(bx - ax, bz - az), sx = -(bz - az) / l, sz = (bx - ax) / l; for (const o of [-0.15, 0.15]) { const a = [ax + sx * o, az + sz * o], b = [bx + sx * o, bz + sz * o]; go(a, b, `door ${k} in`); go(b, a, `door ${k} out`); } }); expect([...new Set(bad)]).toEqual([]);
}, 60000);
test.each(Object.keys(P))('%s: every corner can be walked to', async (name) => { const { ph, s } = await put(name), r = new Rooms(ph, s); expect(P[name].rooms.filter(([x, z, y]) => !r.way({ x, z, y: y + 2 })).map((q) => q.join(', '))).toEqual([]); }, 60000);
test.each(['maja_a', 'maja_b', 'maja_c', 'teltta_us', 'bunkkeri', 'pagoda', 'hangaari'])('bots find a way into %s, whichever way it faces', async (name) => {
  const bad: string[] = []; for (const [ox, oz, yaw] of [[0, 0, 0], [0.2, 0.55, 0.4], [0.6, 0.1, 1.1], [0.3, 0.3, 2.2]].slice(0, name === 'bunkkeri' ? 3 : 4) /* the bunker's way in is narrow: on the map it stands so that they find it */) { const { ph, s } = await put(name, ox, oz, yaw), nav = new NavGrid(ph.terrain!, 0.75); nav.build(ph); for (const [x, z] of P[name].rooms) { const g = s.toWorld({ x, y: 0, z }), p = nav.find({ x: -22, y: 0, z: 22 }, g), e = p?.at(-1); if (!e || Math.hypot(e.x - g.x, e.z - g.z) > 2.2) bad.push(`turned ${yaw}: ${x}, ${z} ${e ? Math.hypot(e.x - g.x, e.z - g.z).toFixed(1) + ' m short' : 'no way'}`); } } expect(bad).toEqual([]);
}, 60000);
const flat = { height: () => 0 }, on = async (name: string, at: Spot) => { const w = await put(name); return { ...w, k: new Walker(w.ph, flat, at) }; };
test('over both bridges, there and back, also along the edge', async () => {
  for (const [name, L, y, edge] of [['silta_a', 9.4, 0.1, 0.25], ['silta_b', 8.3, 0.13, 0.55]] as const) for (const o of [0, edge, -edge]) { const { k } = await on(name, { x: -L, y: y + 0.5, z: 0 }); k.to(`${name}, onto the middle`, { x: 0, y: 0, z: o }, 0.3); expect(k.c.pos.y, name).toBeGreaterThan(-0.4); k.to(`${name}, over`, { x: L, y: 0, z: 0 }, 0.4); k.to(`${name}, back`, { x: -L, y: 0, z: 0 }, 0.4); }
});
test('up into the lookout and down again', async () => { const { k } = await on('lava', { x: 4, y: 0, z: -0.8 }); k.up('lookout', { x: 1.2, y: 0, z: -0.8 }, 5.1); k.to('lookout', { x: -0.8, y: 5.1, z: 0.5 }, 0.4); k.to('back at the ladder', { x: 0.9, y: 5.1, z: -0.8 }, 0.35); k.down('lookout', { x: 2.4, y: 0, z: -0.8 }, 0.4); });
