import type { Land, Mark, Things } from './Land';
import { HOUSES } from './uzhokplan';
/** What stands on the three shelves. x = east, z = south. */
export function dress(t: Things, land: Land, ways: { road: Mark[]; rail: [Mark[], Mark[]]; path: Mark[] }) {
  for (const [n, x, z, yaw] of HOUSES) t.add(n, x, z, yaw); void land; void ways;
}
