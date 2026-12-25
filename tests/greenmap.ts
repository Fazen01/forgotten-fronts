import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction, type Structure } from '../src/physics/Destruction';
import { Timber } from '../src/physics/Timber';
import { burnDown } from '../src/physics/Ruin';
import { EDGE, HULKS, ruiskoski, type SummerMap } from '../src/maps/ruiskoski';
import { trunkRadius } from '../src/render/Forest';
import { raiseMound } from '../src/render/Mounds';
import { greenModels, models } from './models';
export const base = (n: string) => n.split('@')[0];
export interface Placed { s: Structure; n: string; x: number; z: number; yaw: number; y: number }
/** The whole summer map with everything solid on it, without graphics. Rocks and wrecked tanks are simplified to boxes. */
export async function greenWorld(trees = true) {
  const m: SummerMap = ruiskoski(), hf = m.land.field(), ph = await Physics.create(); hf.summer = true; hf.water = m.land.tide; ph.addTerrain(hf); ph.addEdge(...EDGE); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [];
  if (trees) new Timber(ph, m.trees.map((t) => ({ x: t.x, y: t.y, z: t.z, r: trunkRadius(t.kind) * t.scale, h: 12 * t.scale })), d, boxes);
  for (const t of m.things.items) placed.push({ s: d.add(greenModels.get(base(t.n))!.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); for (const b of m.burnt) { const y = hf.height(b.x, b.z) - 0.03, s = d.add(greenModels.get(b.n)!.def, { x: b.x, y, z: b.z }, b.yaw); burnDown(d, s, b.gone, b.seed); placed.push({ s, n: b.n, x: b.x, z: b.z, yaw: b.yaw, y }); } for (const p of placed) raiseMound(p.n, p.s, ph, 'dirt');
  for (const s of m.things.stones) { const k = s.n === 'rockC' ? 1.3 : s.n === 'rockA' ? 0.75 : s.n === 'rockB' ? 0.5 : 0; if (k) ph.addBox({ x: s.x, y: hf.height(s.x, s.z), z: s.z }, { x: k * s.s, y: k * s.s * 0.7, z: k * s.s }, { material: 'rock', tag: 'piece', rot: { x: 0, y: Math.sin(s.r / 2), z: 0, w: Math.cos(s.r / 2) } }); }
  for (const h of HULKS) ph.addBox({ x: h.x, y: hf.height(h.x, h.z) + 1.1, z: h.z }, { x: 1.45, y: 1.1, z: 3 }, { material: 'armor', tag: 'piece', rot: { x: 0, y: Math.sin(h.yaw / 2), z: 0, w: Math.cos(h.yaw / 2) } });
  for (const b of m.banks) ph.addGround(b.at, b.pos, b.index); ph.refresh(); return { m, hf, ph, d, placed, boxes };
}
export { greenModels, models };
