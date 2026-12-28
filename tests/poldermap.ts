import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { Timber } from '../src/physics/Timber';
import { EDGE, holland } from '../src/maps/holland';
import { plants } from '../src/maps/hollandwoods';
import { solids } from '../src/render/Jungle';
// @ts-expect-error node
import { readFileSync } from 'node:fs';
import { base, greenModels, type Placed } from './greenmap';
const file = readFileSync('public/assets/models/polder.ffm') as Uint8Array, long = new DataView(file.buffer, file.byteOffset).getUint32(4, true);
export const HEADS = new Map((JSON.parse(new TextDecoder().decode(file.subarray(8, 8 + long))) as { n: string; h: number; r: number; feet: number[][] }[]).map((h) => [h.n, h]));
/** The flower fields with everything solid on them, without graphics. */
export async function polderWorld(trees = true) {
  const m = holland(), hf = m.land.field(), ph = await Physics.create(); hf.summer = true; hf.polder = true; hf.water = m.land.tide; ph.addTerrain(hf); ph.addEdge(...EDGE); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [], wild = plants(hf);
  const tall = wild.filter((t) => HEADS.get(t.kind)!.r > 0), timber = trees ? new Timber(ph, tall.map((t) => ({ x: t.x, y: t.y, z: t.z, r: HEADS.get(t.kind)!.r * t.scale, h: HEADS.get(t.kind)!.h * t.scale })), d, boxes) : null;
  for (const t of wild) { const k = HEADS.get(t.kind)!; if (!k.r) for (const h of solids(k.feet, t)) ph.addHull(h, t, { material: t.kind.startsWith('hedge') ? 'hedge' : 'log', tag: 'piece' }); }
  for (const t of m.things.items) { const q = greenModels.get(base(t.n)); if (!q) throw new Error('no model ' + t.n); placed.push({ s: d.add(q.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); }
  ph.refresh(); return { m, hf, ph, d, placed, boxes, wild, timber };
}
/** Earth under the yard behind the town wall, beside the passage: hollow in the model, but nobody gets in. */
export const shut = (x: number, y: number, z: number) => x > 66 && x < 69.5 && y < 3.7 && Math.abs(z - 36.5) > 1.4 && z > 29.2 && z < 40.6;
