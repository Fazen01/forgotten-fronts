/** What is known about the picture before this one. Counting and timing only, so that watching costs next to nothing. */
export interface Tick {
  /** Which picture. */ id: number;
  /** Milliseconds from the start of that picture to the start of this one, and how much of it the game itself was busy. */ gap: number; work: number;
  /** Part of the work that went into telling the graphics chip what to paint. */ draw: number;
  /** How often the battle was moved on, a sixtieth of a second each. */ steps: number; spent: ReadonlyMap<string, number>;
  /** Kinds of paint, pictures and shapes the graphics chip knows so far; the memory in use, MB (0 = this browser does not say). */ programs: number; textures: number; shapes: number; heap: number;
  /** The shadow picture of the whole map was painted again. */ shadow?: boolean;
}
/** One stop, as it is judged and written down. */
export interface Stop { ms: number; usual: number; work: number; draw: number; gpu: number | null; parts: Record<string, number>; programs: number; textures: number; shapes: number; freed: number; shadow: boolean; /** Other work of the page that lay in the way, and how long it took together. */ scripts: string[]; held: number }
const r1 = (v: number) => Math.round(v * 10) / 10;
/** The most expensive parts, dearest first. */
const top = (m: ReadonlyMap<string, number>, by = 1, n = 6, least = 0.3) => Object.fromEntries([...m].map(([k, v]) => [k, r1(v / by)] as const).filter(([, v]) => v >= least).sort((a, b) => b[1] - a[1]).slice(0, n));
/** The likely reason for a stop, in plain words. A first guess: the numbers beside it are what counts. */
export function why(s: Stop): string {
  const first = Object.entries(s.parts)[0], more = s.freed >= 8 ? `; the browser cleaned up ${Math.round(s.freed)} MB of memory` : '', chip = s.gpu !== null && s.gpu >= s.ms * 0.6;
  if (s.work >= Math.max(s.ms * 0.55, s.usual)) {
    if (first?.[0] === 'render' && s.draw >= s.work * 0.5) { if (s.programs > 0) return `something was painted for the first time (${s.programs} new kinds of paint)` + more; if (chip) return 'the graphics chip was too slow' + more; if (s.shadow) return 'the shadow picture of the whole map was painted again' + more; if (s.textures + s.shapes > 0) return `new things went to the graphics chip (${s.textures} pictures, ${s.shapes} shapes)` + more; return 'the processor, while handing the picture to the graphics chip' + more; }
    return `the processor: ${first?.[0] ?? 'the game'} ${first?.[1] ?? r1(s.work)} of ${r1(s.work)} ms` + more;
  }
  if (chip) return 'the graphics chip was too slow' + more;
  if (s.held >= s.ms * 0.3) return `work between two pictures: ${s.scripts.join(', ')}` + more;
  if (more) return 'the browser cleaned up its memory' + more.replace('; the browser cleaned up', ':');
  return s.gpu === null ? 'not the processor: the graphics chip (this browser does not tell its time) or something outside of the game' : 'probably not the game: the browser, Windows or another program';
}
const NOTES = 40, RING = 256, MERGE = 400, WAIT = 700, STRETCH = 20000, HALF = 30000, MOST = 900;
/**
 * Flight recorder. It looks at the time every picture took. When one took much longer than usual it writes down how long, what the game was busy with, what had just happened and where; the same when the game
 * runs slowly for a while. Every half minute it notes how fast it ran on the whole, so that maps can be compared.
 */
