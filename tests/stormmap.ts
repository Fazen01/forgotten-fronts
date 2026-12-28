import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { Timber } from '../src/physics/Timber';
import { EDGE, kholm } from '../src/maps/kholm';
import { EDGE as BIG_EDGE, bigkholm } from '../src/maps/bigkholm';
import { trunkRadius } from '../src/render/Forest';
import { raiseMound } from '../src/render/Mounds';
import { greenModels, models } from './models';
import { base, type Placed } from './greenmap';
/** Boxes in place of things that are not built yet: middle, half size, lean. */
export const CRUDE: Record<string, number[][]> = {
  zabor: [[0, 0.95, 0, 1.5, 0.95, 0.05]], lumimuuri: [[0, 0.85, 0, 1.6, 0.85, 0.4]], lumimuuri_b: [[0, 0.5, 0, 1.6, 0.55, 0.4]],
  proomu: [[-3, 0.8, -2.4, 5.5, 0.8, 0.12], [-3, 0.8, 2.4, 5.5, 0.8, 0.12], [5.6, 0.8, -2.2, 1.6, 0.8, 0.12], [5.6, 0.8, 2.2, 1.6, 0.8, 0.12], [-8.4, 0.9, -1.6, 0.12, 0.9, 0.7]],
  junkers_a: [[0, 1.1, -0.95, 4.5, 1.1, 0.06], [-2.6, 1.1, 0.95, 1.9, 1.1, 0.06], [2.6, 1.1, 0.95, 1.9, 1.1, 0.06], [-1, 0.7, -6.4, 1.7, 0.45, 5.2], [-1, 0.7, 5.6, 1.7, 0.45, 3.6], [-5, 0.8, 0, 0.5, 0.8, 0.9]],
  junkers_b: [[0, 0.9, -0.85, 3.6, 0.9, 0.06], [0.8, 0.9, 0.85, 2.8, 0.9, 0.06], [4.4, 0.7, 0, 0.8, 0.5, 3.4], [4.6, 1.9, 0, 0.7, 1.2, 0.1]],
  silta: [[0, 4.6, -8.6, 2.6, 0.12, 4.0], [0, 2.35, 0.2, 2.6, 0.12, 5.3, 0.46], [-1.8, 2.2, -5.4, 0.25, 2.3, 0.25], [1.8, 2.2, -5.4, 0.25, 2.3, 0.25], [-2.5, 5.2, -8.6, 0.06, 0.5, 4.0], [2.5, 5.2, -8.6, 0.06, 0.5, 4.0]],
  liitokone: [[0, 1.2, -1.15, 5, 1.1, 0.06], [-1.6, 1.2, 1.15, 3.4, 1.1, 0.06], [0, 2.6, 0, 1.2, 0.12, 9], [5.2, 1.0, 0, 0.3, 0.9, 1.1]],
};
/** The storm map with everything solid on it, without graphics. */
export async function stormWorld(trees = true, big = false) {
  const m = big ? bigkholm() : kholm(), hf = m.land.field(), ph = await Physics.create(); ph.addTerrain(hf); if (big) ph.addEdge(...BIG_EDGE); else ph.addEdge(...EDGE); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [];
  if (trees) new Timber(ph, m.trees.map((t) => ({ x: t.x, y: t.y, z: t.z, r: trunkRadius(t.kind) * t.scale, h: 12 * t.scale })), d, boxes);
  for (const t of m.things.items) { const q = models.get(base(t.n)) ?? greenModels.get(base(t.n)); if (!q) { const c = CRUDE[t.n]; if (!c) throw new Error('no model ' + t.n); for (const [x, y, z, a, b, k, lean = 0] of c) { const co = Math.cos(t.yaw), si = Math.sin(t.yaw), h = t.yaw / 2, g = lean / 2; ph.addBox({ x: t.x + x * co + z * si, y: t.y + y, z: t.z - x * si + z * co }, { x: a, y: b, z: k }, { material: 'wood', tag: 'piece', rot: { x: Math.cos(h) * Math.sin(g), y: Math.sin(h) * Math.cos(g), z: -Math.sin(h) * Math.sin(g), w: Math.cos(h) * Math.cos(g) } }); } continue; } placed.push({ s: d.add(q.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); } for (const p of placed) raiseMound(p.n, p.s, ph, 'snow');
  for (const s of m.things.stones) { const k = s.n === 'rockC' ? 1.3 : s.n === 'rockA' ? 0.75 : s.n === 'rockB' ? 0.5 : 0; if (k) ph.addBox({ x: s.x, y: hf.height(s.x, s.z), z: s.z }, { x: k * s.s, y: k * s.s * 0.7, z: k * s.s }, { material: 'rock', tag: 'piece', rot: { x: 0, y: Math.sin(s.r / 2), z: 0, w: Math.cos(s.r / 2) } }); }
  for (const b of m.banks) ph.addGround(b.at, b.pos, b.index); ph.refresh(); return { m, hf, ph, d, placed, boxes };
}
