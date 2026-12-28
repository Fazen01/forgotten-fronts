import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { level, telakka } from '../src/maps/telakka';
import { dockyard } from '../src/testrange/telakka';
import { base, greenModels, type Placed } from './greenmap';
/** The whole map with everything solid on it, without graphics. */
export async function telakkaWorld() {
  const m = telakka(), hf = m.land.field(), ph = await Physics.create(); hf.summer = hf.swim = true; const n = hf.n; hf.water = new Float32Array(n * n); for (let i = 0; i < n * n; i++) hf.water[i] = level((i % n) - hf.size / 2, Math.floor(i / n) - hf.size / 2); ph.addTerrain(hf); ph.addEdge(...dockyard.edge!); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [], wild = dockyard.plants?.(hf) ?? [];
  for (const t of m.things.items) { const q = greenModels.get(base(t.n)); if (!q) throw new Error('no model ' + t.n); placed.push({ s: d.add(q.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); }
  for (const s of m.things.stones) { const k = s.n === 'rockC' ? 1.3 : s.n === 'rockA' ? 0.75 : s.n === 'rockB' ? 0.5 : 0; if (k) ph.addBox({ x: s.x, y: hf.height(s.x, s.z), z: s.z }, { x: k * s.s, y: k * s.s * 0.7, z: k * s.s }, { material: 'rock', tag: 'piece', rot: { x: 0, y: Math.sin(s.r / 2), z: 0, w: Math.cos(s.r / 2) } }); }
  ph.refresh(); return { m, hf, ph, d, placed, boxes, wild };
}
