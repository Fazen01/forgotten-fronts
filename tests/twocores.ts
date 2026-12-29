import { Twin } from '../src/second/Twin';
import type { Port } from '../src/second/Second';
import type { ToFirst, ToSecond } from '../src/second/wire';
/** The second core for the tests: it lives on the same core, but everything goes to and fro as it would between two, copied and handed over, and it comes back so many steps late. */
export class Near implements Port {
  readonly twin: Twin; private back: (m: ToFirst) => void = () => {}; private broke: (why: string) => void = () => {}; private out: { t: number; m: ToFirst }[] = []; private t = 0; stopped = false; /** It takes everything in and says nothing any more. */ deaf = false; /** Milliseconds of its own work. */ spent = 0; bytes = 0;
  constructor(public late = 1) { this.twin = new Twin((m, own) => { this.out.push({ t: this.t, m: structuredClone(m, { transfer: own }) }); }, () => {}); }
  post(m: ToSecond, own: ArrayBuffer[]) { if (this.stopped) throw new Error('nobody there'); for (const b of own) this.bytes += b.byteLength; const c = structuredClone(m, { transfer: own }); const t = performance.now(); try { this.twin.take(c); } catch (e) { this.twin.trouble(e); } this.spent += performance.now() - t; }
  hear(m: (m: ToFirst) => void, broke: (why: string) => void) { this.back = m; this.broke = broke; }
  stop() { this.stopped = true; }
  crash(why = 'crash') { this.broke(why); }
  /** One step later: it works, and what it said long enough ago arrives. */
  turn(ms = 4) { if (this.stopped) return; this.t++; const t = performance.now(); if (this.twin.busy) try { this.twin.work(ms); } catch (e) { this.twin.trouble(e); } this.spent += performance.now() - t; while (this.out.length && this.out[0].t <= this.t - this.late) { const { m } = this.out.shift()!; if (!this.deaf) this.back(m); } }
  /** Until everything that has been said is done. */
  async idle(most = 4000) { for (let i = 0; i < most; i++) { await new Promise((f) => setTimeout(f, 0)); this.turn(20); if (!this.twin.busy && !this.out.length && !this.asleep) return; } throw new Error('it never got done'); }
  /** Its world is not there yet. */ get asleep() { return !!(this.twin as unknown as { early: unknown }).early; }
}
