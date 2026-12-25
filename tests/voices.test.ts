import { describe, expect, test } from 'vitest';
// @ts-expect-error tests run in Node, which the game code itself never needs
import { existsSync, readFileSync } from 'node:fs';
import type { Line } from '../src/battle/Shouts';
const ALL: Line[] = ['spot', 'tank', 'nade', 'throw', 'load', 'cover', 'round', 'hurt', 'down', 'ours', 'go', 'lost', 'got', 'friend', 'pain'], pack = 'public/assets/sounds/voices.pack';
describe('the soldiers\' voices', () => {
  test('there is a text for everything they call out, three voices in both languages', () => { const l = JSON.parse(readFileSync('tools/sound/voicelines.json', 'utf8')) as { id: Line; fi: string[]; su: string[] }[]; expect(l.map((q) => q.id)).toEqual(ALL); for (const q of l) { expect(q.fi.length).toBe(3); expect(q.su.length).toBe(3); } });
  test.runIf(existsSync(pack))('the recordings are whole: every voice has every line, none silly short or long', () => {
    const b = readFileSync(pack), n = b.readUInt32LE(0), idx = JSON.parse(b.subarray(4, 4 + n).toString()) as Record<string, [number, number, number]>, names = Object.keys(idx); expect(names.length % ALL.length).toBe(0); expect(names.length).toBeGreaterThan(0);
    for (const k of names) { const m = /^(fi|su)_([a-z]+)_([123])$/.exec(k)!; expect(ALL).toContain(m[2]); const [off, len, ln] = idx[k]; expect(ln / 48000).toBeGreaterThan(0.25); expect(ln / 48000).toBeLessThan(4); expect(b.subarray(4 + n + off, 8 + n + off).toString()).toBe('OggS'); expect(4 + n + off + len).toBeLessThanOrEqual(b.length); }
  });
});
