import type { Post } from '../maps/honkajarvi';
import type { TestRange } from './TestRange';
/** How far from the middle of its place a flagpole stands, where a pillar or a beam is in the way, and whether it is the short one for rooms with a low ceiling. */
export type Masts = Readonly<Record<string, readonly [dx: number, dz: number, low?: boolean]>>;
export function masts(g: TestRange, flags: readonly Post[], at: Masts) { for (const f of flags) { const [dx, dz, low] = at[f.id] ?? [0, 0]; g.flag(f.x, f.z, f.side, f.name, f.y, low ? 'sisasalko' : undefined, f.x + dx, f.z + dz); } }
