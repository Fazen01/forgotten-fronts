// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync } from 'node:fs';
import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { Timber } from '../src/physics/Timber';
import { EDGE, guadalcanal, level, plants, SIZE } from '../src/maps/guadalcanal';
import type { Plant } from '../src/render/Jungle';
import { base, greenModels, type Placed } from './greenmap';
const b = readFileSync('public/assets/models/jungle.ffm') as Uint8Array & { readUInt32LE(o: number): number }, n = b.readUInt32LE(4);
/** What the file of the jungle says about every plant: height, thickness of the trunk, solid roots. */
export const HEADS = new Map((JSON.parse(new TextDecoder().decode(b.subarray(8, 8 + n))) as { n: string; h: number; r: number; feet: number[][] }[]).map((h) => [h.n, h]));
/** Roots of one plant, turned and scaled as it stands there; the same as Jungle.roots. */
const roots = (p: Plant) => { const c = Math.cos(p.rot) * p.scale, s = Math.sin(p.rot) * p.scale; return HEADS.get(p.kind)!.feet.map((f) => { const o = new Float32Array(f.length); for (let i = 0; i < f.length; i += 3) { o[i] = f[i] * c + f[i + 2] * s; o[i + 1] = f[i + 1] * p.scale; o[i + 2] = -f[i] * s + f[i + 2] * c; } return o; }); };
/** The whole jungle map with everything solid on it, without graphics. */
export async function islandWorld(trees = true) {
  const m = guadalcanal(), hf = m.land.field(), ph = await Physics.create(); hf.summer = hf.tropic = true; hf.water = Float32Array.from({ length: hf.n * hf.n }, (_, i) => level((i % hf.n) * hf.cell - SIZE / 2, Math.floor(i / hf.n) * hf.cell - SIZE / 2)); ph.addTerrain(hf); ph.addEdge(...EDGE); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [], wild = plants(hf);
  const timber = trees ? new Timber(ph, wild.map((t) => ({ x: t.x, y: t.y, z: t.z, r: HEADS.get(t.kind)!.r * t.scale, h: HEADS.get(t.kind)!.h * t.scale, feet: roots(t) })), d, boxes) : null;
  for (const t of m.things.items) placed.push({ s: d.add(greenModels.get(base(t.n))!.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y });
  for (const k of m.banks) ph.addGround(k.at, k.pos, k.index); ph.refresh(); return { m, hf, ph, d, placed, boxes, wild, timber };
}
