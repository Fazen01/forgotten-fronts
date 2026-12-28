import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { level, telakka } from '../src/maps/telakka';
import { dockyard } from '../src/testrange/telakka';
import { base, greenModels, type Placed } from './greenmap';
/** Boxes in place of things that are not built yet: middle, half size. */
const CRUDE: Record<string, number[][]> = {};
/** The whole map with everything solid on it, without graphics. */
export async function telakkaWorld() {
  const m = telakka(), hf = m.land.field(), ph = await Physics.create(); hf.summer = hf.sea = true; const n = hf.n; hf.water = new Float32Array(n * n); for (let i = 0; i < n * n; i++) hf.water[i] = level((i % n) - hf.size / 2, Math.floor(i / n) - hf.size / 2); ph.addTerrain(hf); ph.addEdge(...dockyard.edge!); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [], wild = dockyard.plants?.(hf) ?? [];
  for (const t of m.things.items) { const q = greenModels.get(base(t.n)), c = CRUDE[t.n]; if (!q) { if (!c) throw new Error('no model ' + t.n); const co = Math.cos(t.yaw), si = Math.sin(t.yaw); for (const [x, y, z, a, b, k] of c) ph.addBox({ x: t.x + x * co + z * si, y: t.y + y, z: t.z - x * si + z * co }, { x: a, y: b, z: k }, { material: 'stone', tag: 'piece', rot: { x: 0, y: Math.sin(t.yaw / 2), z: 0, w: Math.cos(t.yaw / 2) } }); continue; } placed.push({ s: d.add(q.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); }
  ph.refresh(); return { m, hf, ph, d, placed, boxes, wild };
}
