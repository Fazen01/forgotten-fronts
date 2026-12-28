import type { Structure } from '../physics/Destruction';
import type { NavGrid } from './NavGrid';
/** The simple houses of the city have nothing inside. Bots must neither look for a way through them nor be put into them, even when a wall has a hole. */
export function closeHouses(nav: NavGrid, list: readonly Structure[], /** Where the bots' map ends, on maps where one could walk on behind the edge. */ rim?: readonly [number, number, number, number]) {
  if (rim) for (let i = 0; i < nav.n * nav.n; i++) { const x = nav.x(i), z = nav.z(i); if (x < rim[0] || z < rim[1] || x > rim[2] || z > rim[3]) nav.close(x, z); }
  for (const s of list) {
    /* the railing of the stairs down to the water is no floor */ if (s.def.name === 'laiturirappu') for (let x = -2.7; x < 2.7; x += 0.3) { const p = s.toWorld({ x, y: 0, z: 1.53 }); nav.close(p.x, p.z); }
    /* the wings of the wreck in the snow are as high as his chest and slippery: he goes round them */ if (s.def.name === 'junkers_a') for (const [z0, z1] of [[-11.6, -1.5], [2.1, 9.4]]) for (let z = z0; z <= z1; z += 0.3) for (let x = -2.9; x <= 0.9; x += 0.3) { const p = s.toWorld({ x, y: 0, z }); nav.close(p.x, p.z); }
    /* the two legs of the gate of the lanes: a keeper's room without a door in each */ if (s.def.name === 'lo_portti') for (const g of [-1, 1]) for (let z = -2.1; z <= 2.1; z += 0.3) for (let x = 2.2; x <= 4.1; x += 0.3) { const p = s.toWorld({ x: g * x, y: 0, z }); nav.close(p.x, p.z); }
    if (!/^(talo|su|hl_talo)_/.test(s.def.name)) continue; const w = s.pieces.filter((p) => p.def.kind === 'wall' && p.box.min.y < 2), lo = (k: 'x' | 'z') => Math.min(...w.map((p) => p.box.min[k])) + 0.3, hi = (k: 'x' | 'z') => Math.max(...w.map((p) => p.box.max[k])) - 0.3; if (!w.length) continue;
    const x0 = lo('x'), x1 = hi('x'), z0 = lo('z'), z1 = hi('z'); for (let z = z0; z <= z1; z += 0.3) for (let x = x0; x <= x1; x += 0.3) { const p = s.toWorld({ x, y: 0, z }); nav.close(p.x, p.z); }
  }
}
