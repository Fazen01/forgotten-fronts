import { expect, test } from 'vitest';
import * as THREE from 'three';
import { sunDirection, WINTER_AFTERNOON } from '../src/render/Atmosphere';
import { firstSplit, shadowInSight } from '../src/render/Shadows';
import { Rng } from '../src/core/Rng';
test('a tree casts its shadow whenever that shadow can be seen, also when the tree itself is behind you', () => {
  const r = new Rng(4), sun = sunDirection(WINTER_AFTERNOON), cam = new THREE.PerspectiveCamera(74, 1.6, 0.08, 1400), m = new THREE.Matrix4(), fr = new THREE.Frustum(), p = new THREE.Vector3(), dir = new THREE.Vector3(); cam.rotation.order = 'YXZ'; let seen = 0, behind = 0, skipped = 0;
  for (let k = 0; k < 4000; k++) { cam.position.set(0, 1.7, 0); cam.rotation.set(r.range(-0.8, 0.4), r.range(0, 6.28), 0); cam.updateMatrixWorld(); fr.setFromProjectionMatrix(m.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); cam.getWorldDirection(dir); const x = r.range(-150, 150), z = r.range(-150, 150), h = r.range(8, 18), far = r.pick([60, 120]), got = shadowInSight(x, 0, z, h, h * 0.24, sun, { planes: fr.planes, at: cam.position, dir }, far); let vis = false, depth = 1e9;
    for (let i = 0; i < 60; i++) { const up = r.next() * h, w = r.range(-1, 1) * h * 0.15, along = (up / sun.y) * r.next(); p.set(x + w - sun.x * along, up - sun.y * along, z - sun.z * along); const d = p.clone().sub(cam.position).dot(dir); if (d < far && fr.containsPoint(p)) { vis = true; depth = Math.min(depth, d); } }
    if (vis) { seen++; expect(got, `tree at ${x.toFixed(0)}, ${z.toFixed(0)}`).toBeGreaterThanOrEqual(0); expect(got).toBeLessThanOrEqual(depth); if (dir.x * x + dir.z * z < -10) behind++; } else if (got < 0) skipped++; }
  expect(seen).toBeGreaterThan(400); expect(behind).toBeGreaterThan(5); expect(skipped).toBeGreaterThan(400); expect(firstSplit(0.08, 120)).toBeCloseTo(31.6, 0);
});