export class Recorder {
  /** Pictures a second, over the last half second. */ fps = 0;
  /** How long a picture takes when nothing is wrong, ms. */ usual = 17;
  /** The last stop, for the corner of the screen. */ last: { ms: number; at: number } | null = null;
  private notes: { t: number; what: string; n: number }[] = []; private gpus = new Float32Array(RING).fill(-1); private known = new Int32Array(RING).fill(-1);
  private was: Tick | null = null; private from = 0; private quiet = 0; private on = false; private shown = { n: 0, ms: 0 }; private lines = 0;
  private stop: { t: number; end: number; n: number; lost: number; ids: [number, number]; s: Stop; steps: number; scene: object; notes: string[] } | null = null;
  private second = { n: 0, ms: 0 }; private slow: Sum | null = null; private fine = 0; private half: Sum | null = null;
  /** scene() tells where you are and what is going on; keep() gets one line at a time. */
  constructor(private o: { scene(): object; keep(line: object): void }) {}
  /** Something that may be the reason for a stop. The same thing several times in a short while is one note. */
  note(what: string, t: number) { let i = this.notes.length - 1; while (i >= 0 && this.notes[i].what !== what) i--; const l = this.notes[i]; if (l && t - l.t < 250) { l.n++; l.t = t; return; } if (this.notes.length >= NOTES) this.notes.shift(); this.notes.push({ t, what, n: 1 }); }
  /** The graphics chip is done with a picture; its answer comes a few pictures late. */
  gpu(id: number, ms: number) { const i = id % RING; this.gpus[i] = ms; this.known[i] = id; for (const s of [this.slow, this.half]) if (s) { s.gpu += ms; s.gpus++; } }
  /** The browser reports work that lay between two pictures or held one up. */
  script(from: number, to: number, what: string) { const s = this.stop; if (!s || to < s.t - 30 || from > s.end + 30) return; s.s.held = Math.round(s.s.held + to - from); if (s.s.scripts.length < 3) s.s.scripts.push(what); }
  /** Call at the start of every picture. on = somebody is playing; menus, maps and hidden windows do not count. */
  picture(now: number, k: Tick, on: boolean) {
    const { shown } = this, was = this.was; this.was = k; shown.n++; shown.ms += k.gap; if (shown.ms >= 500) { this.fps = (1000 * shown.n) / shown.ms; shown.n = shown.ms = 0; }
    if (!on) { if (this.on) this.rest(); this.on = false; return; } if (!this.on) { this.on = true; this.quiet = now + 1000; this.from ||= now; } if (now < this.quiet || !was) return;
    const { gap } = k; if (this.stop && now - this.stop.end > WAIT) this.close();
    if (gap > Math.max(40, this.usual * 2)) this.halt(now, k, was); else this.usual += (Math.min(gap, this.usual * 2) - this.usual) * 0.02;
    (this.half ??= new Sum(now, this.o.scene())).add(k, this.usual); this.slow?.add(k, this.usual); if (this.half.ms >= HALF) this.endHalf();
    const s = this.second; s.n++; s.ms += gap; if (s.ms >= 1000) { const slow = s.n / s.ms < 0.045; s.n = s.ms = 0; this.fine = slow ? 0 : this.fine + 1; if (slow) this.slow ??= new Sum(now, this.o.scene()); if (this.slow && (this.fine >= 2 || this.slow.ms > STRETCH)) this.endSlow(); }
  }
  /** Write down what is still open: play is interrupted or over. */
  rest() { this.close(); this.endSlow(); if (this.half && this.half.ms > 4000) this.endHalf(); this.half = null; this.second.n = this.second.ms = 0; this.was = null; }
  private halt(now: number, k: Tick, was: Tick) {
    const t = now - k.gap, up = (a: number, b: number) => Math.max(0, a - b), q = this.stop, freed = up(was.heap, k.heap), p = [up(k.programs, was.programs), up(k.textures, was.textures), up(k.shapes, was.shapes)] as const; this.last = { ms: k.gap, at: now };
    if (q && t - q.end < MERGE) { q.n++; q.end = now; q.lost += k.gap - this.usual; q.ids[1] = k.id; const s = q.s; s.programs += p[0]; s.textures += p[1]; s.shapes += p[2]; s.freed += freed; s.shadow ||= !!k.shadow; if (k.gap > s.ms) { s.ms = r1(k.gap); s.work = r1(k.work); s.draw = r1(k.draw); s.parts = top(k.spent); q.steps = k.steps; } return; }
    this.close(); this.stop = { t, end: now, n: 1, lost: k.gap - this.usual, ids: [k.id, k.id], steps: k.steps, scene: this.o.scene(), notes: this.notes.filter((n) => n.t > t - 1500).map((n) => `${n.what}${n.n > 1 ? ` x${n.n}` : ''} (${n.t < t ? `${((t - n.t) / 1000).toFixed(1)} s before` : 'during'})`), s: { ms: r1(k.gap), usual: r1(this.usual), work: r1(k.work), draw: r1(k.draw), gpu: null, parts: top(k.spent), programs: p[0], textures: p[1], shapes: p[2], freed, shadow: !!k.shadow, scripts: [], held: 0 } };
  }
  private close() {
    const q = this.stop; if (!q) return; this.stop = null; let g = -1; for (let id = Math.max(0, q.ids[0] - 1); id <= q.ids[1] + 1; id++) if (this.known[id % RING] === id) g = Math.max(g, this.gpus[id % RING]); const s = q.s; s.gpu = g < 0 ? null : r1(g); s.freed = r1(s.freed);
    this.write({ k: 'stop', at: this.at(q.t), why: why(s), pictures: q.n, lost: r1(q.lost), ...s, steps: q.steps, before: q.notes, ...q.scene });
  }
  private endSlow() { const s = this.slow; this.slow = null; this.fine = 0; if (s && s.ms >= 1000) { const m = s.mean(); this.write({ k: 'slow', at: this.at(s.t), secs: r1(s.ms / 1000), why: m.gpu !== null && m.gpu >= m.ms * 0.72 ? 'the graphics chip' : m.work >= m.ms * 0.72 ? `the processor, most of all ${Object.keys(m.parts)[0]}` : m.gpu !== null && m.gpu + m.work >= m.ms * 0.72 ? `the processor (${m.work} ms) and the graphics chip (${m.gpu} ms) together` : m.gpu === null ? 'probably the graphics chip (this browser does not tell its time)' : 'neither the processor nor the graphics chip was busy all the time: something outside of the game', ...m, ...s.scene, then: this.o.scene() }); } }
  private endHalf() { const s = this.half!; this.half = null; this.write({ k: 'half', at: this.at(s.t), secs: r1(s.ms / 1000), ...s.mean(), low: s.low(), hiccups: s.hiccups, ...s.scene }); }
  /** Seconds since play began. */ private at(t: number) { return r1(Math.max(0, t - this.from) / 1000); }
  private write(l: object) { if (++this.lines < MOST) this.o.keep(l); else if (this.lines === MOST) this.o.keep({ k: 'full' }); }
}
/** Adds up a stretch of time. */
class Sum {
  n = 0; ms = 0; work = 0; draw = 0; gpu = 0; gpus = 0; /** Pictures that came one beat late. */ hiccups = 0; private parts = new Map<string, number>(); private all: number[] = [];
  constructor(readonly t: number, readonly scene: object) {}
  add(k: Tick, usual: number) { this.n++; this.ms += k.gap; this.work += k.work; this.draw += k.draw; if (k.gap > usual * 1.6) this.hiccups++; this.all.push(k.gap); for (const [a, v] of k.spent) this.parts.set(a, (this.parts.get(a) ?? 0) + v); }
  mean() { const { n } = this; return { fps: r1((1000 * n) / this.ms), ms: r1(this.ms / n), work: r1(this.work / n), draw: r1(this.draw / n), gpu: this.gpus ? r1(this.gpu / this.gpus) : null, parts: top(this.parts, n, 8, 0.1) }; }
  /** Pictures a second during the worst hundredth of the pictures. */
  low() { const a = this.all.sort((x, y) => y - x).slice(0, Math.max(1, Math.round(this.n / 100))); return r1((1000 * a.length) / a.reduce((x, y) => x + y, 0)); }
}
