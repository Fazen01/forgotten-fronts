import type { TestRange } from '../testrange/TestRange';
import { Recorder } from '../core/Recorder';
import { GpuClock } from '../render/GpuClock';
import type { Front } from './fronts';
import { store } from './settings';
/** The game itself writes the log, into the folder lag/ beside it. On the web page there is nobody to write it, and nothing is sent anywhere. */
const HOME = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
const two = (n: number) => String(n).padStart(2, '0'), stamp = (d: Date) => `${d.getFullYear()}-${two(d.getMonth() + 1)}-${two(d.getDate())}_${two(d.getHours())}-${two(d.getMinutes())}-${two(d.getSeconds())}`;
type Memory = { memory?: { usedJSHeapSize: number } };
/** Watches how fast the game runs. Gives back the text for the corner of the screen. */
export function watchLag(game: TestRange, front: Front, playing: () => boolean): () => string {
  const { stage: st, loop, assets } = game, gl = st.gl, info = gl.info, mem = performance as unknown as Memory, now = () => performance.now(), begun = new Date(), file = `${stamp(begun)}_${front.id}.jsonl`; let lines: string[] = [], id = 0, was = '', scale = 1, sent = false;
  const keep = (l: object) => { if (HOME && lines.length < 2000) lines.push(JSON.stringify(l)); }, rec = new Recorder({ scene: () => game.counts(), keep });
  // ---------------------------------------------------------------- the file
  const head = () => { const c = gl.getContext(), x = c.getExtension('WEBGL_debug_renderer_info'); return { k: 'start', v: 1, when: begun.toString(), map: front.id, name: front.name, quality: game.quality, each: game.size, bots: game.wits, look: store.get('oldlook', 0) ? 'old' : 'new', woods: store.get('oldjungle', 0) ? 'old' : 'new', hands: store.get('oldhands', 0) ? 'old' : 'new', window: `${innerWidth}x${innerHeight}`, dots: devicePixelRatio, cores: navigator.hardwareConcurrency, used: game.second && game.second.state !== 'gone' ? 2 : 1, chip: x ? c.getParameter(x.UNMASKED_RENDERER_WEBGL) : '', chipTime: clock?.works ?? false, browser: navigator.userAgent, loaded: Math.round(game.stats.loadMs) }; };
  const send = (bye = false) => { if (!lines.length) return; const body = (sent ? '' : JSON.stringify(head()) + '\n') + lines.join('\n') + '\n', to = `/lag?file=${file}`; lines = []; sent = true; if (bye) navigator.sendBeacon(to, body); else void fetch(to, { method: 'POST', body, keepalive: body.length < 60000 }).catch(() => {}); };
  const clock = HOME ? new GpuClock(gl.getContext() as WebGL2RenderingContext, (n, ms) => rec.gpu(n, ms)) : null;
  if (HOME) { setInterval(() => send(), 5000); addEventListener('pagehide', () => { rec.rest(); send(true); }); }
  // ---------------------------------------------------------------- every picture
  loop.watch = (t, gap, work) => {
    const on = playing(), before = id++; st.clock = on ? clock : null; if (clock) { clock.poll(); clock.id = id; }
    if (st.pipe.scale !== scale) { rec.note(`sharpness ${scale.toFixed(2)} to ${st.pipe.scale.toFixed(2)}`, t); scale = st.pipe.scale; } const s = `${game.state}, ${game.kit?.cur.id ?? ''}${document.body.classList.contains('scoped') ? ', scope' : ''}`; if (s !== was) { rec.note(`you: ${s}`, t); was = s; }
    aiming(t, on); rec.picture(t, { id: before, gap, work, draw: st.drew, steps: loop.steps, spent: loop.spent, programs: info.programs?.length ?? 0, textures: info.memory.textures, shapes: info.memory.geometries, heap: mem.memory ? mem.memory.usedJSHeapSize / 1048576 : 0, shadow: st.shaded }, on);
  };
  // ---------------------------------------------------------------- the gun does not come up to the eye, although the button is down
  let since = 0, down = 0, why = '', lost = 0, up = 0; const aiming = (t: number, on: boolean) => {
    const i = game.input, g = game.kit?.gun, b = game.player.body, end = () => { if (down && t - down > 250) keep({ k: 'aim', at: rec.at(t), ms: Math.round(t - down), why, gun: game.kit?.cur.id, pos: [b.pos.x, b.pos.y, b.pos.z].map((v) => Math.round(v * 10) / 10) }); down = 0; };
    if (i.lost !== lost) { lost = i.lost; if (on) keep({ k: 'aim', at: rec.at(t), ms: 0, why: 'the browser lost the button, the game took it back' }); }
    if (!on || !i.right) { if (since && on && t - since < 220) keep({ k: 'aim', at: rec.at(t), ms: Math.round(t - since), why: 'the button was down only for a moment' }); if (since) up = t; since = 0; end(); return; } if (!since) { since = t; if (up && t - up < 220) keep({ k: 'aim', at: rec.at(t), ms: Math.round(t - up), why: 'the button came up for a moment' }); }
    if (t - since < 450 || (g && g.aim > 0.6)) return end(); if (!down) { down = t; why = !i.down('aim') ? 'the game does not see the button' : !g ? 'no gun in the hands' : b.climbing ? 'on a ladder' : b.vaulting ? 'climbing over something' : b.sprinting ? 'running' : g.act ? `the gun is busy: ${g.act.name}, ${g.rounds} rounds` : g.def.heavy ? 'too heavy without a rest' : 'no reason found'; }
  };
  // ---------------------------------------------------------------- what may be the reason
  const far = (p: { x: number; z: number }) => { const q = game.player.body.pos, d = Math.hypot(p.x - q.x, p.z - q.z); return d < 15 ? 'close by' : d < 60 ? 'near' : 'far away'; }, note = (s: string) => rec.note(s, now());
  game.blasts.events.on('blast', (b) => note(`blast ${b.kind ?? ''} ${far(b.at)}`)); game.broken.events.on('collapse', (e) => note(`${e.def.name} falls down ${far(e.at)}`)); game.broken.events.on('state', (e) => note(`${e.piece.s.def.name} breaks`)); game.timber.events.on('fell', () => note('a tree falls'));
  const w = game.war; if (w) { w.events.on('died', (e) => note(e.who.you ? 'you fall' : 'a soldier falls')); w.events.on('born', () => note('a soldier comes in')); }
  const { manager } = assets, start = manager.itemStart.bind(manager), end = manager.itemEnd.bind(manager); manager.itemStart = (u) => { note(`fetches ${u}`); start(u); }; manager.itemEnd = (u) => { note(`got ${u}`); end(u); };
  addEventListener('focus', () => note('the window is in front again')); addEventListener('blur', () => note('another window came to the front')); addEventListener('resize', () => note('the window changed its size'));
  addEventListener('error', (e) => keep({ k: 'error', text: `${e.message} ${e.filename}:${e.lineno}` })); addEventListener('unhandledrejection', (e) => keep({ k: 'error', text: String((e.reason as Error)?.stack ?? e.reason).slice(0, 600) }));
  /* Chrome tells which piece of work held up a picture. The pictures themselves are timed above, so only the rest counts. */
  type Long = PerformanceEntry & { scripts?: { invoker: string; invokerType: string; duration: number; startTime: number; sourceFunctionName: string }[] }; if (HOME && PerformanceObserver.supportedEntryTypes?.includes('long-animation-frame')) new PerformanceObserver((l) => { for (const e of l.getEntries() as Long[]) for (const s of e.scripts ?? []) if (s.duration > 8 && !/requestAnimationFrame|FrameRequestCallback/.test(s.invoker)) rec.script(s.startTime, s.startTime + s.duration, `${s.invoker || s.invokerType}${s.sourceFunctionName ? ` (${s.sourceFunctionName})` : ''} ${Math.round(s.duration)} ms`); }).observe({ type: 'long-animation-frame' });
  return () => `${Math.round(rec.fps)} fps${rec.last && now() - rec.last.at < 3000 ? `   stop ${Math.round(rec.last.ms)} ms` : ''}`;
}
