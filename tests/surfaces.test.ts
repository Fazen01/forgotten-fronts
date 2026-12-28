import { afterAll, expect, test } from 'vitest';
// @ts-expect-error node
import { readFileSync } from 'node:fs';
import { number, picturesOf, surfaceId, surfaceName, SURF } from '../src/render/Surfaces';
import { StructureModel } from '../src/render/Breakables';
import { huertgen } from '../src/maps/huertgen';
import { bigwood } from '../src/maps/bigwood';
import { greatwall } from '../src/maps/greatwall';
import { bigwall } from '../src/maps/bigwall';
import { kholm } from '../src/maps/kholm';
import { bigkholm } from '../src/maps/bigkholm';
import { wadi } from '../src/maps/wadi';
import { bigwadi } from '../src/maps/bigwadi';
import { bocage } from '../src/maps/bocage';
import { AREAS, type Area, type AreaName } from '../src/testrange/areas';

afterAll(() => { number(picturesOf()); });

test.each(Object.keys(AREAS) as AreaName[])('%s: every surface has a number that fits into a byte', (id) => {
  const a = AREAS[id] as Area, green = a.season === 'summer', pictures = picturesOf(green, !!a.city, !!a.tropic && !a.sands, a.stuff ?? []), n = number(pictures, green, !!a.city), seen = new Set<number>(); expect(n).toBeGreaterThan(100); expect(n, 'surfaces on one map').toBeLessThanOrEqual(256);
  for (let i = 0; i < n; i++) { expect(surfaceId(surfaceName(i))).toBe(i); seen.add(i); } /* those with a picture each have their own number, the rest none that belongs to another */ expect(seen.size).toBe(n); for (const s of Object.keys(SURF)) if (surfaceId(s) < n) expect(surfaceName(surfaceId(s))).toBe(s);
});

/** What stands on these maps shows only surfaces that the map has a picture for. */
const PLACES = { huertgen, bigwood, greatwall, bigwall, kholm, bigkholm, wadi, bigwadi, bocage } as unknown as Record<string, () => { things: { items: { n: string }[] } }>;
test.each(Object.keys(PLACES))('%s: a picture for every surface that is to be seen', (id) => {
  const a = AREAS[id as AreaName] as Area, green = a.season === 'summer', n = number(picturesOf(green, !!a.city, !!a.tropic, a.stuff ?? []), green, !!a.city), on = new Set(PLACES[id]().things.items.map((t) => t.n)), bare = new Set<string>();
  for (const p of a.packs) { let b: Uint8Array; try { b = readFileSync(`public/assets/models/${green ? p + '_s' : p}.ffm`) as Uint8Array; } catch { continue; } for (const [k, m] of StructureModel.read(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer, green)) if (on.has(k)) for (const q of m.parts) if (q.set !== 'glass') { const S = q.geo.getAttribute('surf').array; for (let i = 0; i < S.length; i += 4) if (S[i] >= n) bare.add(`${k}: ${surfaceName(S[i])}`); } }
  expect([...bare]).toEqual([]);
}, 60000);

test('the surfaces of a map fit into what every graphics chip has room for', () => {
  const src = readFileSync('src/render/Surfaces.ts', 'utf8') as string; expect(Object.keys(SURF).length, 'there are more than fit, so this matters').toBeGreaterThan(256); expect(src).toMatch(/\bN = 256 /); expect(src).toContain('order.slice(0, N)');
});
