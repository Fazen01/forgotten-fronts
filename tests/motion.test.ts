import { expect, test } from 'vitest';
import * as THREE from 'three';
import { Motion, type BodyState, type Holding } from '../src/weapons/Motion';
// @ts-expect-error Node is only used by tests.
import { existsSync } from 'node:fs';
import { RENEWED } from '../src/weapons/Armoury';
import { setOf, THROWS, WEAPONS } from '../src/weapons/defs';
import { SETTINGS } from '../src/ui/settings';
const still: BodyState = { speed: 0, stride: 0, sprint: false, air: false, low: false, rested: false, yaw: 0, pitch: 0, off: { yaw: 0, pitch: 0 }, lean: 0, wall: 0, trigger: false, fov: 74, side: 0, ahead: 0, rise: 0 };
const rifle: Holding = { kind: 'rifle', base: null, ads: { p: new THREE.Vector3(0, 0.03, 0.05), q: new THREE.Quaternion() }, eye: 0.3, scope: null, aim: 0, busy: false, fov: 55 };
/** One of every state after the other, the way a player moves: the weapon may hurry, but never jump. */
const play = (fps: number, see: (M: THREE.Matrix4, t: number, s: BodyState, h: Holding) => void) => {
  const m = new Motion(), M = new THREE.Matrix4(), cam = new THREE.Quaternion(), dt = 1 / fps; let stride = 0, aim = 0;
  for (let t = 0; t < 12; t += dt) {
    const s = { ...still }; if (t > 1 && t < 9) s.speed = 4.2; if (t > 3 && t < 5) { s.speed = 6.4; s.sprint = true; } s.ahead = s.speed; if (t > 6 && t < 6.7) { s.air = true; s.rise = 3.4 - (t - 6) * 9.8; } if (t > 7 && t < 8) { s.yaw = 5 * dt; s.pitch = -2 * dt; s.side = 4; s.ahead = 0; } if (t > 9.5) s.low = true;
    stride += s.air ? 0 : s.speed * dt; s.stride = stride; aim = Math.min(1, Math.max(0, aim + (t > 8.4 && t < 9.4 ? 1 : -1) * dt / 0.22)); const h = { ...rifle, aim }; m.place(M, dt, cam, s, h); see(M, t, s, h);
  }
};
test('the weapon never jumps, at any frame rate', () => {
  for (const fps of [30, 60, 144]) {
    let was: THREE.Matrix4 | null = null; const p = new THREE.Vector3(), q = new THREE.Quaternion(), p0 = new THREE.Vector3(), q0 = new THREE.Quaternion(), s = new THREE.Vector3(); let far = 0, turn = 0, at = '';
    play(fps, (M, t) => { M.decompose(p, q, s); if (was) { const d = p.distanceTo(p0) * fps, a = q.angleTo(q0) * fps * 57.3; if (d > far) { far = d; at = t.toFixed(2); } turn = Math.max(turn, a); } was = M; p0.copy(p); q0.copy(q); });
    expect(far, `fastest move ${far.toFixed(2)} m/s at ${at} s with ${fps} pictures`).toBeLessThan(1.9); expect(turn).toBeLessThan(400);
  }
});
test('the frame rate does not change how it moves', () => {
  const run = (fps: number) => { const out: THREE.Vector3[] = []; let k = 0; play(fps, (M, t) => { if (t >= k * 0.25) { out.push(new THREE.Vector3().setFromMatrixPosition(M)); k++; } }); return out; }; const a = run(60), b = run(120); a.forEach((v, i) => expect(v.distanceTo(b[i]), `at ${i / 4} s`).toBeLessThan(0.012));
});
test('aimed, the sights stand exactly where the shot goes, however you move', () => {
  const m = new Motion(), M = new THREE.Matrix4(), s: BodyState = { ...still, speed: 4, stride: 3, ahead: 3, side: -3, yaw: 0.05, lean: 0.5, off: { yaw: 0.03, pitch: -0.02 }, fov: 55 }; for (const roll of [0, 0.06]) for (let i = 0; i < 90; i++) { s.stride += 0.07; const cam = new THREE.Quaternion().setFromEuler(new THREE.Euler(0.2, 1, roll, 'YXZ')); m.place(M, 1 / 60, cam, s, { ...rifle, aim: 1 });
    const rear = rifle.ads!.p.clone().applyMatrix4(M), line = new THREE.Vector3(0, 0, -1).transformDirection(M), shot = new THREE.Vector3(0, 0, -1).applyEuler(new THREE.Euler(0.2 - 0.02, 1.03, 0, 'YXZ')).applyQuaternion(cam.clone().invert()); expect(line.angleTo(shot)).toBeLessThan(1e-4); expect(rear.clone().normalize().angleTo(shot)).toBeLessThan(1e-4); }
});
test('every weapon, throwable and pair of arms has the new look, with all its pictures, and it is the standard', () => {
  const sets = new Set([...Object.keys(WEAPONS), ...Object.keys(THROWS)].map((id) => setOf(id))); for (const n of [...sets, 'arms_fi', 'arms_su', 'arms_fi44', 'arms_su44', 'arms_us', 'arms_us44', 'arms_jp', 'arms_de', 'arms_de44', 'arms_cn', 'arms_uk45']) { expect(RENEWED.has(n), n).toBe(true); for (const f of ['.glb', '_color.webp', '_normal.webp', '_orm.webp']) expect(existsSync('public/assets/guns_new/' + n + f), n + f).toBe(true); }
  const row = SETTINGS.flatMap((g) => g.rows).find((r) => r.key === 'oldhands')!; expect(row.d).toBe(0); expect('options' in row && row.options).toEqual([[0, 'New'], [1, 'Old']]);
});
