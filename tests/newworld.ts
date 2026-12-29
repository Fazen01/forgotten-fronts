// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync } from 'node:fs';
import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction } from '../src/physics/Destruction';
import { unpack } from '../src/maps/claypack';
import type { Things } from '../src/maps/Land';
import { Timber } from '../src/physics/Timber';
import { solids as trunk } from '../src/render/Jungle';
import type { Area } from '../src/testrange/areas';
import { alamein } from '../src/maps/alamein';
import { coast } from '../src/testrange/alamein';
import { rodos } from '../src/maps/rodos';
import { isle } from '../src/testrange/rodos';
import { burma } from '../src/maps/burma';
import { golden } from '../src/testrange/burma';
import { palace } from '../src/maps/palace';
import { courland } from '../src/testrange/palace';
import { shanghai } from '../src/maps/shanghai';
import { neon } from '../src/testrange/shanghai';
import { lofoten } from '../src/maps/lofoten';
import { north } from '../src/testrange/lofoten';
import { veerdam } from '../src/maps/veerdam';
import { veertree } from '../src/testrange/veerdam';
import { base, greenModels, type Placed } from './greenmap';
type Head = { n: string; h: number; r: number; feet: number[][] };
/** What the file of the plants says about each: height, thickness of the trunk, solid parts. */
export const headsOf = (flora: string) => { const file = readFileSync(`public/assets/models/${flora}.ffm`) as Uint8Array & { readUInt32LE(o: number): number }, long = file.readUInt32LE(4); return new Map((JSON.parse(new TextDecoder().decode(file.subarray(8, 8 + long))) as Head[]).map((h) => [h.n, h])); };
/** Maps that are put together in the same way: land, clay, things, stones, plants, wrecks. */
export const NEW = { alamein: { area: coast, things: (): Things => alamein().things }, rodos: { area: isle, things: (): Things => rodos().things }, burma: { area: golden, things: (): Things => burma().things }, palace: { area: courland, things: (): Things => palace().things }, lofoten: { area: north, things: (): Things => lofoten().things }, veerdam: { area: veertree, things: (): Things => veerdam().things }, /* a town: its ground comes from a plan of streets */ shanghai: { area: neon, things: (): Things => { const { things, town } = shanghai(); return { items: things.map((t) => ({ ...t, y: t.y ?? town.hf.height(t.x, t.z) - 0.03, pitch: t.pitch ?? 0, roll: t.roll ?? 0 })), stones: [] } as unknown as Things; } } } satisfies Record<string, { area: Area; things(): Things }>;
export type NewMap = keyof typeof NEW;
/** One of these maps with everything solid on it, without graphics. */
export async function newWorld(id: NewMap) {
  const { area, things } = NEW[id] as { area: Area; things(): Things }, town = area.town?.(), hf = town?.hf ?? area.field!(), m = things(), ph = await Physics.create(); hf.summer = true; if (area.water) hf.water = Float32Array.from({ length: hf.n * hf.n }, (_, i) => area.water!((i % hf.n) * hf.cell - hf.size / 2, Math.floor(i / hf.n) * hf.cell - hf.size / 2)); hf.tropic = !!area.tropic; hf.swim = !!area.swim; ph.addTerrain(hf); if (town) ph.addGround([0, 0], town.paving.pos, town.paving.index.subarray(0, town.paving.solid), 5, 'stone'); ph.addEdge(...area.edge!); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Placed[] = [], heads = headsOf(area.flora!);
  for (const c of area.clay ?? []) { const b = readFileSync(`public/assets/models/clay_${c}.ffm`) as Uint8Array; for (const l of unpack(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer).lumps) ph.addMesh(l.pos.slice(), l.idx.slice(), { x: 0, y: 0, z: 0 }, { material: 'stone', tag: 'piece' }); }
  for (const t of m.items) { const q = greenModels.get(base(t.n)); if (!q) throw new Error('no model ' + t.n); placed.push({ s: d.add(q.def, { x: t.x, y: t.y, z: t.z }, t.yaw, t.pitch, t.roll), n: base(t.n), x: t.x, z: t.z, yaw: t.yaw, y: t.y }); }
  for (const s of m.stones) { const k = s.n === 'rockC' ? 1.3 : s.n === 'rockA' ? 0.75 : 0.5; ph.addBox({ x: s.x, y: hf.height(s.x, s.z), z: s.z }, { x: k * s.s, y: k * s.s * 0.7, z: k * s.s }, { material: 'rock', tag: 'rock' }); }
  for (const h of area.hulks ?? []) ph.addBox({ x: h.x, y: hf.height(h.x, h.z) + 1.1, z: h.z }, { x: 1.45, y: 1.1, z: 3 }, { material: 'armor', tag: 'piece', rot: { x: 0, y: Math.sin(h.yaw / 2), z: 0, w: Math.cos(h.yaw / 2) } });
  const wild = area.plants!(hf), tall = wild.filter((t) => heads.get(t.kind)!.r > 0), timber = new Timber(ph, tall.map((t) => ({ x: t.x, y: t.y, z: t.z, r: heads.get(t.kind)!.r * t.scale, h: heads.get(t.kind)!.h * t.scale })), d, boxes);
  for (const t of wild) { const k = heads.get(t.kind)!; if (!k.r) for (const h of trunk(k.feet, t)) ph.addHull(h, t, { material: 'log', tag: 'piece' }); }
  ph.refresh(); return { m, hf, ph, d, placed, boxes, wild, timber, area };
}
