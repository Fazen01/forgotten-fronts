import * as THREE from 'three';
import type { Physics } from '../physics/Physics';
import { SOLID, Layer } from '../physics/Physics';
import type { Nation } from '../weapons/defs';
import type { V3 } from '../core/math';
import type { Region } from '../physics/Destruction';
import { within } from '../render/Under';
import type { Ground } from './Fall';
import { Man } from './Man';
import { MenKit, LODS } from './MenKit';
/** Everybody on the field, alive or not. Picks how finely each one is drawn and tidies up the dead. */
export class Men {
  readonly group = new THREE.Group(); readonly kit = new MenKit(); readonly fallen: Man[] = []; /** How many dead stay on the field. */ keep = 16; private ground: Ground; private turn = 0; /** The camera that draws the shadow picture of the whole map; people are left out of it because they move. */ mapCam: THREE.Camera | null = null;
  constructor(ph: Physics) { this.group.name = 'soldiers'; this.group.userData.still = true; /* their bones carry them, the bodies themselves stay where they are: see Stage.place */ const t = ph.terrain; const height = (x: number, z: number) => (t ? t.height(x, z) : 0), sink = (x: number, z: number) => t?.snow?.sink(x, z) ?? 0, hit: Ground['hit'] = (o, d, max) => ph.cast(o, d, max, SOLID & ~Layer.Terrain); this.ground = { height, hit, sink, lying: { height: (x, z) => height(x, z) - Men.bed(sink(x, z)), hit } }; }
  /** How deep a body lies in snow of this depth. */
  static bed(sink: number) { return Math.min(0.1, sink * 0.55); }
  async spawn(nation: Nation, cls: string, gun: string) { const model = await this.kit.model(nation, cls, gun); return this.dress(new Man(model, this.kit.rest, this.ground)); }
  /** Another one just like him, for when this one stays lying on the ground. */
  again(m: Man) { return this.dress(new Man(m.model, this.kit.rest, this.ground)); }
  /** A foot, knee or body came down on the ground. */ onFoot: Man['onFoot'] = null; onFloor: Man['onFloor'] = null; onLie: ((m: Man, still: boolean) => void) | null = null;
  private dress(m: Man) { const g = m.mesh; m.onFoot = (...a) => this.onFoot?.(...a); m.onFloor = (...a) => this.onFloor?.(...a); this.group.add(g); g.visible = false; let n = Infinity; g.onBeforeShadow = (_r, _o, _c, cam) => { if (cam === this.mapCam) { n = g.geometry.drawRange.count; g.geometry.setDrawRange(0, 0); } }; g.onAfterShadow = (_r, _o, _c, cam) => { if (cam === this.mapCam) g.geometry.setDrawRange(0, n); }; return m; }
  /** He stays where he fell. */
  bury(m: Man) { this.fallen.push(m); while (this.fallen.length > this.keep) this.remove(this.fallen.shift()!); }
  remove(m: Man) { m.mesh.removeFromParent(); m.sk.dispose(); const i = this.fallen.indexOf(m); if (i >= 0) this.fallen.splice(i, 1); }
  /** Choose detail by how big he looks on the screen. Returns 0 for drawn finely, up to 2 for a few pixels. */
  detail(m: Man, x: number, y: number, z: number, cam: THREE.PerspectiveCamera) { const c = cam.position, d = Math.hypot(x - c.x, y - c.y, z - c.z) * Math.tan((cam.fov * Math.PI) / 360) * 1.33, l = d < (m.level === 0 ? 9.5 : 8.5) ? 0 : d < (m.level <= 1 ? 40 : 36) ? 1 : LODS - 1; if (l !== m.level || m.mesh.geometry !== m.model.lods[l]) { m.level = l; m.mesh.geometry = m.model.lods[l]; } return l; }
  /** Should he be posed anew this frame? Small and far away men move at half or a quarter of the rate. */
  due(m: Man, i: number) { return m.level < 2 || (this.turn + i) % 2 === 0; }
  frame(dt: number, cam: THREE.PerspectiveCamera) { this.turn++; for (const m of this.fallen) { m.dead += dt; const p = m.p[0]; this.detail(m, p.x, p.y, p.z, cam); if (m.fall?.step(dt)) m.write(); if (m.laid < 2 && m.fall) { if (!m.laid && p.y - this.ground.height(p.x, p.z) < 0.32) { m.laid = 1; this.onLie?.(m, false); } if (m.laid && m.fall.asleep) { m.laid = 2; this.onLie?.(m, true); } } } }
  /** Something was destroyed here: whoever lay on it falls further. */
  loosen(r: Region, ph: Physics) { for (const m of this.fallen) { const p = m.p[0]; if (m.fall?.asleep && within(r, p.x, p.z) && !ph.cast({ x: p.x, y: p.y + 0.1, z: p.z }, { x: 0, y: -1, z: 0 }, 0.6, SOLID)) { m.fall.wake(); m.laid = 0; } } }
  /** Explosions throw the dead about too. */
  blast(at: V3, reach: number, speed: number) { for (const m of this.fallen) { const p = m.p[0]; if (Math.hypot(p.x - at.x, p.y - at.y, p.z - at.z) < reach + 1) { m.fall?.shove(at, reach, speed); if (m.fall && !m.fall.asleep) m.laid = 0; } } }
}
