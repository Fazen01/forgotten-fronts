// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync } from 'node:fs';
import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { Timber } from '../src/physics/Timber';
import { marmo } from '../src/maps/marmo';
import { unpack } from '../src/maps/claypack';
import { solids } from '../src/render/Jungle';
import { marble } from '../src/testrange/marmo';
import { base, greenModels, type Placed } from './greenmap';
const file = readFileSync(`public/assets/models/${marble.flora}.ffm`) as Uint8Array, long = new DataView(file.buffer, file.byteOffset).getUint32(4, true);
export const HEADS = new Map((JSON.parse(new TextDecoder().decode(file.subarray(8, 8 + long))) as { n: string; h: number; r: number; feet: number[][] }[]).map((h) => [h.n, h]));
/** Boxes in place of things that are not built yet: middle, half size. */
const CRUDE: Record<string, number[][]> = { blocco_a: [[0, 0.75, 0, 1.45, 0.75, 0.8]], blocco_b: [[0, 1.35, 0, 1.5, 1.35, 1.0]], blocco_c: [[0, 1.15, 0, 2.1, 1.15, 1.1]], viadotto: [[0, -0.6, 0, 2.2, 0.6, 28.6], ...[-22.4, -11.2, 0, 11.2, 22.4].map((z) => [0, -5, z, 2.1, 4.5, 1.1]), ...[-2.05, 2.05].flatMap((x) => [-24, -12.4, -1, 10.5, 22.5].map((z) => [x, 0.45, z, 0.16, 0.45, 4.6]))] };
/** The whole map with everything solid on it, without graphics. */
export async function marmoWorld(trees = true) {
  const m = marmo(), hf = m.land.field(), ph = await Physics.create(); hf.summer = true; hf.water = m.land.tide; ph.addTerrain(hf); ph.addEdge(...marble.edge!); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [], wild = marble.plants!(hf);
  for (const c of marble.clay!) { const b = readFileSync(`public/assets/models/clay_${c}.ffm`) as unknown as Uint8Array; for (const l of unpack(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer).lumps) ph.addMesh(l.pos.slice(), l.idx.slice(), { x: 0, y: 0, z: 0 }, { material: 'stone', tag: 'piece' }); }
  const tall = wild.filter((t) => HEADS.get(t.kind)!.r > 0), timber = trees ? new Timber(ph, tall.map((t) => ({ x: t.x, y: t.y, z: t.z, r: HEADS.get(t.kind)!.r * t.scale, h: HEADS.get(t.kind)!.h * t.scale })), d, boxes) : null;
  for (const t of wild) { const k = HEADS.get(t.kind)!; if (!k.r) for (const h of solids(k.feet, t)) ph.addHull(h, t, { material: 'log', tag: 'piece' }); }
  for (const t of m.things.items) { const q = greenModels.get(base(t.n)), c = CRUDE[t.n]; if (!q) { if (!c) throw new Error('no model ' + t.n); const co = Math.cos(t.yaw), si = Math.sin(t.yaw); for (const [x, y, z, a, b, k] of c) ph.addBox({ x: t.x + x * co + z * si, y: t.y + y, z: t.z - x * si + z * co }, { x: a, y: b, z: k }, { material: 'stone', tag: 'piece', rot: { x: 0, y: Math.sin(t.yaw / 2), z: 0, w: Math.cos(t.yaw / 2) } }); continue; } placed.push({ s: d.add(q.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); }
  ph.refresh(); return { m, hf, ph, d, placed, boxes, wild, timber };
}
