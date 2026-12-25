import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction, type Structure } from '../src/physics/Destruction';
import { Timber } from '../src/physics/Timber';
import { EDGE, honkajarvi, type MapData } from '../src/maps/honkajarvi';
import { trunkRadius } from '../src/render/Forest';
import { models, foot } from './models';
import { raiseMound } from '../src/render/Mounds';
/** The whole map with everything solid on it, without graphics. Rocks are simplified to boxes. */
export async function mapWorld(trees = true) {
  const m = honkajarvi(), hf = m.land.field(), ph = await Physics.create(); ph.addTerrain(hf); ph.addEdge(...EDGE); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: { s: Structure; n: string; x: number; z: number; yaw: number; y: number }[] = [];
  if (trees) new Timber(ph, m.trees.map((t) => ({ x: t.x, y: t.y, z: t.z, r: trunkRadius(t.kind) * t.scale, h: 12 * t.scale })), d, boxes);
  for (const t of m.things.items) placed.push({ s: d.add(models.get(t.n)!.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: t.n, x: t.x, z: t.z, yaw: t.yaw, y: t.y }); for (const p of placed) raiseMound(p.n, p.s, ph, 'snow');
  for (const s of m.things.stones) { const k = s.n === 'rockC' ? 1.3 : s.n === 'rockA' ? 0.75 : s.n === 'rockB' ? 0.5 : 0; if (k) ph.addBox({ x: s.x, y: hf.height(s.x, s.z), z: s.z }, { x: k * s.s, y: k * s.s * 0.7, z: k * s.s }, { material: 'rock', tag: 'piece', rot: { x: 0, y: Math.sin(s.r / 2), z: 0, w: Math.cos(s.r / 2) } }); }
  for (const b of m.banks) ph.addGround(b.at, b.pos, b.index); ph.refresh(); return { m, hf, ph, d, placed };
}
/** Corners of an item on the ground, smaller by m. */
export function corners(t: { n: string; x: number; z: number; yaw: number }, m = 0, low = 1e9, from = models): [number, number][] { const f = foot(t.n, low, from), c = Math.cos(t.yaw), s = Math.sin(t.yaw); return ([[f.x0 + m, f.z0 + m], [f.x1 - m, f.z0 + m], [f.x1 - m, f.z1 - m], [f.x0 + m, f.z1 - m]] as const).map(([u, v]) => [t.x + u * c + v * s, t.z - u * s + v * c]); }
export function overlap(a: [number, number][], b: [number, number][]) { for (const p of [a, b]) for (let i = 0; i < 4; i++) { const [x0, z0] = p[i], [x1, z1] = p[(i + 1) % 4], nx = z1 - z0, nz = x0 - x1, r = (q: [number, number][]) => { const v = q.map(([x, z]) => x * nx + z * nz); return [Math.min(...v), Math.max(...v)]; }, [a0, a1] = r(a), [b0, b1] = r(b); if (a1 <= b0 || b1 <= a0) return false; } return true; }
export type { MapData };
