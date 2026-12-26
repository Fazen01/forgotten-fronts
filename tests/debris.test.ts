import type * as THREE from 'three';
import { expect, test } from 'vitest';
import { CHUNK } from '../src/physics/Chunks';
import { TOUGH } from '../src/physics/Destruction';
import { markOf } from '../src/render/Marks';
import { STONE, brokenBrick, brokenLog, brokenPlank, rubbleStone, sliver } from '../src/render/Splinters';
import { greenModels, models } from './models';
const size = (g: THREE.BufferGeometry) => { g.computeBoundingBox(); const b = g.boundingBox!; return { x: Math.max(-b.min.x, b.max.x), y: Math.max(-b.min.y, b.max.y), z: Math.max(-b.min.z, b.max.z), tris: g.getAttribute('position').count / 3 }; };
test('loose pieces are drawn about as big as they are, with few triangles', () => {
  for (const [k, g, most] of [['log', brokenLog(CHUNK.log.half), 170], ['plank', brokenPlank(CHUNK.plank.half), 70], ['splinter', sliver(CHUNK.splinter.half), 14], ['brick', brokenBrick(CHUNK.brick.half), 16], ['lump', rubbleStone(CHUNK.lump.half, 8, STONE, () => [1, 1, 1]), 80]] as const) { const s = size(g), h = CHUNK[k].half; expect(s.tris, k).toBeLessThanOrEqual(most); for (const a of ['x', 'y', 'z'] as const) { expect(s[a], `${k} ${a}`).toBeLessThan(h[a] * 1.35 + 0.02); expect(s[a], `${k} ${a}`).toBeGreaterThan(h[a] * 0.6); } }
});
test('every material a bullet can hit gets a mark that fits it', () => {
  const want: Record<string, string> = { wood: 'Wood', log: 'Wood', brick: 'Brick', stone: 'Stone', rock: 'Stone', concrete: 'Stone', steel: 'Metal', fuel: 'Metal', sandbag: 'Cloth', canvas: 'Cloth', hay: 'Cloth' }; for (const [m, k] of Object.entries(want)) expect(markOf(m)?.kind, m).toBe(k);
  for (const m of Object.keys(TOUGH)) if (m !== 'glass') expect(markOf(m), m).not.toBeNull(); expect(markOf('snow')?.kind, 'a wall of snow blocks; loose snow on the ground gets a real pit instead').toBe('Snow');
});
test('no house has furniture-thin gaps beside its oven', () => { // the ovens once stood a hand's breadth off the wall
  for (const [src, name, id] of [[models, 'farmhouse', /oven/], [models, 'cabin', /oven/], [greenModels, 'talo', /oven/], [greenModels, 'pirtti', /oven/], [greenModels, 'torppa', /oven/]] as const) { const P = src.get(name)!.def.pieces, o = P.filter((p) => id.test(p.id)); expect(o.length, name).toBeGreaterThan(0); const walls = P.filter((p) => p.kind === 'wall').flatMap((p) => p.boxes), gap = Math.min(...o.flatMap((p) => p.boxes).flatMap((a) => walls.map((w) => Math.hypot(Math.max(0, Math.abs(a.c.x - w.c.x) - a.h.x - Math.max(w.h.x, w.h.z)), Math.max(0, Math.abs(a.c.z - w.c.z) - a.h.z - Math.min(w.h.x, w.h.z)))))); expect(gap, name).toBeLessThan(0.06); }
});
