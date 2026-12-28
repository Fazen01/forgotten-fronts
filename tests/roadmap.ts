import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { Timber } from '../src/physics/Timber';
import { EDGE, raate } from '../src/maps/raate';
import { trunkRadius } from '../src/render/Forest';
import { raiseMound } from '../src/render/Mounds';
import { models } from './models';
import { base, type Placed } from './greenmap';
/** The road to Raate with everything solid on it, without graphics. */
export async function roadWorld(trees = true) {
  const m = raate(), hf = m.land.field(), ph = await Physics.create(); ph.addTerrain(hf); ph.addEdge(...EDGE); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [];
  if (trees) new Timber(ph, m.trees.map((t) => ({ x: t.x, y: t.y, z: t.z, r: trunkRadius(t.kind) * t.scale, h: 12 * t.scale, lies: t.lies })), d, boxes);
  for (const t of m.things.items) { const q = models.get(base(t.n)); if (!q) throw new Error('no model ' + t.n); placed.push({ s: d.add(q.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); } for (const p of placed) raiseMound(p.n, p.s, ph, 'snow');
  // the knocked-out tanks, as one block each
  for (const h of m.hulks) ph.addBox({ x: h.x, y: hf.height(h.x, h.z) + 0.8, z: h.z }, { x: 1.2, y: 0.9, z: 2.3 }, { material: 'armor', tag: 'piece', rot: { x: 0, y: Math.sin(h.yaw / 2), z: 0, w: Math.cos(h.yaw / 2) } });
  for (const s of m.things.stones) { const k = s.n === 'rockC' ? 1.3 : s.n === 'rockA' ? 0.75 : s.n === 'rockB' ? 0.5 : 0; if (k) ph.addBox({ x: s.x, y: hf.height(s.x, s.z), z: s.z }, { x: k * s.s, y: k * s.s * 0.7, z: k * s.s }, { material: 'rock', tag: 'piece', rot: { x: 0, y: Math.sin(s.r / 2), z: 0, w: Math.cos(s.r / 2) } }); }
  for (const b of m.banks) ph.addGround(b.at, b.pos, b.index); ph.refresh(); return { m, hf, ph, d, placed, boxes };
}
