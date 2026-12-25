import { Physics } from '../src/physics/Physics';
import { Hitboxes } from '../src/physics/Hitboxes';
import { Destruction, type Structure } from '../src/physics/Destruction';
import { Timber } from '../src/physics/Timber';
import { burnDown } from '../src/physics/Ruin';
import { kortteli } from '../src/testrange/kortteli';
import { city } from '../src/testrange/viipuri';
import { HULKS } from '../src/maps/viipuri';
import type { Area } from '../src/testrange/areas';
import type { TestRange } from '../src/testrange/TestRange';
import { trunkRadius } from '../src/render/Forest';
import { greenModels } from './models';
export interface Standing { s: Structure; n: string; x: number; z: number; yaw: number }
/** The real city, as it stands in the game. */
export const cityWorld = (leave: readonly string[] = []) => townWorld(leave, city);
/** The test town with everything solid in it, without graphics. leave = things to leave out. */
export async function townWorld(leave: readonly string[] = [], area: Area = kortteli) {
  const town = area.town!(), { hf } = town, ph = await Physics.create(); hf.summer = true; ph.addTerrain(hf); if (area.edge) ph.addEdge(...area.edge); if (area === city) for (const h of HULKS) ph.addBox({ x: h.x, y: hf.height(h.x, h.z) + 1.1, z: h.z }, { x: 1.45, y: 1.1, z: 3 }, { material: 'armor', tag: 'piece', rot: { x: 0, y: Math.sin(h.yaw / 2), z: 0, w: Math.cos(h.yaw / 2) } }); ph.addGround([0, 0], town.paving.pos, town.paving.index.subarray(0, town.paving.solid), 5, 'stone'); const boxes = new Hitboxes(), d = new Destruction(ph, boxes), placed: Standing[] = [], trees = area.trees(hf); d.apart = true;
  new Timber(ph, trees.map((t) => ({ x: t.x, y: t.y, z: t.z, r: trunkRadius(t.kind) * t.scale, h: 9.4 * t.scale })), d, boxes);
  const place = (name: string, x: number, z: number, yaw = 0, y?: number, pitch = 0, roll = 0) => { const n = name.split('@')[0]; if (leave.includes(n.replace(/^(talo_.)2$/, '$1'))) return null; const m = greenModels.get(n); if (!m) throw new Error('no model ' + n); const s = d.add(m.def, { x, y: y ?? hf.height(x, z) - 0.03, z }, yaw, pitch, roll); placed.push({ s, n, x, z, yaw }); return s; };
  area.build({ place, flag: () => {}, burnt: (n: string, x: number, z: number, yaw = 0, o: { gone?: number; seed?: number } = {}) => { const s = place(n, x, z, yaw)!; burnDown(d, s, o.gone ?? 0, o.seed ?? 1); }, nature: () => {} } as unknown as TestRange, hf); ph.refresh(); return { town, hf, ph, d, placed, boxes, trees };
}
