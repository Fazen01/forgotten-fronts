// @ts-expect-error runs in Node
import { writeFileSync } from 'node:fs';
import { test } from 'vitest';
import { mapWorld } from '../../tests/mapworld';
import { TIMES } from '../../src/maps/honkajarvi';
import { NavGrid } from '../../src/nav/NavGrid';
import { CoverMap } from '../../src/nav/Cover';
test('time', async () => { const { hf, ph } = await mapWorld(), o: Record<string, number> = {}, wrap = (obj: Record<string, unknown>, n: string) => { const f = obj[n] as (...a: unknown[]) => unknown; o[n] = 0; o[n + '#'] = 0; obj[n] = function (this: unknown, ...a: unknown[]) { const t = performance.now(), r = f.apply(this, a); o[n] += performance.now() - t; o[n + '#']++; return r; }; }; const nav = new NavGrid(hf, 0.75), P = nav as unknown as Record<string, unknown>; for (const k of ['mark', 'standing', 'room', 'link', 'doorway']) wrap(P, k); wrap(ph as unknown as Record<string, unknown>, 'cast'); let t = performance.now(); nav.build(ph, 40); const a = performance.now() - t, casts = o.cast, cn = o['cast#']; const c = new CoverMap(ph, nav); t = performance.now(); c.build(); writeFileSync(process.env.OUT!, JSON.stringify({ map: TIMES.map(([n, v], i) => `${n} ${i ? v - TIMES[i - 1][1] : 0}`), nav: a, casts, cn, cover: performance.now() - t, o }, null, 1)); }, 60000);
