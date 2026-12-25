import { test } from 'vitest';
// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { honkajarvi } from '../../src/maps/honkajarvi';
/** What stands within 6 m of a spot, and the ground there. AT="x,z" */
test('near', () => { const [x, z] = process.env.AT!.split(',').map(Number), m = honkajarvi(), hf = m.land.field(), o: string[] = []; for (const [k, l] of [['item', m.things.items], ['stone', m.things.stones], ['tree', m.trees.map((t) => ({ ...t, n: t.kind }))]] as const) for (const i of l) if (Math.hypot(i.x - x, i.z - z) < 6) o.push(`${k} ${i.n} ${i.x.toFixed(1)}, ${i.z.toFixed(1)}`); for (let b = -6; b <= 6; b += 2) o.push(Array.from({ length: 9 }, (_, i) => hf.height(x - 8 + i * 2, z + b).toFixed(1)).join(' ')); const p = m.roads.west.filter((q) => Math.hypot(q.x - x, q.z - z) < 6).map((q) => `${q.x.toFixed(0)},${q.z.toFixed(0)}:${q.y.toFixed(1)}`); o.push(p.join(' ')); writeFileSync(process.env.OUT!, o.join('\n')); });
