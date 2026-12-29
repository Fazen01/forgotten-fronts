// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync, readdirSync } from 'node:fs';
import { StructureModel } from '../src/render/Breakables';
/** Every packed model, read the same way the game reads them. */
export const models = new Map<string, StructureModel>(); /** The same things without snow, for green maps. */ export const greenModels = new Map<string, StructureModel>();
for (const f of readdirSync('public/assets/models') as string[]) if (f.endsWith('.ffm') && !f.includes('_try') && !/^(jungle|forest|summer|hills|oasis|polder|bocage\.|monsoon|autumn|apuan\.|veertree|provence\.|greatwall|clay_)/.test(f) /* plants, the Great Wall and clay, another kind of file */) { const b = readFileSync('public/assets/models/' + f); for (const [k, m] of StructureModel.read(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer)) (f.endsWith('_s.ffm') ? greenModels : models).set(k, m); }
export interface Foot { x0: number; x1: number; y0: number; y1: number; z0: number; z1: number }
/** Space a model takes up, from its solid boxes. low = only what is lower than this. */
export function foot(name: string, low = 1e9, from = models): Foot {
  const f: Foot = { x0: 1e9, x1: -1e9, y0: 1e9, y1: -1e9, z0: 1e9, z1: -1e9 }; for (const p of from.get(name.split('@')[0])!.def.pieces) if (p.kind !== 'rubble' && p.kind !== 'door') for (const { c, h, q } of p.boxes) { const { x, y, z, w } = q, ex = Math.abs(1 - 2 * (y * y + z * z)) * h.x + Math.abs(2 * (x * y - w * z)) * h.y + Math.abs(2 * (x * z + w * y)) * h.z, ey = Math.abs(2 * (x * y + w * z)) * h.x + Math.abs(1 - 2 * (x * x + z * z)) * h.y + Math.abs(2 * (y * z - w * x)) * h.z, ez = Math.abs(2 * (x * z - w * y)) * h.x + Math.abs(2 * (y * z + w * x)) * h.y + Math.abs(1 - 2 * (x * x + y * y)) * h.z; if (c.y - ey > low) continue; f.x0 = Math.min(f.x0, c.x - ex); f.x1 = Math.max(f.x1, c.x + ex); f.y0 = Math.min(f.y0, c.y - ey); f.y1 = Math.max(f.y1, c.y + ey); f.z0 = Math.min(f.z0, c.z - ez); f.z1 = Math.max(f.z1, c.z + ez); }
  return f;
}
