// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import { anyWorld } from '../../tests/anyworld';
import { AREAS, type Area } from '../../src/testrange/areas';
import { NavGrid } from '../../src/nav/NavGrid';
import { closeHouses } from '../../src/nav/closed';
import { SOLID } from '../../src/physics/Physics';
import { Rng } from '../../src/core/Rng';
/** Measures a map: metres on foot between camps and flags, and how far one sees. MAP=ratapiha OUT=file npx vitest run --root . --dir tools/map tools/map/steps.test.ts */
const env = (globalThis as unknown as { process: { env: Record<string, string> } }).process.env;
test('measure', { timeout: 90000 }, async () => {
  const area = (AREAS as unknown as Record<string, Area>)[env.MAP], w = await anyWorld(area), nav = new NavGrid(w.hf, 0.75, area.decks), E = area.rim ?? [-200, -150, 200, 150], out: string[] = []; closeHouses(nav, w.d.structures, E as never); nav.build(w.ph, 40);
  const P = [...Object.entries(area.camps!).map(([n, c]) => ({ n: 'camp ' + n, x: c!.x, z: c!.z })), ...area.war!.flags.map((f) => ({ n: f.name, x: f.x, z: f.z }))], at = (p: { x: number; z: number }) => ({ x: p.x, y: w.hf.height(p.x, p.z), z: p.z });
  const len = (a: { x: number; z: number }, b: { x: number; z: number }) => { nav.budgetMs = 1e9; let r: { x: number; z: number }[] | null = null; const q = (nav as unknown as { find?: (a: unknown, b: unknown) => { x: number; z: number }[] | null }); r = q.find?.(at(a), at(b)) ?? null; if (!r) return NaN; let l = 0; for (let i = 1; i < r.length; i++) l += Math.hypot(r[i].x - r[i - 1].x, r[i].z - r[i - 1].z); return l; };
  for (const a of P) out.push(a.n + ': ' + P.filter((b) => b !== a).map((b) => `${b.n} ${Math.round(len(a, b))} (${Math.round(Math.hypot(a.x - b.x, a.z - b.z))})`).join(', '));
  const r = new Rng(5), L: number[] = []; for (let k = 0; k < 4000; k++) { const x = r.range(E[0] + 30, E[2] - 30), z = r.range(E[1] + 22, E[3] - 18); if (!nav.cost[nav.index(x, z)]) continue; const y = w.hf.height(x, z) + 1.6, a = r.range(0, 6.283), h = w.ph.cast({ x, y, z }, { x: Math.cos(a), y: 0, z: Math.sin(a) }, 260, SOLID); L.push(h ? h.dist : 260); } L.sort((a, b) => a - b); const q = (f: number) => Math.round(L[Math.floor(f * L.length)]); out.push(`sight ${L.length}: half ${q(0.5)} m, three quarters ${q(0.75)} m, nine of ten ${q(0.9)} m, over 90 m ${Math.round((100 * L.filter((l) => l > 90).length) / L.length)} %`);
  writeFileSync(env.OUT, out.join('\n'));
});
