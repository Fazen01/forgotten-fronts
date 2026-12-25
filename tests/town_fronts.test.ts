import { expect, test } from 'vitest';
import { isLamp } from '../src/physics/Destruction';
import { AMMO, Ballistics } from '../src/physics/Ballistics';
import { THROWABLE } from '../src/physics/Explosions';
import { Hitboxes } from '../src/physics/Hitboxes';
import { YIELD } from '../src/physics/Chunks';
import { markOf } from '../src/render/Marks';
import { DT } from './world';
import { CASTLE, put, TOWN } from './green';
/** The town houses one cannot go into: they always stand, but what happens in the street leaves its marks on them. */
const PLAIN = ['talo_a', 'talo_b', 'talo_c', 'talo_d', 'talo_e', 'talo_a2', 'talo_b2', 'talo_d2', 'talo_e2', 'talo_g', 'talo_g2'];
test('bullets and blasts treat their walls as stone', () => { expect(markOf('thick')?.kind).toBe('Stone'); expect(YIELD.thick.every(([k]) => k === 'lump' || k === 'brick')).toBe(true); });
test.each(PLAIN)('%s: no way in, boards and glass break, plaster falls, the walls stand', async (name) => {
  const { ph, s, ex, run } = await put(name), walls = s.pieces.filter((p) => p.def.kind === 'wall' && p.def.id !== 'sg' /* the curved gable up on the roof may fall */), boards = s.pieces.filter((p) => p.def.kind === 'window' && p.def.material === 'wood');
  expect(walls.filter((p) => p.def.material !== 'thick').map((p) => p.def.id + ' ' + p.def.material)).toEqual([]); expect(boards.length).toBeGreaterThan(3); expect(s.pieces.some((p) => p.def.kind === 'door')).toBe(false);
  /* behind the boards there is brick, deep in the wall */ for (const b of boards) { const c = b.at, n = b.half.x < b.half.z ? { x: Math.sign(c.x), y: 0, z: 0 } : { x: 0, y: 0, z: Math.sign(c.z) }, h = ph.cast({ x: c.x - n.x * 0.12, y: c.y, z: c.z - n.z * 0.12 }, { x: -n.x, y: 0, z: -n.z }, 0.6); expect(h?.material, b.def.id).toBe('thick'); }
  const b = boards.reduce((a, q) => (q.at.y < a.at.y ? q : a)), n = b.half.x < b.half.z ? { x: Math.sign(b.at.x), z: 0 } : { x: 0, z: Math.sign(b.at.z) }, at = { x: b.at.x + n.x * 0.7, y: 0.9, z: b.at.z + n.z * 0.7 }, frag = Object.values(THROWABLE).find((t) => t.kind === 'frag')!, bag = Object.values(THROWABLE).find((t) => t.kind === 'satchel')!;
  ex.explode({ at, radius: frag.radius, damage: frag.damage, breach: frag.breach, owner: -1, kind: 'frag' }); run(0.5); expect(b.state, 'boards after a grenade right beside them').not.toBe('ok'); for (let i = 0; i < 3; i++) { ex.explode({ at, radius: bag.radius, damage: bag.damage, breach: bag.breach, owner: -1, kind: 'satchel' }); run(1); }
  expect(walls.every((p) => p.state === 'ok' || p.state === 'hurt')).toBe(true); expect(walls.some((p) => p.state === 'hurt')).toBe(true); expect(s.pieces.filter((p) => p.def.kind === 'glass').some((p) => p.state !== 'ok' || p.panes?.some((q) => q.hits > 0))).toBe(true);
}, 30000);
test.each([...TOWN, ...CASTLE])('%s: every lamp can be shot, goes out and stays hanging', async (name) => {
  const { ph, d, s } = await put(name), shots = new Ballistics(ph, new Hitboxes()); shots.events.on('impact', (e) => { const v = e.bullet.v, l = Math.hypot(v.x, v.y, v.z) || 1; d.bullet(e.hit.info?.owner, e.hit.collider.parent(), e.energy, { x: v.x / l, y: v.y / l, z: v.z / l }, e.hit.point, e.hit.collider); }); let first = 0; d.events.on('lamp', (e) => { if (e.first) first++; }); const L = s.pieces.filter((q) => isLamp(q.def)); expect(L.length).toBeGreaterThan(0);
  for (const p of L) { const c = p.world[0].c; let ok = false; for (let a = 0; a < 6.28 && !ok; a += 0.4) { const o = { x: c.x + Math.cos(a) * 0.7, y: c.y - 0.5, z: c.z + Math.sin(a) * 0.7 }; if (!ph.clear(o, c, 1)) continue; ok = true; const l = Math.hypot(c.x - o.x, c.y - o.y, c.z - o.z); shots.fire({ from: o, dir: { x: (c.x - o.x) / l, y: (c.y - 0.05 - o.y) / l, z: (c.z - o.z) / l }, ammo: AMMO.smg9, owner: -1 }); for (let i = 0; i < 4; i++) { ph.fixed(DT); shots.fixed(DT); d.fixed(DT); } } expect(ok, p.def.id).toBe(true); expect(p.out, `${p.def.id} of ${name}`).toBe(true); expect(p.state).toBe('ok'); }
  expect(first).toBe(L.length);
}, 30000);
