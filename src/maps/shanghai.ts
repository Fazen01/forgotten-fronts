import type { HulkAt } from '../vehicles/Hulks';
import type { Lamp } from '../render/Lamps';
import type { Plant } from '../render/Jungle';
import type { Put } from './viipuri';
import type { Town } from './Town';
import { BASES, FLAGS, GARDEN, POND, beside, lots, plan, pond } from './shanghaiplan';
import { dress } from './shanghaidress';
export { BASES, EDGE, FLAGS } from './shanghaiplan';
export interface NightTown { town: Town; things: Put[]; lamps: Lamp[] }
let made: NightTown | null = null;
/** Tanks and cars that stand burnt out in the streets since the morning. */
export const HULKS: HulkAt[] = [];
/** Shanghai at the blue hour: everything that stands on the map, and every light. */
export function shanghai(): NightTown {
  if (made) return made; const town = plan(), { hf } = town, things: Put[] = [], lamps: Lamp[] = [], n = hf.n, o = hf.size / 2;
  // the pond of the garden lies higher than the creek
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = i - o, z = j - o; if (x < GARDEN.x0 || x > GARDEN.x1 || z < GARDEN.z0 || z > GARDEN.z1) continue; if (pond(x, z) < 2.4) hf.water![j * n + i] = POND; }
  const put = (m: string, x: number, z: number, yaw = 0, y?: number, pitch = 0, roll = 0) => { things.push({ n: m, x, z, yaw, y, pitch, roll }); };
  for (const h of lots) put(h.n, h.x, h.z, h.yaw, h.y); dress(put, (l) => lamps.push(l), hf); void BASES; void FLAGS; return (made = { town, things, lamps });
}
/** Houses that stop the light of a lamp. */
const solid = lots.filter((h) => h.hd > 2 && !/^su_r\d|^lo_portti|^sh_sali|^sh_varikko/.test(h.n)), CELL = 16, cells = new Map<number, typeof lots>(); for (const h of solid) { const r = Math.hypot(h.hw, h.hd); for (let a = Math.floor((h.x - r) / CELL); a <= Math.floor((h.x + r) / CELL); a++) for (let b = Math.floor((h.z - r) / CELL); b <= Math.floor((h.z + r) / CELL); b++) { const k = (a + 99) * 512 + b + 99, l = cells.get(k); if (l) l.push(h); else cells.set(k, [h]); } }
export const inHouse = (x: number, z: number) => !!cells.get((Math.floor(x / CELL) + 99) * 512 + Math.floor(z / CELL) + 99)?.some((h) => beside(h, x, z) < -0.3);
export type { Plant };
