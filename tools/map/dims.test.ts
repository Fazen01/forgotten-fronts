// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import { foot, greenModels, models } from '../../tests/models';
/** How much room every model takes up, whole and near the ground: OUT=file npx vitest run --root . --dir tools/map tools/map/dims.test.ts */
test('dims', () => { const o: string[] = [], r = (v: number) => v.toFixed(1); for (const [s, l] of [['green', greenModels], ['snow', models]] as const) for (const n of [...l.keys()].sort()) { const f = foot(n, 1e9, l), g = foot(n, 1.2, l); if (f.x0 > 1e8) { o.push(`${s} ${n} -`); continue; } o.push(`${s} ${n} x ${r(f.x0)}..${r(f.x1)} z ${r(f.z0)}..${r(f.z1)} y ${r(f.y0)}..${r(f.y1)} low x ${r(g.x0)}..${r(g.x1)} z ${r(g.z0)}..${r(g.z1)}`); } writeFileSync((globalThis as unknown as { process: { env: Record<string, string> } }).process.env.OUT, o.join('\n')); });
