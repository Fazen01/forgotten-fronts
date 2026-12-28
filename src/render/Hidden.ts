import * as THREE from 'three';
/** A town hides most of itself: from a street one sees two rows of houses, not the forty streets behind them. The graphics card would still work out every corner of those, so this finds out which things are completely behind closed houses, and they are not drawn.
 *  Round the eye lies a ring of narrow slices. In every slice each closed house leaves a mark: how far away it is and how high its top reaches. A thing is hidden only if in every slice it touches some house stands nearer and reaches higher. When in doubt it is drawn. */
export interface Block { /** Middle, and half its size along its own front and depth. */ x: number; z: number; hx: number; hz: number; cos: number; sin: number; top: number; /** One can go in: from nearer than this one sees through its windows, so it hides nothing. */ open?: number; /** Still standing? */ up?: () => boolean }
const BINS = 720, DEEP = 4, STEP = (2 * Math.PI) / BINS, FAR = 1e9;
export class Hidden {
  /** Off: everything is drawn, to compare. */ on = true; readonly blocks: Block[] = []; private dist = new Float32Array(BINS * DEEP); private rise = new Float32Array(BINS * DEEP); private used = new Uint8Array(BINS); private eye = new THREE.Vector3(FAR, FAR, FAR); private y = 0;
  add(b: Block) { this.blocks.push(b); this.eye.set(FAR, FAR, FAR); }
  forget() { this.eye.set(FAR, FAR, FAR); }
  /** Look round from here. True if anything had to be worked out again. */
  look(eye: THREE.Vector3) {
    if (!this.on || !this.blocks.length || this.eye.distanceToSquared(eye) < 1e-4) return false; this.eye.copy(eye); this.y = eye.y; this.used.fill(0); for (const b of this.blocks) if (!b.up || b.up()) this.mark(b); return true;
  }
  private mark(b: Block) {
    const dx = this.eye.x - b.x, dz = this.eye.z - b.z, ox = dx * b.cos - dz * b.sin, oz = dx * b.sin + dz * b.cos; const o = b.open ?? 0.3; if (Math.abs(ox) < b.hx + o && Math.abs(oz) < b.hz + o) return;
    // the angle it covers, seen from the eye
    const mid = Math.atan2(-dz, -dx); let lo = 0, hi = 0; for (const sx of [-1, 1]) for (const sz of [-1, 1]) { const x = b.x + sx * b.hx * b.cos + sz * b.hz * b.sin - this.eye.x, z = b.z - sx * b.hx * b.sin + sz * b.hz * b.cos - this.eye.z; let a = Math.atan2(z, x) - mid; if (a > Math.PI) a -= 2 * Math.PI; else if (a < -Math.PI) a += 2 * Math.PI; lo = Math.min(lo, a); hi = Math.max(hi, a); }
    const first = Math.ceil((mid + lo) / STEP), last = Math.floor((mid + hi) / STEP); if (last <= first) return; const h = b.top - this.y; let [a0, a1] = this.cut(b, ox, oz, first * STEP);
    for (let i = first; i < last; i++) { const [b0, b1] = this.cut(b, ox, oz, (i + 1) * STEP); // only slices it fills from edge to edge
      // looking up at the edge in front, or down over the edge at the back
      const d = h > 0 ? Math.max(a0, b0) : Math.max(a1, b1); if (d < FAR) this.put(((i % BINS) + BINS) % BINS, d, h > 0 ? h / d : h / Math.min(a1, b1)); a0 = b0; a1 = b1; }
  }
  /** Where a line of sight goes in and comes out. */
  private cut(b: Block, ox: number, oz: number, a: number): [number, number] { const c = Math.cos(a), s = Math.sin(a), x = c * b.cos - s * b.sin, z = c * b.sin + s * b.cos; let n = 0, f = FAR; for (const [o, d, h] of [[ox, x, b.hx], [oz, z, b.hz]] as const) { if (Math.abs(d) < 1e-9) { if (Math.abs(o) > h) return [FAR, FAR]; continue; } const p = (-h - o) / d, q = (h - o) / d; n = Math.max(n, Math.min(p, q)); f = Math.min(f, Math.max(p, q)); } return n <= f ? [n, f] : [FAR, FAR]; }
  private put(i: number, d: number, r: number) {
    const { dist, rise } = this, o = i * DEEP, n = this.used[i]; let worst = -1; for (let k = 0; k < n; k++) { if (dist[o + k] <= d && rise[o + k] >= r) return; if (dist[o + k] >= d && rise[o + k] <= r) { dist[o + k] = d; rise[o + k] = r; return; } if (worst < 0 || dist[o + k] > dist[o + worst]) worst = k; }
    if (n < DEEP) { dist[o + n] = d; rise[o + n] = r; this.used[i]++; } else if (d < dist[o + worst]) { dist[o + worst] = d; rise[o + worst] = r; }
  }
  /** Is a thing with this box round it out of sight? */
  hides(x0: number, x1: number, y1: number, z0: number, z1: number) {
    if (!this.on || !this.blocks.length) return false; const e = this.eye, nx = Math.max(x0 - e.x, 0, e.x - x1), nz = Math.max(z0 - e.z, 0, e.z - z1), near = Math.hypot(nx, nz); if (near < 2) return false; const h = y1 - this.y, r = h > 0 ? h / near : h / Math.hypot(Math.max(Math.abs(x0 - e.x), Math.abs(x1 - e.x)), Math.max(Math.abs(z0 - e.z), Math.abs(z1 - e.z)));
    const mid = Math.atan2((z0 + z1) / 2 - e.z, (x0 + x1) / 2 - e.x); let lo = 0, hi = 0; for (const x of [x0, x1]) for (const z of [z0, z1]) { let a = Math.atan2(z - e.z, x - e.x) - mid; if (a > Math.PI) a -= 2 * Math.PI; else if (a < -Math.PI) a += 2 * Math.PI; lo = Math.min(lo, a); hi = Math.max(hi, a); }
    for (let i = Math.floor((mid + lo) / STEP), l = Math.floor((mid + hi) / STEP); i <= l; i++) { const b = ((i % BINS) + BINS) % BINS, o = b * DEEP; let ok = false; for (let k = this.used[b] - 1; k >= 0 && !ok; k--) ok = this.dist[o + k] <= near && this.rise[o + k] >= r; if (!ok) return false; } return true;
  }
}
