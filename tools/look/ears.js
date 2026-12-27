// How does a loud battle sound? Records seconds of it without speakers and sends the same recording through different last stages: is anything cut off at the top, how hard is it squeezed?
// const E = await import('/tools/look/ears.js'); await E.record(12); await E.judge({ old: E.OLD, now: E.NOW }, [0.1, 0.5, 0.8])
import { finish } from '/src/audio/AudioEngine.ts';
const ff = window.ff, RATE = 48000; export let raw = null;
/** The bare mixture of a battle with me shooting in it: before volume, compressor and limiter. */
export async function record(sec = 12, fire = true) {
  const A = ff.audio, off = new OfflineAudioContext(2, RATE * sec, RATE), was = window.AudioContext; Object.defineProperty(off, 'state', { get: () => 'running' }); window.AudioContext = function () { return off; }; A.ctx = null; A.voices = []; A.loops.clear(); A.start(); window.AudioContext = was;
  A.duck.disconnect(); A.duck.connect(off.destination); A.buses.ui.disconnect(); A.buses.ui.connect(off.destination); let n = 0; ff.botsOn = true; ff.loop.paused = false;
  for (let k = 0; k < sec * 60; k++) void off.suspend(Math.ceil((k / 60) * 375) / 375).then(() => { if (ff.war?.you) ff.war.you.hp = 1e6; if (fire && k % 90 === 20) ff.input.press('Mouse0'); if (k % 90 === 75) ff.input.release('Mouse0'); if (fire && k % 300 === 80) { ff.input.press('KeyR'); } if (k % 300 === 85) ff.input.release('KeyR'); ff.loop.advance(1 / 60); n++; void off.resume(); });
  const p0 = A.played; raw = await off.startRendering(); ff.input.release('Mouse0'); let top = 0; for (let c = 0; c < 2; c++) for (const v of raw.getChannelData(c)) top = Math.max(top, Math.abs(v)); return { steps: n, sounds: A.played - p0, loudest: +top.toFixed(2) };
}
export const OLD = (c, v) => { const g = c.createGain(), k = c.createDynamicsCompressor(); g.gain.value = v; k.threshold.value = -14; k.ratio.value = 5; k.attack.value = 0.002; k.release.value = 0.18; g.connect(k); return [g, k]; };
export async function through(make, v, times = 1) { const c = new OfflineAudioContext(2, raw.length, RATE), s = c.createBufferSource(), g = c.createGain(); s.buffer = raw; g.gain.value = times; const [a, z] = make(c, v); s.connect(g); g.connect(a); z.connect(c.destination); s.start(); return c.startRendering(); }
export const NOW = (c, v) => { const e = finish(c, v); return [e.into, e.out]; };
const W = 480, rms = (d, a) => { let s = 0; for (let i = a; i < a + W; i++) s += d[i] * d[i]; return Math.sqrt(s / W); };
/** late: how much later the sound comes, ms. cut: thousandths of the moments (10 ms) in which the speakers are asked for more than they have. loud: the whole battle, dB. gain: dB in ordinary moments, atLoudest in the loudest ones; squeeze: how far apart the gain is in the course of the battle, dB. */
export async function judge(kinds, vols, times = 1) {
  const L = raw.getChannelData(0), out = {}; for (const k in kinds) for (const v of vols) { const d = (await through(kinds[k], v, times)).getChannelData(0); let best = 0, lag = 0; const from = Math.floor(L.length * 0.3); for (let q = 0; q <= 1300; q += 4) { let s = 0; for (let i = 0; i < 60000; i += 3) s += L[from + i] * d[from + i + q]; if (s > best) { best = s; lag = q; } }
    let cut = 0, peak = 0, n = 0, all = 0; const g = [], top = []; for (let i = 1400; i + W < d.length; i += W) { let t = 0; for (let j = i; j < i + W; j++) t = Math.max(t, Math.abs(d[j])); if (t > 1) cut++; peak = Math.max(peak, t); n++; const a = rms(L, i - lag), b = rms(d, i); all += b * b; if (a > 0.004) { const G = 20 * Math.log10(b / a); g.push(G); if (a > 0.5) top.push(G); } }
    g.sort((a, b) => a - b); const at = (q) => g[Math.floor((g.length - 1) * q)]; out[`${k} ${Math.round(v * 100)} %`] = { late: +(lag / 48).toFixed(1), cut: Math.round((1000 * cut) / n), peak: +peak.toFixed(2), loud: +(10 * Math.log10(all / n)).toFixed(1), gain: +at(0.95).toFixed(1), atLoudest: +(top.reduce((a, b) => a + b, 0) / top.length).toFixed(1), squeeze: +(at(0.95) - at(0.05)).toFixed(1) }; } return out;
}
