// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync } from 'node:fs';
import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { unpack } from '../src/maps/claypack';
import { CLAYS } from '../src/maps/wadiclay';
import { EDGE, wadi } from '../src/maps/wadi';
import { Timber } from '../src/physics/Timber';
import { solids as trunk } from '../src/render/Jungle';
import { bigwadi, EDGE as FAR } from '../src/maps/bigwadi';
import { plants as bigPlants } from '../src/maps/bigwadiwoods';
import { plants } from '../src/maps/wadiwoods';
import { base, greenModels, type Placed } from './greenmap';
const file = readFileSync('public/assets/models/oasis.ffm') as Uint8Array & { readUInt32LE(o: number): number }, long = file.readUInt32LE(4);
/** What the file of the plants says about each: height, thickness of the trunk, solid parts. */
export const HEADS = new Map((JSON.parse(new TextDecoder().decode(file.subarray(8, 8 + long))) as { n: string; h: number; r: number; feet: number[][] }[]).map((h) => [h.n, h]));
/** The desert with everything solid on it, without graphics. */
export async function wadiWorld(big = false) {
  const m = big ? bigwadi() : wadi(), hf = m.land.field(), ph = await Physics.create(); hf.summer = true; ph.addTerrain(hf); { const [a, b, c, e] = big ? FAR : EDGE; ph.addEdge(a, b, c, e); } const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [];
  for (const c of CLAYS) { const b = readFileSync(`public/assets/models/clay_${c.key}.ffm`) as Uint8Array; for (const l of unpack(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer).lumps) ph.addMesh(l.pos.slice(), l.idx.slice(), { x: 0, y: 0, z: 0 }, { material: 'stone', tag: 'piece' }); }
  for (const t of m.things.items) { const q = greenModels.get(base(t.n)); if (!q) throw new Error('no model ' + t.n); placed.push({ s: d.add(q.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); }
  for (const s of m.things.stones) { const k = s.n === 'rockC' ? 1.3 : s.n === 'rockA' ? 0.75 : 0.5; ph.addBox({ x: s.x, y: hf.height(s.x, s.z), z: s.z }, { x: k * s.s, y: k * s.s * 0.7, z: k * s.s }, { material: 'rock', tag: 'rock' }); }
  const wild = (big ? bigPlants : plants)(hf), tall = wild.filter((t) => HEADS.get(t.kind)!.r > 0), timber = new Timber(ph, tall.map((t) => ({ x: t.x, y: t.y, z: t.z, r: HEADS.get(t.kind)!.r * t.scale, h: HEADS.get(t.kind)!.h * t.scale })), d, boxes);
  for (const t of wild) { const k = HEADS.get(t.kind)!; if (!k.r) for (const h of trunk(k.feet, t)) ph.addHull(h, t, { material: 'log', tag: 'piece' }); }
  ph.refresh(); return { m, hf, ph, d, placed, boxes, wild, timber };
}
