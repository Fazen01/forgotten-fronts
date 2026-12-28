import { afterAll, expect, test } from 'vitest';
// @ts-expect-error node
import { readFileSync } from 'node:fs';
import { number, picturesOf, surfaceId, SURF } from '../src/render/Surfaces';
import { AREAS, type Area, type AreaName } from '../src/testrange/areas';

/** The surfaces a file of models names in its head. */
const named = (f: string): string[] => { const b = readFileSync(`public/assets/models/${f}.ffm`) as Uint8Array, v = new DataView(b.buffer, b.byteOffset); return (JSON.parse(new TextDecoder().decode(b.subarray(8, 8 + v.getUint32(4, true)))) as { mats: string[] }).mats.filter((m) => m !== 'glass'); };
afterAll(() => { number(picturesOf()); });

test.each(Object.keys(AREAS) as AreaName[])('%s: every surface has a number that fits into a byte', (id) => {
  const a = AREAS[id] as Area, green = a.season === 'summer', pictures = picturesOf(green, !!a.city, !!a.tropic && !a.sands, a.stuff ?? []), n = number(pictures, green, !!a.city), seen = new Set<number>(); expect(n).toBeGreaterThan(100); expect(n, 'surfaces on one map').toBeLessThanOrEqual(256);
  for (const s of Object.keys(SURF)) seen.add(surfaceId(s)); expect(seen.size).toBe(Object.keys(SURF).length);
  const wrong = new Set<string>(); for (const p of a.packs) { let l: string[]; try { l = named(green ? p + '_s' : p); } catch { continue; } for (const m of l) if (surfaceId(m) > 255) wrong.add(`${p}: ${m}`); }
  expect([...wrong]).toEqual([]);
});
