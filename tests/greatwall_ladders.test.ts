import { expect, test } from 'vitest';
import { wallWorld } from './wallworld';
import { Character } from '../src/physics/Character';
import { FACE, LADDERS, beyond, way } from '../src/maps/greatwall';
const DT = 1 / 60;
test('the storm ladders lead onto the Wall, and from there one gets on', async () => {
  const { ph, hf } = await wallWorld(), bad: string[] = [];
  const men = LADDERS.flatMap(([s, side, n, far]) => [1, -1].map((q) => { const f = beyond(s, side * (FACE + far + 1.6)), w = beyond(s, 0), x = f.x * q, z = f.z * q, dx = w.x * q - x, dz = w.z * q - z, l = Math.hypot(dx, dz); return { n: `${n} ${s} ${side} ${q}`, s, q, c: new Character(ph, { x, y: hf.height(x, z) + 0.05, z }, {}), dx: dx / l, dz: dz / l, t: 0, up: -1 }; })); ph.refresh();
  for (let i = 0; i < 60 * 16 && men.some((m) => m.up < 0); i++) { for (const m of men) { if (m.up >= 0) continue; m.t += DT; m.c.step(DT, { x: m.dx, z: m.dz, sprint: false, jump: false, stance: 'stand', grab: true, climb: 1 }); const p = m.c.pos, w = beyond(m.s, 0); if (m.c.grounded && !m.c.climbing && Math.hypot(p.x - w.x * m.q, p.z - w.z * m.q) < 1.6 && Math.abs(p.y - way(m.s)) < 0.6) m.up = m.t; } ph.fixed(DT); }
  for (const m of men) if (m.up < 0) bad.push(`${m.n}: still at ${m.c.pos.x.toFixed(1)}, ${m.c.pos.y.toFixed(1)}, ${m.c.pos.z.toFixed(1)}, the Wall is at ${way(m.s).toFixed(1)}`); console.log(men.map((m) => m.up.toFixed(1)).join(' ')); expect(bad).toEqual([]);
}, 60000);
