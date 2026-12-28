import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { Timber } from '../src/physics/Timber';
import { burnDown } from '../src/physics/Ruin';
import { raiseMound } from '../src/render/Mounds';
import { solids, type Plant } from '../src/render/Jungle';
import { trunkRadius, type Species, type Tree } from '../src/render/Forest';
import type { Area } from '../src/testrange/areas';
import type { Bank } from '../src/maps/Trench';
import type { TestRange } from '../src/testrange/TestRange';
// @ts-expect-error node
import { existsSync, readFileSync } from 'node:fs';
import { base, greenModels, models, type Placed } from './greenmap';
export interface Head { n: string; h: number; r: number; feet: number[][] }
/** Sizes and solid parts of the plants of one file. */
export const headsOf = (flora: string): Map<string, Head> => { const p = `public/assets/models/${flora}.ffm`; if (!existsSync(p)) return new Map(); const file = readFileSync(p) as Uint8Array, long = new DataView(file.buffer, file.byteOffset).getUint32(4, true); return new Map((JSON.parse(new TextDecoder().decode(file.subarray(8, 8 + long))) as Head[]).map((h) => [h.n, h])); };
/** Any map with everything solid on it, without graphics, built from the same description as the game uses (src/testrange/<map>.ts). A new map needs no world of its own for its tests. */
export async function anyWorld(a: Area, trees = true) {
  const hf = a.field!(), ph = await Physics.create(), green = a.season === 'summer', all = green ? greenModels : models, size = hf.size; hf.summer = green; hf.woods = !!a.woods; hf.hills = !!a.hills; hf.sandy = !!a.sandy; hf.works = !!a.works; hf.polder = !!a.polder; hf.tropic = !!a.tropic; if (a.water) hf.water = Float32Array.from({ length: hf.n * hf.n }, (_, i) => a.water!((i % hf.n) * hf.cell - size / 2, Math.floor(i / hf.n) * hf.cell - size / 2));
  ph.addTerrain(hf); if (a.edge) ph.addEdge(...a.edge); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [], missing = new Set<string>(), heads = headsOf(a.flora ?? 'summer'), wild: Plant[] = a.plants?.(hf) ?? [], woods: Tree[] = a.trees(hf), tall = wild.filter((t) => (heads.get(t.kind)?.r ?? 0) > 0);
  const timber = trees ? new Timber(ph, [...woods.map((t) => ({ x: t.x, y: t.y, z: t.z, r: trunkRadius(t.kind as Species) * t.scale, h: 12 * t.scale })), ...tall.map((t) => ({ x: t.x, y: t.y, z: t.z, r: heads.get(t.kind)!.r * t.scale, h: heads.get(t.kind)!.h * t.scale }))], d, boxes) : null;
  for (const t of wild) { const k = heads.get(t.kind); if (k && !k.r) for (const h of solids(k.feet, t)) ph.addHull(h, t, { material: t.kind.startsWith('hedge') ? 'hedge' : 'log', tag: 'piece' }); }
  const place = (n: string, x: number, z: number, yaw = 0, y?: number, pitch = 0, roll = 0) => { const q = all.get(base(n)); if (!q) { missing.add(n); return null; } const h = y ?? hf.height(x, z) - 0.03, s = d.add(q.def, { x, y: h, z }, yaw, pitch, roll); placed.push({ s, n: base(n), x, z, yaw, y: h }); return s; };
  const stones: { n: string; x: number; z: number; s: number; r?: number }[] = [];
  const g = { place, broken: d, burnt: (n: string, x: number, z: number, yaw: number, o: { gone: number; seed: number }) => { const s = place(n, x, z, yaw); if (s) burnDown(d, s, o.gone, o.seed); return s; }, bank: (b: Bank) => ph.addGround(b.at, b.pos, b.index), scatter: { add: (l: typeof stones) => stones.push(...l) }, poles() {}, flag() {}, nature() {} };
  a.build(g as unknown as TestRange, hf); for (const p of placed) raiseMound(p.n, p.s, ph, 'dirt');
  for (const s of stones) { const k = s.n === 'rockC' ? 1.3 : s.n === 'rockA' ? 0.75 : s.n === 'rockB' ? 0.5 : 0, r = s.r ?? 0; if (k) ph.addBox({ x: s.x, y: hf.height(s.x, s.z), z: s.z }, { x: k * s.s, y: k * s.s * 0.7, z: k * s.s }, { material: 'rock', tag: 'piece', rot: { x: 0, y: Math.sin(r / 2), z: 0, w: Math.cos(r / 2) } }); }
  for (const h of a.hulks ?? []) ph.addBox({ x: h.x, y: hf.height(h.x, h.z) + 1.1, z: h.z }, { x: 1.45, y: 1.1, z: 3 }, { material: 'armor', tag: 'piece', rot: { x: 0, y: Math.sin(h.yaw / 2), z: 0, w: Math.cos(h.yaw / 2) } });
  ph.refresh(); return { hf, ph, d, placed, boxes, wild, woods, stones, timber, missing: [...missing], heads };
}
