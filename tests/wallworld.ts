// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync } from 'node:fs';
import { Timber } from '../src/physics/Timber';
import { plants } from '../src/maps/greatwallwoods';
import { solids as trunk } from '../src/render/Jungle';
import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { EDGE, greatwall } from '../src/maps/greatwall';
import { solids } from '../src/maps/rampart';
import { base, greenModels, type Placed } from './greenmap';
const file = readFileSync('public/assets/models/hills.ffm') as Uint8Array & { readUInt32LE(o: number): number }, long = file.readUInt32LE(4);
/** What the file of the plants says about each: height, thickness of the trunk, solid parts. */
export const HEADS = new Map((JSON.parse(new TextDecoder().decode(file.subarray(8, 8 + long))) as { n: string; h: number; r: number; feet: number[][] }[]).map((h) => [h.n, h]));
/** The pass with everything solid on it, without graphics. */
export async function wallWorld() {
  const m = greatwall(), hf = m.land.field(), ph = await Physics.create(); hf.summer = true; ph.addTerrain(hf); ph.addEdge(...EDGE); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [];
  for (const s of solids()) ph.addHull(s.p, { x: 0, y: 0, z: 0 }, { material: 'stone', tag: 'piece' });
  for (const t of m.things.items) { const q = greenModels.get(base(t.n)); if (!q) throw new Error('no model ' + t.n); placed.push({ s: d.add(q.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); }
  const wild = plants(hf), tall = wild.filter((t) => HEADS.get(t.kind)!.r > 0), timber = new Timber(ph, tall.map((t) => ({ x: t.x, y: t.y, z: t.z, r: HEADS.get(t.kind)!.r * t.scale, h: HEADS.get(t.kind)!.h * t.scale })), d, boxes);
  for (const t of wild) { const k = HEADS.get(t.kind)!; if (!k.r) for (const h of trunk(k.feet, t)) ph.addHull(h, t, { material: 'log', tag: 'piece' }); }
  for (const s of m.things.stones) { const k = s.n === 'rockC' ? 1.3 : s.n === 'rockA' ? 0.75 : 0.5; ph.addBox({ x: s.x, y: hf.height(s.x, s.z), z: s.z }, { x: k * s.s, y: k * s.s * 0.7, z: k * s.s }, { material: 'rock', tag: 'rock' }); }
  ph.refresh(); return { m, hf, ph, d, placed, boxes, wild, timber };
}
