import { describe, expect, it } from 'vitest';
import { Ambience, DRYLAND, RAINFOREST } from '../src/audio/Ambience';
import type { AudioEngine } from '../src/audio/AudioEngine';
/** Stands in for the loudspeakers: remembers what runs and what was played. */
const ears = (names: string[]) => { const e = { names: new Set(names), on: new Set<{ name: string; pitch: number; volume: number }>(), played: [] as string[], ready: true, has: (n: string) => e.names.has(n), play: (n: string) => { e.played.push(n); }, loop: (name: string, _at: unknown, o: { pitch?: number; volume?: number }) => { const l = { name, pitch: o.pitch ?? 1, volume: o.volume ?? 1 }; e.on.add(l); return { set: (q: { volume?: number }) => { l.volume = q.volume ?? l.volume; }, stop: () => { e.on.delete(l); } }; } }; return e; };
const run = (a: Ambience, sec: number, ear = { x: 0, y: 0, z: 0 }) => { for (let i = 0; i < sec * 10; i++) a.frame(0.1, false, ear); }, heard = (e: ReturnType<typeof ears>) => [...e.on].filter((l) => l.volume > 0).map((l) => l.name).sort();
describe('nature sounds', () => {
  it('a jungle and a desert have their own insects and birds, but only with the new sounds', () => {
    for (const n of [RAINFOREST, DRYLAND]) {
      const e = ears([]), a = new Ambience(e as unknown as AudioEngine); a.summer = true; a.nature = n; a.perch = () => ({ x: 5, y: 5, z: 5 }); run(a, 90); expect(heard(e)).toEqual(['insects', 'wind']); expect(e.played.length).toBeGreaterThan(4); expect(e.played).not.toContain(n.song);
      e.names.add(n.bugs); e.names.add(n.song); e.played = []; run(a, 90); expect(heard(e)).toEqual([...n.speeds.map(() => n.bugs), 'wind'].sort()); expect(e.played.length).toBeGreaterThan(2); expect(new Set(e.played)).toEqual(new Set([n.song]));
      e.names.clear(); e.played = []; run(a, 30); expect(heard(e)).toEqual(['insects', 'wind']);
    }
  });
  it('water that belongs to one set of sounds falls silent with the other', () => {
    const e = ears([]), a = new Ambience(e as unknown as AudioEngine), p = [{ x: 3, y: 0, z: 0 }]; let fresh = false; a.add('river', p, 38, 5, 0.5, () => !fresh); a.add('surf', p, 75, 9, 0.45, () => fresh); run(a, 5); expect(heard(e)).toEqual(['river', 'wind']); fresh = true; run(a, 5); expect(heard(e)).toEqual(['surf', 'wind']); run(a, 5, { x: 100, y: 0, z: 0 }); expect(heard(e)).toEqual(['wind']);
  });
});
