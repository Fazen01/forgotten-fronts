import * as THREE from 'three';
import type { V3 } from '../core/math';
import { Pyre } from './Pyre';
/** A signal fire. Whoever takes the place lights it: a column of smoke climbs over the mountains, so that everybody on the map sees it. After a while it has burnt down. */
export class Beacon {
  static readonly BURNS = 70; private pyre: Pyre; /** Its crackling, while it burns. */ sound: { stop(): void } | null = null; private since = -1; private left = -1;
  constructor(readonly id: string, readonly at: V3, sun: THREE.Vector3, tex: THREE.Texture, wind: { x: number; z: number }, size = 1) { const p = (this.pyre = new Pyre(sun)); for (const k of [0.95, 0.7]) p.column({ x: at.x, y: at.y + 0.9, z: at.z }, 74, k * size, 0.42); p.fire(at, 0.62 * size, 1.35 * size); p.finish(tex, wind); p.group.visible = false; }
  get group() { return this.pyre.group; }
  get burning() { return this.since >= 0 && this.left < 0; }
  light() { if (this.since < 0) this.pyre.rise.value = 0; this.since = 0; this.left = -1; this.pyre.group.visible = true; }
  /** The fire dies and the smoke drifts away. now = as if it had never burnt. */
  out(now = false) { if (this.since < 0) return; if (now) { this.since = -1; this.pyre.group.visible = false; } else if (this.left < 0) this.left = 9; }
  frame(dt: number) { if (this.since < 0) return; this.since += dt; const p = this.pyre; p.frame(dt); p.rise.value = Math.min(90, p.rise.value + dt * 7.5); if (this.left < 0 && this.since > Beacon.BURNS) this.left = 9; if (this.left >= 0) { this.left -= dt; if (this.left < 0) { this.since = -1; p.group.visible = false; return; } } p.on.value = this.left < 0 ? Math.min(1, this.since / 1.6) : this.left / 9; }
}
