import { Physics } from '../src/physics/Physics';
import { Heightfield, type SurfaceId } from '../src/physics/Heightfield';
import { Character, type MoveIntent } from '../src/physics/Character';
export const DT = 1 / 60;
export async function world(fn: (x: number, z: number) => number = () => 0, surf: SurfaceId = 1, size = 128) { const ph = await Physics.create(); ph.addTerrain(Heightfield.build(size + 1, size, fn, () => surf)); ph.refresh(); return ph; }
export const idle: MoveIntent = { x: 0, z: 0, sprint: false, jump: false, stance: 'stand' };
export function walk(ph: Physics, c: Character, m: Partial<MoveIntent>, secs: number, each?: () => void) { for (let i = 0; i < secs * 60; i++) { c.step(DT, { ...idle, ...m, jump: !!m.jump && i === 0 }); ph.fixed(DT); each?.(); } }
