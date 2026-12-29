// @ts-expect-error runs in Node
import { MessageChannel as Channel, Worker as Thread, isMainThread, parentPort, receiveMessageOnPort, workerData } from 'node:worker_threads';
import { Twin } from '../../src/second/Twin';
import type { Port } from '../../src/second/Second';
import type { ToFirst, ToSecond } from '../../src/second/wire';
/** A real second core for battles without pictures: the same Twin as in the browser, on a thread of Node. In the game there are about 16 ms from step to step; here the first core waits for the second instead, so that the answers come as late as they would in the game. */
export const second = !isMainThread;
interface Wire { postMessage(m: unknown, own?: unknown[]): void; on(e: string, f: (m: never) => void): void }
/** What runs on the second thread. */
export function serve() { const me = (workerData as { port: Wire }).port, turn = new Channel() as { port1: Wire; port2: Wire }; let due = false; const wake = () => { if (due || !twin.busy) return; due = true; turn.port2.postMessage(0); }, safe = (f: () => void) => { try { f(); wake(); } catch (e) { twin.trouble(e); } }, twin = new Twin((m, own) => me.postMessage(m, own), wake); turn.port1.on('message', () => { due = false; safe(() => twin.work(4)); }); me.on('message', (m: ToSecond) => safe(() => twin.take(m))); void parentPort; }
export class Line implements Port {
  private take: (m: ToFirst) => void = () => {}; private w: { terminate(): void; on(e: string, f: (e: Error) => void): void }; private port: Wire; /** Milliseconds the first core spends on what comes back. */ spent = 0; steps = 0; private done = 0;
  constructor(file: string) { const c = new Channel() as { port1: Wire; port2: Wire }; this.port = c.port1; this.w = new Thread(new URL(file), { workerData: { port: c.port2 }, transferList: [c.port2] }); }
  post(m: ToSecond, own: ArrayBuffer[]) { if (m instanceof ArrayBuffer) this.steps++; this.port.postMessage(m, own); }
  hear(m: (m: ToFirst) => void, broke: (why: string) => void) { this.take = m; this.w.on('error', (e) => broke(e.message)); }
  stop() { this.w.terminate(); }
  /** Take in what has come. */
  private get() { const t = performance.now(), r = receiveMessageOnPort(this.port) as { message: ToFirst } | undefined; if (!r) return false; if (r.message.k === 'done') this.done++; this.take(r.message); this.spent += performance.now() - t; return true; }
  /** Wait until it has answered this step, and as long as it is still looking for ways, but no longer than there would be time for in the game. */
  rest(pending: () => number, most: number) { const end = performance.now() + most; for (;;) { while (this.get()); if ((this.done >= this.steps && !pending()) || performance.now() > end) return; } }
  /** Until its world stands. */
  async ready(ok: () => boolean) { for (let i = 0; i < 6000 && !ok(); i++) { await new Promise((f) => setTimeout(f, 10)); while (this.get()); } }
}
