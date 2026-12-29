import { expect, test } from 'vitest';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { readFileSync, readdirSync } from 'node:fs';
import { AREAS, type Area } from '../src/testrange/areas';
import { Heightfield } from '../src/physics/Heightfield';
import { number, picturesOf, surfaceName } from '../src/render/Surfaces';
import { StructureModel } from '../src/render/Breakables';

const open = (f: string) => readFileSync('public/assets/models/' + f + '.ffm') as Uint8Array & { toString(how: string, a?: number, b?: number): string; readUInt32LE(at: number): number };
/** What each file of models holds. */
const files = new Map<string, Set<string>>(); for (const f of readdirSync('public/assets/models') as string[]) if (f.endsWith('.ffm')) { const b = open(f.slice(0, -4)); if (b.toString('latin1', 0, 4) === 'FFM1') files.set(f.slice(0, -4), new Set((JSON.parse(b.toString('utf8', 8, 8 + b.readUInt32LE(4))).structures as { id?: string; name?: string }[]).map((s) => s.id ?? s.name!))); }
/** Takes whatever a map does with it. */
const anything = (): unknown => new Proxy(function () { /* nothing */ }, { get: (_, k) => (k === Symbol.toPrimitive ? () => 0 : k === Symbol.iterator ? function* () { /* nothing */ } : k === 'then' ? undefined : anything()), apply: () => anything(), construct: () => anything() as object });
/** Left out on purpose. */
const KNOWN: Record<string, string[]> = { viipuri: ['cart'] };
/** Surfaces that the first maps show in a plain colour, looked at and left like that: on the map in the rain and in its quarter, on the island of palms, on the frozen tram. */
const PLAIN: Record<string, string[]> = { viipuri: ['tar', 'hay', 'birch', 'ballast', 'shingle'], kortteli: ['tar'], saari: ['shingle', 'tar'], guadalcanal: ['shingle', 'tar'], stalingrad: ['signs3'] };

/** The other tests know every model there is, but the game only loads the files and the pictures a map names: a thing from another file would silently be missing, a surface without a picture would be bare. One part of `of` looks after every `of`-th map. */
export const nothingLost = (part: number, of: number) => test.each((Object.entries(AREAS) as unknown as [string, Area][]).filter((_, i) => i % of === part))('everything that stands on %s is in the files it loads', (id, a) => {
  const green = a.season === 'summer', packs = a.packs.map((p) => (green && files.has(p + '_s') ? p + '_s' : p)), have = new Set<string>(); for (const p of packs) { expect(files.has(p), `${id}: ${p}`).toBe(true); for (const n of files.get(p)!) have.add(n); }
  const town = a.town?.() ?? null, hf = town ? town.hf : a.field ? a.field() : Heightfield.build(385, 384, a.ground!, a.surface), lost = new Set<string>(), on = new Set<string>(), bare = new Set<string>();
  const game = new Proxy({ hf, town, place: (n: string) => { const m = n.split('@')[0] /* painted in another colour */; if (have.has(m)) { on.add(m); return anything(); } lost.add(m); return null; } } as Record<string | symbol, unknown>, { get: (t, k) => (k in t ? t[k] : anything()) });
  a.build(game as never, hf); expect([...lost].filter((n) => !KNOWN[id]?.includes(n)), 'missing').toEqual([]);
  const n = number(picturesOf(green, !!a.city, !!a.tropic && !a.sands, a.stuff ?? []), green, !!a.city);
  for (const p of packs) if ([...files.get(p)!].some((k) => on.has(k))) { const b = open(p); for (const [k, m] of StructureModel.read(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) as ArrayBuffer, green)) if (on.has(k)) for (const q of m.parts) if (q.set !== 'glass') { const S = q.geo.getAttribute('surf').array; for (let i = 0; i < S.length; i += 4) if (S[i] >= n && !PLAIN[id]?.includes(surfaceName(S[i]))) bare.add(`${k}: ${surfaceName(S[i])}`); } }
  expect([...bare], 'without a picture').toEqual([]);
}, 180000);
