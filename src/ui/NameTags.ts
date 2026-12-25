import * as THREE from 'three';
import { clamp01, damp, lerp } from '../core/math';
import type { TestRange } from '../testrange/TestRange';
interface Tag { el: HTMLElement; /** Width of the word, and how far it is pushed up to stay clear of another name. */ w: number; up: number; /** How visible it is now. */ k: number; seen: boolean; shown: boolean }
/** How strong a name is: full close by, fainter far away, faint through walls only when someone is really near. d counts as shorter when you look through a scope. */
export const strength = (d: number, seen: boolean) => (seen ? (d > 190 ? 0 : lerp(1, 0.6, clamp01((d - 25) / 120)) * clamp01((190 - d) / 30)) : d < 28 ? 0.4 : 0);
/** Names that would cover each other are stacked: whoever is nearest keeps the place, the others move up. Boxes are middle x, bottom y, width; returns how far up each one goes. */
export function stack(list: readonly { x: number; y: number; w: number; d: number }[], h: number) {
  const up = list.map(() => 0), order = list.map((_, i) => i).sort((a, b) => list[a].d - list[b].d), done: number[] = []; for (const i of order) { const p = list[i]; for (let again = true, n = 0; again && n < 24; n++) { again = false; for (const j of done) { const q = list[j], top = q.y - up[j]; if (Math.abs(p.x - q.x) < (p.w + q.w) / 2 + 4 && Math.abs(p.y - up[i] - top) < h - 0.01) { up[i] = p.y - top + h; again = true; } } } done.push(i); } return up;
}
/** Highest place on the screen for a name, as -1..1. */
const TOP = 0.93;
/** Names over the heads of your own side. Enemies never get one, so no name means enemy. */
export class NameTags {
  private tags = new Map<number, Tag>(); private v = new THREE.Vector3(); private v2 = new THREE.Vector3(); private tick = 0;
  constructor(private g: TestRange, private root: HTMLElement) {}
  frame(dt: number, al: number) {
    const { g, v } = this, cam = g.stage.cam, mates = g.mates, near = Math.tan((cam.fov * Math.PI) / 360) / Math.tan(0.64), w = innerWidth, h = innerHeight; this.tick++; const list: { t: Tag; x: number; y: number; w: number; d: number; s: number }[] = [];
    for (const [id, t] of this.tags) if (!mates.some((b) => b.a.id === id)) { t.el.remove(); this.tags.delete(id); }
    mates.forEach((b, i) => {
      let t = this.tags.get(b.a.id); if (!t) { const el = document.createElement('span'); el.textContent = b.name; this.root.append(el); this.tags.set(b.a.id, (t = { el, w: el.offsetWidth, up: 0, k: 0, seen: false, shown: true })); }
      const e = b.a.body.eyePos(al), d = Math.hypot(e.x - cam.position.x, e.y - cam.position.y, e.z - cam.position.z); if ((this.tick + i * 3) % 14 === 0) t.seen = g.inSight(e) || (d < 40 && g.inSight({ x: b.a.body.pos.x, y: (b.a.body.pos.y + e.y) / 2, z: b.a.body.pos.z }));
      const p = b.a.body.pos, low = d < 14 ? this.v2.set(p.x, p.y + 0.3, p.z).project(cam) : null, inside = low !== null && low.z < 1 && Math.abs(low.x) < 1.05 && low.y < 1.05; v.set(e.x, e.y + 0.42, e.z).project(cam); const y0 = v.y; if (low && v.z < 1 && y0 > TOP && low.y < TOP) v.y = TOP; /* he stands so close that his head is above the picture: the name stays at the upper edge */ const on = !b.down && v.z < 1 && Math.abs(v.x) < 1.05 && (Math.abs(v.y) < 1.05 || (inside && y0 > -1)), aimed = g.aimedAt === b; t.k = on ? damp(t.k, aimed ? 1 : strength(d * near, t.seen), 9, dt) : 0; const shown = t.k > 0.02; if (shown !== t.shown) { t.shown = shown; t.el.style.display = shown ? '' : 'none'; } if (!shown) { t.up = 0; return; }
      if (!t.w) t.w = t.el.offsetWidth; const s = lerp(1, 0.8, clamp01((d * near - 15) / 110)); list.push({ t, x: (v.x * 0.5 + 0.5) * w, y: (0.5 - v.y * 0.5) * h, w: t.w * s, d, s }); });
    const ups = stack(list, 17), downs = list.some((o, i) => o.y - ups[i] < 20) ? stack(list.map((o) => ({ ...o, y: -o.y })), 17) : ups; ups.forEach((go, i) => { const { t, x, y, s } = list[i], up = y - go < 20 ? -downs[i] : go; /* no room above: move down instead */ t.up = damp(t.up, up, 12, dt); t.el.classList.toggle('up', t.up > 3); t.el.style.opacity = t.k.toFixed(2); t.el.style.transform = `translate(${x.toFixed(1)}px, ${(y - t.up).toFixed(1)}px) translate(-50%, -100%) scale(${s.toFixed(3)})`; });
  }
}
