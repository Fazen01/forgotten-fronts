// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync } from 'node:fs';
import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { Timber } from '../src/physics/Timber';
import { provence } from '../src/maps/provence';
import { unpack } from '../src/maps/claypack';
import { solids } from '../src/render/Jungle';
import { redGorge } from '../src/testrange/provence';
import { base, greenModels, type Placed } from './greenmap';
const file = readFileSync(`public/assets/models/${redGorge.flora}.ffm`) as Uint8Array, long = new DataView(file.buffer, file.byteOffset).getUint32(4, true);
export const HEADS = new Map((JSON.parse(new TextDecoder().decode(file.subarray(8, 8 + long))) as { n: string; h: number; r: number; feet: number[][] }[]).map((h) => [h.n, h]));
/** Boxes in place of things that are not built yet: middle, half size. */
const CRUDE: Record<string, number[][]> = {};
/** The whole map with everything solid on it, without graphics. */
export async function provenceWorld(trees = true) {
  const m = provence(), hf = m.land.field(), ph = await Physics.create(); hf.summer = true; hf.water = m.land.tide; ph.addTerrain(hf); ph.addEdge(...redGorge.edge!); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [], wild = redGorge.plants!(hf);
  for (const c of redGorge.clay!) { const b = readFileSync(`public/assets/models/clay_${c}.ffm`) as unknown as Uint8Array; for (const l of unpack(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer).lumps) ph.addMesh(l.pos.slice(), l.idx.slice(), { x: 0, y: 0, z: 0 }, { material: 'stone', tag: 'piece' }); }
  const tall = wild.filter((t) => HEADS.get(t.kind)!.r > 0), timber = trees ? new Timber(ph, tall.map((t) => ({ x: t.x, y: t.y, z: t.z, r: HEADS.get(t.kind)!.r * t.scale, h: HEADS.get(t.kind)!.h * t.scale })), d, boxes) : null;
  for (const t of wild) { const k = HEADS.get(t.kind)!; if (!k.r) for (const h of solids(k.feet, t)) ph.addHull(h, t, { material: 'log', tag: 'piece' }); }
  for (const t of m.things.items) { const q = greenModels.get(base(t.n)), c = CRUDE[t.n]; if (!q) { if (!c) throw new Error('no model ' + t.n); const co = Math.cos(t.yaw), si = Math.sin(t.yaw); for (const [x, y, z, a, b, k] of c) ph.addBox({ x: t.x + x * co + z * si, y: t.y + y, z: t.z - x * si + z * co }, { x: a, y: b, z: k }, { material: 'stone', tag: 'piece', rot: { x: 0, y: Math.sin(t.yaw / 2), z: 0, w: Math.cos(t.yaw / 2) } }); continue; } placed.push({ s: d.add(q.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); }
  ph.refresh(); return { m, hf, ph, d, placed, boxes, wild, timber };
}
