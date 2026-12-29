import { Twin } from './Twin';
import type { ToSecond } from './wire';
/** What the browser starts on the second core. Long work goes on between two messages, so that the next step is answered first. */
const me = self as unknown as { postMessage(m: unknown, own: ArrayBuffer[]): void; onmessage: ((e: MessageEvent<ToSecond>) => void) | null }, turn = new MessageChannel(); let due = false;
const wake = () => { if (due || !twin.busy) return; due = true; turn.port2.postMessage(0); }, safe = (f: () => void) => { try { f(); wake(); } catch (e) { twin.trouble(e); } }, twin = new Twin((m, own) => me.postMessage(m, own), wake);
turn.port1.onmessage = () => { due = false; safe(() => twin.work(4)); }; me.onmessage = (e) => safe(() => twin.take(e.data));
