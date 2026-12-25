import { expect, test } from 'vitest';
import { Blaze } from '../src/render/Blaze';
const DT = 1 / 60, A = { x: 0, y: 1, z: 0 }, B = { x: 30, y: 1, z: 0 };
/** Brightness of every picture while the given fires burn. */
const run = (b: Blaze, s: number, fires: (t: number) => [typeof A, number, number][]) => Array.from({ length: Math.round(s * 60) }, (_, i) => { for (const f of fires(i * DT)) b.add(...f); return b.step(DT); });
test('a burning wreck glows steadily: it never goes dark and never jumps', () => { const b = new Blaze(); run(b, 3, () => [[A, 15, 12]]); const l = run(b, 20, () => [[A, 15, 12]]); expect(Math.min(...l)).toBeGreaterThan(12); expect(Math.max(...l)).toBeLessThan(18); for (let i = 1; i < l.length; i++) expect(Math.abs(l[i] - l[i - 1])).toBeLessThan(0.35); });
test('the glow dies down with the fire and goes out', () => { const b = new Blaze(); run(b, 3, () => [[A, 15, 12]]); const l = run(b, 7, (t) => [[A, 15 * (1 - t / 7), 12]]); expect(l.at(-1)!).toBeLessThan(2); expect(run(b, 3, () => []).at(-1)).toBe(0); });
test('the light moves to another fire only after it has gone out here', () => { const b = new Blaze(); run(b, 3, () => [[A, 15, 12]]); let was = b.at.x, moved = 0; for (let i = 0; i < 240; i++) { b.add(A, 15, 80); b.add(B, 15, 5); const before = b.level; b.step(DT); if (Math.abs(b.at.x - was) > 1) { moved++; expect(before).toBeLessThan(0.4); } was = b.at.x; } expect(moved).toBe(1); expect(b.level).toBeGreaterThan(12); });
test('two fires about as near do not take the light from each other', () => { const b = new Blaze(); run(b, 2, () => [[A, 15, 10]]); const l = run(b, 6, (t) => [[A, 15, 10 + Math.sin(t * 3)], [B, 15, 10 - Math.sin(t * 3)]]); expect(b.at.x).toBeLessThan(1); expect(Math.min(...l)).toBeGreaterThan(12); });
