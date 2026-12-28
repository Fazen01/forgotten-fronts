import './menu.css';
import logo from './logo.svg?raw';
import { button, el, svg } from './el';
import { ALL, FLAG, FRONTS, LANDS, TESTS, type Front } from './fronts';
import SHEETS from './sheets.json';
import { BOTS, LEVEL, MODE, SETTINGS, onSetting, sizesOf, store, type Choice, type Slider } from './settings';
const pic = (f: Front, small = false) => `assets/menu/${f.id}${small ? '_s' : ''}.avif`;
/** Where the names on the little map go, so that none covers another or a flag: right or left of its mark, a little higher or lower if need be. Places in dots of a map 560 wide. */
export function labels(marks: [string, number, number][], wide = 560): { left: boolean; down: number }[] {
  type Box = [number, number, number, number]; const put: Box[] = marks.map(([, x, y]) => [x - 11, y - 11, x + 11, y + 11]), over = (a: Box, b: Box) => Math.max(0, Math.min(a[2], b[2]) - Math.max(a[0], b[0])) * Math.max(0, Math.min(a[3], b[3]) - Math.max(a[1], b[1]));
  return marks.map(([name, x, y], i) => { const w = name.length * 7.6; let best = { left: false, down: 0 }, low = 1e9, at: Box = [0, 0, 0, 0]; for (const down of [0, 17, -17, 26, -26]) for (const left of x > wide * 0.7 ? [true, false] : [false, true]) { const b: Box = [left ? x - 15 - w : x + 15, y - 9 + down, left ? x - 15 : x + 15 + w, y + 9 + down]; let bad = Math.abs(down) * 0.4 + Math.max(0, -b[0]) * 20 + Math.max(0, b[2] - wide) * 20; put.forEach((q, k) => { if (k !== i) bad += over(b, q); }); if (bad < low - 1e-6) { low = bad; best = { left, down }; at = b; } } put.push(at); return best; });
}
/** The map seen from above, with its flags, to look at while everything loads. */
function plan(f: Front) {
  const s = (SHEETS as unknown as Record<string, { box: number[]; posts: [string, number, number, number][] } | undefined>)[f.id]; if (!s) return null; const [x0, z0, x1, z1] = s.box, i = el('img'), box = el('figure', 'plan', i); i.src = `assets/maps/${f.id}_s.avif`; i.alt = ''; i.decoding = 'async'; box.style.setProperty('--r', String((x1 - x0) / (z1 - z0))); let n = 0;
  const spots = labels(s.posts.map(([name, x, z]) => [name, ((x - x0) / (x1 - x0)) * 560, ((z - z0) / (z1 - z0)) * 376])); let k = 0;
  for (const [name, x, z, point] of s.posts) { const a = (x - x0) / (x1 - x0), spot = spots[k++], m = el('span', point ? 'mark' : 'mark camp', el('b', '', point ? 'ABCDEFGH'[n++] : ''), el('i', '', name)); m.classList.toggle('left', spot.left); (m.lastElementChild as HTMLElement).style.marginTop = `${spot.down}px`; m.style.left = `${a * 100}%`; m.style.top = `${((z - z0) / (z1 - z0)) * 100}%`; box.append(m); } return box;
}
/** What the game puts on the pause page. */
export interface Pause { /** The words on the first button. */ go: string; title: string; under: string; on(): void; /** Side and class, where there is no battle to choose them for. */ extra?: HTMLElement }
type Page = 'home' | 'maps' | 'tests' | 'settings' | 'controls' | 'load' | 'pause' | 'sorry';
const KEYS: [string, [string, string][]][] = [
  ['Moving', [['W A S D', 'Walk'], ['Shift', 'Sprint'], ['Space', 'Jump, climb'], ['C', 'Crouch'], ['Z', 'Lie down'], ['Q E', 'Lean'], ['W S', 'Up and down a ladder']]],
  ['Fighting', [['Left mouse', 'Shoot'], ['Right mouse', 'Aim'], ['Shift', 'Hold your breath, aiming'], ['R', 'Reload'], ['1 to 5', 'Weapon, also the wheel'], ['G', 'Quick grenade'], ['V', 'Hit, bayonet'], ['F', 'Ammunition, own mine']]],
  ['Tanks and trucks', [['F', 'In and out'], ['1 2 3', 'Shells, machine gun'], ['Right mouse', 'Gun sight'], ['B', 'View from the hatch'], ['Space', 'Brake']]],
  ['Battle', [['M', 'Map'], ['Tab', 'Score'], ['K', 'Change class'], ['Esc', 'Pause']]],
  ['Compare and test', [['L', 'Sky and light, New or Old'], ['J', 'Jungle and summer forest, New or Old'], ['Y', 'Hands and guns, New or Old'], ['N', 'Sounds, New or Old'], ['P', 'Show where bots walk'], ['F3', 'Frame rate; once more: all numbers']]],
];
const TIPS = ['Stand near a flag until yours hangs at the top.', 'Everyone who falls has to be replaced. The side that runs out of soldiers first has lost.', 'The side with the most flags wears the other one down.', 'M opens the map. It shows the flags and where your team is.', 'A machine gun is steady when you lie down or rest it on something.', 'Lean round a corner with Q and E.', 'Hold Shift while you aim to hold your breath.', 'Trees and bushes hide you. The enemy cannot see through them.', 'Walls stop some bullets, but not all of them.', 'Stand at a pile of ammunition boxes and press F to fill up.', 'Press F beside a fallen soldier to take some ammunition.', 'Your rifle kills with one hit in the body. In the settings you can choose two, as the enemy needs.', 'Submachine guns are for short distances.', 'Climb through a window with Space.', 'K changes your class.'], DRIVE = ['Press F at a tank or a truck to get in.', 'Get out in time: nobody survives a destroyed tank.', 'A truck takes teammates along. Stop beside them.', 'In a tank, 1 and 2 choose the shell and 3 the machine gun.'];
/** Two quiet sounds: a key for every choice, a stamp for Play. */
let ear: AudioContext | null = null;
const knock = (deep = false) => { const v = store.get('sound', 50) / 100; if (!v) return; try { const c = (ear ??= new AudioContext()), t = c.currentTime, out = c.createGain(), o = c.createOscillator(), g = c.createGain(), n = c.createBufferSource(), b = c.createBuffer(1, 1400, c.sampleRate), d = b.getChannelData(0), f = c.createBiquadFilter(), len = deep ? 0.16 : 0.045; if (c.state === 'suspended') void c.resume(); for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length) ** 5; out.gain.value = v * v * (deep ? 0.34 : 0.12); out.connect(c.destination); o.frequency.setValueAtTime(deep ? 130 : 210, t); o.frequency.exponentialRampToValueAtTime(deep ? 52 : 120, t + len); g.gain.setValueAtTime(1, t); g.gain.exponentialRampToValueAtTime(0.001, t + len); o.connect(g).connect(out); o.start(t); o.stop(t + len); n.buffer = b; f.type = 'bandpass'; f.frequency.value = deep ? 900 : 2300; n.connect(f).connect(out); n.start(t); } catch { /* no sound, no harm */ } };
/** A row with a few words to choose from. */
export function choice(c: Choice): HTMLElement {
  const box = el('div', 'choose'), show = () => { const v = store.get(c.key, c.d); [...box.children].forEach((b, i) => b.setAttribute('aria-pressed', String(c.options[i][0] === v))); };
  box.setAttribute('role', 'group'); box.setAttribute('aria-label', c.label); for (const [v, text] of c.options) box.append(button('', () => { knock(); store.set(c.key, v); }, text)); onSetting((k) => { if (k === c.key) show(); }); show();
  return el('div', 'row', el('div', 'what', el('span', '', c.label), ...(c.about ? [el('small', '', c.about)] : [])), box);
}
function slider(s: Slider): HTMLElement {
  const e = el('input'), out = el('output'), show = () => { const v = store.get(s.key, s.d); e.value = String(v); out.textContent = s.text(v); e.style.setProperty('--f', `${((v - s.min) / (s.max - s.min)) * 100}%`); };
  e.type = 'range'; e.min = String(s.min); e.max = String(s.max); e.step = String(s.step); e.addEventListener('input', () => store.set(s.key, Number(e.value))); onSetting((k) => { if (k === s.key) show(); }); show(); return el('label', 'row', el('div', 'what', el('span', '', s.label)), el('div', 'slide', e, out));
}
const settingRow = (r: Choice | Slider) => ('options' in r ? choice(r) : slider(r));
/** The start page, the pause page and the loading page. It knows nothing about the game itself: play() is told which place was chosen, and only then anything is loaded. */
export class Menu {
  /** Somebody pressed Play. */ play: (f: Front) => void = () => {};
  private at: Page = 'home'; private back: Page = 'home'; private pages = new Map<Page, HTMLElement>(); private shots = el('div', 'shots'); private picked: Record<'maps' | 'tests', Front>; private paused: Pause | null = null; private bar = el('i'); private step = el('span'); private part = el('b'); private tip = el('p', 'tip'); private tips = 0;
  constructor(readonly root: HTMLElement) {
    const last = store.word('place', FRONTS[1].id); this.picked = { maps: FRONTS.find((f) => f.id === last) ?? FRONTS[1], tests: TESTS.find((f) => f.id === last) ?? TESTS[0] };
    root.replaceChildren(this.shots, el('div', 'shade')); addEventListener('keydown', (e) => this.key(e)); addEventListener('popstate', () => location.reload());
  }
  /** Off the screen, so that the game can be seen. */
  hide() { this.root.classList.add('gone'); this.shots.replaceChildren(); clearInterval(this.tips); }
  get open() { return !this.root.classList.contains('gone'); }
  private build(p: Page): HTMLElement { return p === 'home' ? this.home() : p === 'maps' || p === 'tests' ? this.list(p) : p === 'settings' ? this.settings() : p === 'controls' ? this.controls() : p === 'load' ? this.loading() : el('section'); }
  show(p: Page) {
    let e = this.pages.get(p); if (!e) { e = this.build(p); this.pages.set(p, e); this.root.append(e); } this.at = p; this.root.dataset.at = p; this.root.classList.remove('gone'); for (const [k, q] of this.pages) q.hidden = k !== p; const f = p === 'maps' || p === 'tests' ? this.picked[p] : this.picked.maps; if (!this.paused && p !== 'load') this.picture(f); if (p !== 'load') clearInterval(this.tips);
    e.scrollTop = 0; (e.querySelector<HTMLElement>('[data-first]') ?? this.root).focus({ preventScroll: true });
  }
  private picture(f: Front) { const src = pic(f), now = this.shots.lastElementChild as HTMLImageElement | null; this.root.style.setProperty('--tone', f.tone); if (now?.dataset.id === f.id) return; const i = el('img'); i.dataset.id = f.id; i.alt = ''; i.decoding = 'async'; i.onload = () => { i.classList.add('on'); setTimeout(() => { while (this.shots.firstElementChild !== i && this.shots.contains(i)) this.shots.firstElementChild!.remove(); }, 750); }; i.src = src; this.shots.append(i); }
  private head(title: string, to: () => Page) { const b = button('back', () => { knock(); this.show(to()); }, el('kbd', '', 'Esc'), 'Back'); return el('header', '', el('h1', '', title), b); }
  private leaveTo(): Page { return this.paused ? 'pause' : this.back; }
  private home() {
    const go = (p: Page) => () => { knock(); this.back = 'home'; this.show(p); }, first = button('big', go('maps'), 'Play'); first.dataset.first = ''; const mark = svg(logo); mark.setAttribute('class', 'logo'); mark.setAttribute('role', 'img');
    return el('section', 'home', el('h1', '', mark), el('nav', '', first, button('', go('tests'), 'Test places'), button('', go('settings'), 'Settings'), button('', go('controls'), 'Controls')), el('p', 'credit', 'Voices made with elevenlabs.io'));
  }
  /** One page for the real maps and one for the test places: a picture, a few words, and the battle as you want it. Nothing is loaded until Play. */
  private list(p: 'maps' | 'tests') {
    const all = p === 'maps' ? FRONTS : TESTS, name = el('h2'), when = el('p', 'when'), about = el('p', 'about'), facts = el('dl'), set = el('div', 'set'), strip = el('div', 'strip'), play = button('go', () => { knock(true); this.start(this.picked[p]); }, 'Play'), cards = all.map((f) => { const i = el('img'); i.src = pic(f, true); i.alt = ''; i.loading = 'lazy'; const b = button('card', () => { if (this.picked[p] === f) return; knock(); pick(f); }, i, el('span', '', f.name.replace(' (big)', '')), el('small', '', f.test ? '' : String(f.year))); if (f.name.endsWith(' (big)')) b.append(el('b', '', 'Big')); /* cut off at the end of the name nobody would see it */ b.title = f.name; b.dataset.id = f.id; b.addEventListener('dblclick', () => this.start(f)); return b; });
    const side = (f: Front) => { const box = el('div', 'choose sides'), show = () => [...box.children].forEach((b, i) => b.setAttribute('aria-pressed', String(i === (store.get('nation', 0) ? 1 : 0)))); f.sides.forEach((n, i) => box.append(button('', () => { knock(); store.set('nation', i); show(); }, svg(FLAG[n]), LANDS[n].name))); show(); return el('div', 'row', el('div', 'what', el('span', '', 'Your side')), box); };
    const pick = (f: Front) => {
      this.picked[p] = f; name.textContent = f.name; when.textContent = f.when; about.textContent = f.about; const fact = (a: string, b: string) => el('div', '', el('dt', '', a), el('dd', '', b)); facts.replaceChildren(...(f.flags ? [fact('Flags', String(f.flags))] : []), fact('Vehicles', f.ways));
      set.replaceChildren(side(f), ...(f.flags ? [choice({ ...MODE, about: undefined }), el('p', 'note', MODE.about!), choice(LEVEL), choice({ key: 'size.' + f.id, label: 'Soldiers', about: 'per side', d: f.crowd, options: sizesOf(f).filter((n) => n <= Math.max(18, f.crowd)).map((n) => [n, String(n)] as const) }), choice({ ...BOTS, about: undefined }), el('p', 'note', BOTS.about!)] : [el('p', 'calm', 'No battle here. Look around as long as you like.')]), play); cards.forEach((b) => { const on = b.dataset.id === f.id; b.setAttribute('aria-pressed', String(on)); if (on) b.scrollIntoView({ block: 'nearest', inline: 'nearest' }); }); if (this.at === p) this.picture(f);
    };
    this.step1[p] = (d) => pick(all[(all.indexOf(this.picked[p]) + d + all.length) % all.length]); play.dataset.first = ''; strip.style.setProperty('--n', String(all.length)); strip.append(...cards); const s = el('section', 'maps', this.head(p === 'maps' ? 'Choose a map' : 'Test places', () => 'home'), el('div', 'words', name, when, about, facts), set, strip); pick(this.picked[p]); return s;
  }
  private step1: Partial<Record<Page, (d: number) => void>> = {};
  private settings() { return el('section', 'settings', this.head('Settings', () => this.leaveTo()), el('div', 'groups', ...SETTINGS.map((g) => el('div', 'group', el('h2', '', g.title), ...g.rows.map(settingRow))))); }
  private controls() { return el('section', 'controls', this.head('Controls', () => this.leaveTo()), el('div', 'groups', ...KEYS.map(([t, l]) => el('div', 'group', el('h2', '', t), el('dl', '', ...l.map(([k, w]) => el('div', '', el('dt', '', ...(/mouse|to/.test(k) ? [k] : k.split(' ')).map((x) => el('kbd', '', x))), el('dd', '', w)))))))); }
  private loading() { return el('section', 'load', el('div', '', el('h2'), el('p', 'when')), this.tip, el('div', 'track', this.bar), el('div', 'state', this.step, this.part)); }
  private start(f: Front) { store.setWord('place', f.id); this.play(f); }
  /** The loading page of this place. */
  load(f: Front) {
    this.picked[f.test ? 'tests' : 'maps'] = f; this.picture(f); this.show('load'); const map = plan(f); if (map) this.pages.get('load')!.prepend(map); const [h, w] = this.pages.get('load')!.querySelectorAll<HTMLElement>('h2, .when'); h.textContent = f.name; w.textContent = f.when; const l = f.flags ? [...TIPS, ...(f.ways === 'None' ? [] : DRIVE)] : ['Look around as long as you like. Nobody shoots here.', ...TIPS.slice(5)]; let i = Math.floor(Math.random() * l.length); const next = () => { this.tip.textContent = l[i++ % l.length]; }; next(); this.tips = window.setInterval(next, 5500); this.progress(0, 'Fetching the game');
  }
  progress(f: number, what: string) { this.bar.style.transform = `scaleX(${f})`; this.step.textContent = what; this.part.textContent = `${Math.round(f * 100)} %`; }
  /** Something went wrong: say so, and offer the way back. */
  fail(e: unknown) { console.error(e); const s = el('section', 'sorry', el('h2', '', 'This map could not be loaded'), el('p', '', e instanceof Error ? e.message : String(e)), button('go', () => location.reload(), 'Try again'), button('', () => this.quit(), 'Back to the menu')); this.pages.get('sorry')?.remove(); this.pages.set('sorry', s); this.root.append(s); this.show('sorry'); }
  /** The game stands still, or has not begun. */
  pause(o: Pause) {
    this.paused = o; const go = (p: Page) => () => { knock(); this.show(p); }, first = button('big', () => o.on(), o.go); first.dataset.first = ''; this.pages.get('pause')?.remove(); const s = el('section', 'home pause', el('div', 'words', el('h1', '', o.title), el('p', 'when', o.under)), el('nav', '', first, button('', go('settings'), 'Settings'), button('', go('controls'), 'Controls'), button('', () => { knock(); this.quit(); }, 'Leave the map')), ...(o.extra ? [o.extra] : [])); this.pages.set('pause', s); this.root.append(s); this.show('pause');
  }
  /** Words for the first button of the pause page, such as when the browser wants another click. */
  ask(t: string) { const b = this.pages.get('pause')?.querySelector<HTMLElement>('.big'); if (b) b.textContent = t; }
  /** Out of the map: the page starts afresh, which also gives all the memory back. */
  quit() { location.assign(location.pathname); }
  private key(e: KeyboardEvent) {
    if (!this.open || this.at === 'load') return; const t = document.activeElement, list = this.at === 'maps' || this.at === 'tests', free = !(t instanceof HTMLInputElement);
    if (e.code === 'Escape') { const b = this.pages.get(this.at)?.querySelector<HTMLElement>('.back'); if (b) { e.preventDefault(); b.click(); } } else if (list && free && (e.code === 'ArrowLeft' || e.code === 'ArrowRight')) { e.preventDefault(); knock(); this.step1[this.at]?.(e.code === 'ArrowLeft' ? -1 : 1); }
    else if (!list && free && (e.code === 'ArrowUp' || e.code === 'ArrowDown')) { const l = [...(this.pages.get(this.at)?.querySelectorAll<HTMLElement>('nav button') ?? [])], i = l.indexOf(t as HTMLElement); if (l.length) { e.preventDefault(); l[(i + (e.code === 'ArrowUp' ? -1 : 1) + l.length) % l.length].focus(); } }
  }
}
export const known = ALL.map((f) => f.id);
