// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync } from 'node:fs';
import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { Timber } from '../src/physics/Timber';
import { EDGE, huertgen, level } from '../src/maps/huertgen';
import { plants } from '../src/maps/huertgenwoods';
import { solids } from '../src/render/Jungle';
import { bigwood, level as deep } from '../src/maps/bigwood';
import { unpack } from '../src/maps/claypack';
import { bigGorge } from '../src/testrange/bigwood';
import { base, greenModels, type Placed } from './greenmap';
const file = readFileSync('public/assets/models/forest.ffm') as Uint8Array & { readUInt32LE(o: number): number }, long = file.readUInt32LE(4);
/** What the file of the forest says about every plant: height, thickness of the trunk, solid parts. */
export const HEADS = new Map((JSON.parse(new TextDecoder().decode(file.subarray(8, 8 + long))) as { n: string; h: number; r: number; feet: number[][] }[]).map((h) => [h.n, h]));
/** Boxes in place of things that are not built yet: middle, half size. */
const block = [/* back wall with the stair */ [5.6, 1.6, -4.3, 1.05, 1.6, 0.4], [-2.2, 1.6, -4.3, 4.45, 1.6, 0.4], /* side towards the hill */ [6.2, 1.6, 0, 0.4, 1.6, 4.7], /* side towards the bridge, with a door */ [-6.2, 1.6, -2.15, 0.4, 1.6, 2.55], [-6.2, 1.6, 3.75, 0.4, 1.6, 0.95], /* front: mouth in the middle, a slit on each side */ [-4.1, 0.55, 4.3, 2.5, 0.55, 0.4], [-4.1, 2.55, 4.3, 2.5, 0.65, 0.4], [4.1, 0.55, 4.3, 2.5, 0.55, 0.4], [4.1, 2.55, 4.3, 2.5, 0.65, 0.4], [-6, 1.6, 4.3, 0.6, 1.6, 0.4], [6, 1.6, 4.3, 0.6, 1.6, 0.4], [0, 3.0, 4.3, 1.7, 0.25, 0.4], /* two pillars and the roof */ [-2.4, 1.6, 0, 0.3, 1.6, 0.3], [2.4, 1.6, 0, 0.3, 1.6, 0.3], [0, 3.45, 0, 6.6, 0.25, 4.7]];
export const CRUDE: Record<string, number[][]> = { stollen: block, regelbau: block };
/** The whole gorge with everything solid on it, without graphics; or the big map of it. */
export async function gorgeWorld(trees = true, big = false) {
  const m = big ? bigwood() : huertgen(), wet = big ? deep : level, hf = m.land.field(), ph = await Physics.create(); hf.summer = true; hf.water = Float32Array.from({ length: hf.n * hf.n }, (_, i) => wet((i % hf.n) * hf.cell - hf.size / 2, Math.floor(i / hf.n) * hf.cell - hf.size / 2)); ph.addTerrain(hf); ph.addEdge(...(big ? bigGorge.edge! : EDGE)); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [], wild = big ? bigGorge.plants!(hf) : plants(hf);
  if (big) for (const c of bigGorge.clay!) { const b = readFileSync(`public/assets/models/clay_${c}.ffm`) as unknown as Uint8Array; for (const l of unpack(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer).lumps) ph.addMesh(l.pos.slice(), l.idx.slice(), { x: 0, y: 0, z: 0 }, { material: 'stone', tag: 'piece' }); }
  const tall = wild.filter((t) => HEADS.get(t.kind)!.r > 0), timber = trees ? new Timber(ph, tall.map((t) => ({ x: t.x, y: t.y, z: t.z, r: HEADS.get(t.kind)!.r * t.scale, h: HEADS.get(t.kind)!.h * t.scale })), d, boxes) : null;
  for (const t of wild) { const k = HEADS.get(t.kind)!; if (!k.r) for (const h of solids(k.feet, t)) ph.addHull(h, t, { material: t.kind.startsWith('hedge') ? 'hedge' : 'log', tag: 'piece' }); }
  for (const t of m.things.items) { const q = greenModels.get(base(t.n)), c = CRUDE[t.n]; if (!q) { if (!c) throw new Error('no model ' + t.n); const co = Math.cos(t.yaw), si = Math.sin(t.yaw); for (const [x, y, z, a, b, k] of c) ph.addBox({ x: t.x + x * co + z * si, y: t.y + y, z: t.z - x * si + z * co }, { x: a, y: b, z: k }, { material: 'concrete', tag: 'piece', rot: { x: 0, y: Math.sin(t.yaw / 2), z: 0, w: Math.cos(t.yaw / 2) } }); continue; } placed.push({ s: d.add(q.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); }
  for (const k of m.banks) ph.addGround(k.at, k.pos, k.index); ph.refresh(); return { m, hf, ph, d, placed, boxes, wild, timber };
}
