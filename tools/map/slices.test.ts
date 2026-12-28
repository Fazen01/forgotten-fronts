// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import { warWorld } from '../../tests/warworld';
/** Where one can stand, floor by floor, written down for slices.py: MAP=marmo OUT=file npx vitest run --root . --dir tools/map tools/map/slices.test.ts */
const env = (globalThis as unknown as { process: { env: Record<string, string | undefined> } }).process.env;
test('slices', { timeout: 900000 }, async () => {
  const { war, nav, m } = await warWorld(2, 1, false, {}, (env.MAP ?? 'marmo') as 'marmo'), cells: number[][] = [], home = nav.nearest({ ...nav.top(war.plan.camps[Object.keys(war.plan.camps)[0] as 'us']!.x, war.plan.camps[Object.keys(war.plan.camps)[0] as 'us']!.z) }, 6), seen = new Set<number>([home]), q = [home];
  const next = (nav as unknown as { around?: (i: number) => number[] }).around; void next; const l = nav as unknown as { size: number; cost: Uint8Array; floor: Float32Array; ground: number };
  for (let i = 0; i < l.size; i++) if (l.cost[i]) cells.push([+nav.x(i).toFixed(2), +nav.z(i).toFixed(2), +l.floor[i].toFixed(2), i < l.ground ? 0 : 1]); void seen; void q;
  writeFileSync(env.OUT!, JSON.stringify({ cells, cell: nav.cell, flags: war.battle.points.map((p) => ({ n: p.name, x: p.x, z: p.z, r: p.r, y: p.y ?? null })), camps: Object.values(war.plan.camps), items: ((m as { items?: unknown }).items ?? []) }));
});
