import { expect, test } from 'vitest';
import { Player } from '../src/player/Player';
import type { Input } from '../src/core/Input';
import { DT, world } from './world';
test('hold Ctrl to crouch, Z to lie down and to get up again', async () => {
  const ph = await world(), held = new Set<string>(), hit = new Set<string>(), at = { x: 0, y: 0, z: 0 }, input = { down: (a: string) => held.has(a), pressed: (a: string) => hit.has(a), axis: () => 0 } as unknown as Input, p = new Player(ph, at), run = (n = 30) => { for (let i = 0; i < n; i++) { p.step(DT, input, false); hit.clear(); ph.fixed(DT); } return p.body.stance; };
  expect(run()).toBe('stand'); held.add('crouch'); expect(run()).toBe('crouch'); held.delete('crouch'); expect(run()).toBe('stand'); hit.add('prone'); expect(run()).toBe('prone'); held.add('crouch'); expect(run()).toBe('crouch'); held.delete('crouch'); expect(run()).toBe('stand'); hit.add('prone'); run(); hit.add('prone'); expect(run()).toBe('stand');
});
