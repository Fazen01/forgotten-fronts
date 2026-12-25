import { expect, test } from 'vitest';
import { greenModels } from './models';
const HOUSES = ['apteekki', 'kahvila', 'pankki', 'kino', 'kirjapaino', 'kerrostalo', 'porttitalo', 'kauppias', 'halli', 'kellotorni', 'pyoreatorni', 'tulli', 'puutalo', 'linnantorni', 'linnanhalli'];
/** What stands in the rooms has to stand on something: not hang in the air above it, and not be sunk into the floor. */
test('no furniture in the town houses hangs in the air or sticks in the floor', () => {
  const bad: string[] = [];
  for (const n of HOUSES) {
    const m = greenModels.get(n)!.def, all = m.pieces.flatMap((p) => p.boxes.map((b) => { const { x: i, y: j, z: k, w: r } = b.q, a = Math.abs, ex = a(1 - 2 * (j * j + k * k)) * b.h.x + a(2 * (i * j - r * k)) * b.h.y + a(2 * (i * k + r * j)) * b.h.z, ey = a(2 * (i * j + r * k)) * b.h.x + a(1 - 2 * (i * i + k * k)) * b.h.y + a(2 * (j * k - r * i)) * b.h.z, ez = a(2 * (i * k - r * j)) * b.h.x + a(2 * (j * k + r * i)) * b.h.y + a(1 - 2 * (i * i + j * j)) * b.h.z; return { id: p.id, kind: p.kind, x0: b.c.x - ex, x1: b.c.x + ex, y0: b.c.y - ey, y1: b.c.y + ey, z0: b.c.z - ez, z1: b.c.z + ez }; }));
    const floors = all.filter((b) => /^(fl|u\d?|at|g\d|deck|base)/.test(b.id) && b.x1 - b.x0 > 1 && b.z1 - b.z0 > 1 && b.y1 - b.y0 < 1.4), ids = new Set(m.pieces.filter((p) => /^(cnt|cn\d|cf\d?|cm|bar|shp|rack|tb\d?|tk|dk\d?|bn\d|b\d|cb\d?|dr|sb|tr\d?|bd|grille\d|scale|samovar|taikina|ts|os)$/.test(p.id) && p.kind !== 'wall' && p.kind !== 'roof' && !(p.id === 'ts' && p.kind !== 'chimney')).map((p) => p.id));
    for (const id of ids) {
      const own = all.filter((b) => b.id === id), y0 = Math.min(...own.map((b) => b.y0)), y1 = Math.max(...own.map((b) => b.y1)), x0 = Math.min(...own.map((b) => b.x0)), x1 = Math.max(...own.map((b) => b.x1)), z0 = Math.min(...own.map((b) => b.z0)), z1 = Math.max(...own.map((b) => b.z1));
      const over = (b: (typeof all)[number], g = 0) => b.id !== id && b.x0 < x1 + g && b.x1 > x0 - g && b.z0 < z1 + g && b.z1 > z0 - g, under = all.filter((b) => over(b) && b.y1 < y0 + 0.12 && b.kind !== 'rubble').reduce((s, b) => Math.max(s, b.y1), -9);
      const held = all.some((b) => (b.kind === 'wall' || /^p\d|^q\d|chim|stack/.test(b.id)) && over(b, 0.14) && b.y0 < y1 && b.y1 > y0); if (y0 - under > 0.12 && !held) bad.push(`${n} ${id} hangs ${(y0 - under).toFixed(2)} m above what is below it`);
      for (const f of floors) if (over(f, -0.2) && y0 < f.y1 - 0.12 && y1 > f.y1 + 0.2) bad.push(`${n} ${id} is sunk ${(f.y1 - y0).toFixed(2)} m into ${f.id}`);
    }
  }
  expect(bad).toEqual([]);
});
