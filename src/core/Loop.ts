export interface System {
  name: string;
  /** Simulation step, always the same dt. */
  fixed?(dt: number): void;
  /** Per rendered frame. alpha = how far we are between the last two fixed steps. */
  frame?(dt: number, alpha: number): void;
}
/** Fixed 60 Hz simulation with interpolated rendering: physics behaves the same on every PC. */
export class Loop {
  static readonly DT = 1 / 60;
  time = 0; tick = 0; alpha = 0; paused = false; timeScale = 1;
  readonly ms = new Map<string, number>(); /** The same for the last picture alone, ms. */ readonly spent = new Map<string, number>(); /** Steps of the battle in the last picture. */ steps = 0;
  /** Told at the start of every picture how long the one before took and how much of that was work, ms. */ watch: ((now: number, gap: number, work: number) => void) | null = null; private busy = 0;
  private acc = 0; private last = 0; private raf = 0; private systems: System[] = [];
  constructor(private maxSteps = 5) {}
  add<T extends System>(s: T): T { this.systems.push(s); return s; }
  remove(s: System) { this.systems = this.systems.filter((x) => x !== s); }
  /** Advance by a real-time delta. Exposed so tests can drive it without a browser. */
  advance(dt: number) {
    const real = Math.min(dt, 0.25); this.steps = 0; for (const k of this.spent.keys()) this.spent.set(k, 0);
    if (!this.paused) {
      this.acc += real * this.timeScale; let n = 0;
      while (this.acc >= Loop.DT - 1e-9) {
        if (n++ >= this.maxSteps) { this.acc = 0; break; } // too slow to keep up: drop time rather than spiral
        this.step(); this.acc -= Loop.DT;
      }
    }
    this.alpha = Math.max(0, this.acc) / Loop.DT;
    for (const s of this.systems) if (s.frame) this.timed(s.name, () => s.frame!(real, this.alpha));
  }
  step() { this.steps++; for (const s of this.systems) if (s.fixed) this.timed(s.name + ' (sim)', () => s.fixed!(Loop.DT)); this.time += Loop.DT; this.tick++; }
  private timed(k: string, fn: () => void) { const t = performance.now(); fn(); const d = performance.now() - t; this.spent.set(k, (this.spent.get(k) ?? 0) + d); const o = this.ms.get(k) ?? d, w = d < o * 0.3 ? 0.4 : 0.05; this.ms.set(k, o + (d - o) * w); }
  start() { this.last = performance.now(); const f = (t: number) => { this.raf = requestAnimationFrame(f); const dt = (t - this.last) / 1000; this.last = t; if (dt <= 0) return; this.watch?.(t, dt * 1000, this.busy); const from = performance.now(); this.advance(dt); this.busy = performance.now() - from; }; this.raf = requestAnimationFrame(f); }
  stop() { cancelAnimationFrame(this.raf); }
}
