import type { Region } from '../physics/Destruction';
import { SOLID, type Physics } from '../physics/Physics';
const DOWN = { x: 0, y: -1, z: 0 };
/** What lies under a small thing in the air: the height it lands on, or null when it is inside something solid. */
export function under(ph: Physics, x: number, y: number, z: number, max = 16): { y: number; material: string } | null { const h = ph.cast({ x, y, z }, DOWN, max, SOLID); return !h ? /* nothing at all: it is just below sloping ground, or very high up */ { y: ph.terrain?.height(x, z) ?? y - max, material: 'dirt' } : h.dist < 0.004 ? null : { y: h.point.y, material: h.material }; }
export const within = (r: Region, x: number, z: number) => x > r.x0 && x < r.x1 && z > r.z0 && z < r.z1;
