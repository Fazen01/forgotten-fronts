import { TestRange } from './testrange/TestRange';
import { QUALITY } from './render/Pipeline';
import { NATIONS, SIDES, teamOf, THROWS, WEAPONS, type Nation } from './weapons/defs';
import { MapView } from './ui/MapView';
import { NameTags } from './ui/NameTags';
import { BattleHud } from './ui/BattleHud';
import { button, el, svg } from './ui/el';
import { CORES, onSetting, sizesOf, store } from './ui/settings';
import { watchLag } from './ui/LagLog';
import { LEVELS } from './battle/War';
import { FLAG, type Front } from './ui/fronts';
import type { Menu } from './ui/menu';
const $ = <T extends HTMLElement = HTMLElement>(id: string) => document.getElementById(id) as T;
type TankNow = NonNullable<TestRange['ride']>['v'];
const trouble = (t: TankNow) => [t.fire > 0 && 'On fire', (t.tank.broken.l || t.tank.broken.r) && 'Track broken', t.tank.vigour < 0.35 && 'Engine stopped', t.mend > 0 && `mending ${Math.ceil(11 - t.mend)} s`, t.stun.gun > 0 && 'Gunner hit', t.stun.drive > 0 && 'Driver hit'].filter(Boolean).join(', ');
const slot = (n: number, text: string, on: boolean) => { const s = el('span', '', el('b', '', String(n)), text); s.classList.toggle('on', on); return s; };
const tankSlots = (t: TankNow) => ([['ap', `Armour-piercing ${t.store.ap + (t.loaded === 'ap' ? 1 : 0)}`], ['he', `Explosive ${t.store.he + (t.loaded === 'he' ? 1 : 0)}`], ['mg', 'Machine gun']] as const).map(([k, text], i) => slot(i + 1, text, t.pick === k));
/** The steps of loading, and how much of the time has gone by when each begins (measured on all four maps). The bar moves evenly that way. */
const PACE = [[0, 0], [0.05, 0.02], [0.12, 0.12], [0.42, 0.22], [0.5, 0.27], [0.58, 0.38], [0.66, 0.5], [0.74, 0.62], [0.8, 0.65], [0.86, 0.68], [0.9, 0.74], [0.92, 0.79], [1, 0.97]], pace = (f: number) => { const i = Math.max(1, PACE.findIndex(([a]) => a >= f)), [a, x] = PACE[i - 1], [b, y] = PACE[i]; return x + ((y - x) * (f - a)) / (b - a); };
/** Loads a map and plays on it. The menu shows how far it is, and comes back when the game is paused. */
export async function play(front: Front, menu: Menu) {
  const canvas = $<HTMLCanvasElement>('view'), game = new TestRange(canvas, front.id), body = document.body.classList; let loaded = false, changing: Promise<void> = Promise.resolve(); (window as unknown as { ff: TestRange }).ff = game;

  // ---------------------------------------------------------------- what is set in the menu, before and during play. The keys Y, L, J and N change the same settings.
  const flag = (k: string) => !!store.get(k, 0), says = (what: string, isNew: boolean) => game.say(`${what}: ${isNew ? 'New' : 'Old'}`, 1.8);
  const quality = () => QUALITY[(['low', 'medium', 'high'] as const)[store.get('quality', 2)] ?? 'high'];
  /** First-person appearance only. The new hands and guns are the standard since 2026-12-26. */
  const hands = (tell = false) => { if (!loaded) { game.newHands = !flag('oldhands'); return; } changing = changing.then(async () => { const next = !flag('oldhands'); if (game.newHands !== next) await game.changeHands(next); if (tell) says('Hands and guns', game.newHands); }).catch((e) => { console.error(e); store.set('oldhands', game.newHands ? 0 : 1); }); };
  /** The jungle and the summer forest exist in two versions. */ const twoWoods = () => ['jungle', 'summer'].includes(game.jungle?.flora.id ?? '');
  let growing: Promise<void> = Promise.resolve(); const jungle = (tell = false) => { growing = growing.then(async () => { const next = !flag('oldjungle'); if (!loaded || !twoWoods() || game.newJungle === next) return; if (tell) says(game.jungle!.flora.id === 'jungle' ? 'Jungle' : 'Forest', next); await game.changeJungle(next); }).catch((e) => console.error(e)); };
  /** Two sets of sounds; the new ones come from sounds_new (tools/sound/new.py). The voices are the same in both. */
  let haveNew = false; const sounds = async (tell = false) => { const next = flag('newsounds'); if (next && !haveNew) { if (tell) game.say('No new sounds have been made yet', 2.5); store.set('newsounds', 0); return; } await game.audio.useNew(next); if (tell) says('Sounds', next); };
  const apply: Record<string, () => void> = {
    sound: () => game.audio.setVolume(store.get('sound', 50) / 100), wind: () => game.audio.setWind(store.get('wind', 50) / 100), voices: () => { game.voices = !!store.get('voices', 1); }, newsounds: () => void sounds(),
    mouse: () => { game.input.sensitivity = store.get('mouse', 100) / 100; }, invert: () => { game.input.invertY = flag('invert'); }, deadly: () => { game.deadly = !!store.get('deadly', 1); },
    cores: () => game.useCores(store.get('cores', CORES.d)),
    level: () => { if (game.war) game.war.level = LEVELS[(['easy', 'normal', 'hard'] as const)[store.get('level', 1)] ?? 'normal']; }, bots: () => { game.wits = store.get('bots', 0) === 2 ? 'real' : 'classic'; game.war?.useWits(game.wits); },
    fps: () => { body.toggle('fps', flag('fps')); },
    quality: () => { if (loaded) game.setQuality(quality()); }, oldlook: () => { if (loaded) game.stage.setLook(!flag('oldlook')); }, oldhands: () => hands(), oldjungle: () => jungle(),
  };
  let telling = false; onSetting((k) => { if (!telling) apply[k]?.(); }); const flip = (k: string, then: (tell: boolean) => void) => () => { telling = true; store.set(k, flag(k) ? 0 : 1); telling = false; then(true); };
  game.onHands = flip('oldhands', hands); game.onLook = flip('oldlook', () => { apply.oldlook(); says('Look', !flag('oldlook')); }); game.onSounds = flip('newsounds', (t) => void sounds(t)); const flipJungle = flip('oldjungle', jungle); game.onJungle = () => { if (twoWoods()) flipJungle(); };
  game.onNumbers = () => { if (body.contains('debug')) { body.remove('debug'); store.set('fps', 0); } else if (flag('fps')) body.add('debug'); else store.set('fps', 1); };
  for (const k of ['fps', 'sound', 'wind', 'voices', 'mouse', 'invert', 'deadly', 'bots', 'oldhands']) apply[k](); game.quality = (['low', 'medium', 'high'] as const)[store.get('quality', 2)] ?? 'high'; void game.audio.findNew().then((yes) => { haveNew = yes; return sounds(); }); void game.audio.addVoices();
  /* what plays best on each map, until somebody picks another number there */ const men = store.get('size.' + front.id, front.crowd); game.size = sizesOf(front).includes(men) ? men : front.crowd; game.once = !!store.get('mode', 0);

  // ---------------------------------------------------------------- which side and which soldier
  const pick = { n: SIDES[store.get('nation', 0) ? 1 : 0] as Nation, c: store.get('class', 0) }, kitOf = () => NATIONS[pick.n].classes[pick.c] ?? NATIONS[pick.n].classes[0]; if (!NATIONS[pick.n].classes[pick.c]) pick.c = 1; /* the class that is missing in the city */
  const usePick = () => { store.set('nation', teamOf(pick.n)); store.set('class', pick.c); if (!loaded) { game.nation = pick.n; game.cls = kitOf().id; } else changing = changing.then(async () => { if (game.nation !== pick.n || game.wish !== kitOf().id) await game.choose(pick.n, kitOf().id); }).catch((e) => console.error(e)); }; usePick();

  let far = 0; await game.load((f, what) => { const g = pace(f); if (g < far) return; /* a late texture */ far = g; menu.progress(g, what); }); loaded = true;
  const map = new MapView(game, $('map'), front.id); await map.prepare(() => menu.progress(0.98, 'Drawing the map')); menu.progress(1, 'Ready');
  const rate = watchLag(game, front, () => body.contains('playing') && !game.loop.paused && !document.hidden); document.body.classList.add('ready'); game.loop.start(); for (const k of ['level', 'bots', 'cores', 'oldlook', 'quality']) apply[k](); if (flag('oldhands') === game.newHands) hands(); jungle(); usePick();

  // ---------------------------------------------------------------- the screens
  type Screen = 'menu' | 'play' | 'pick' | 'over'; const war = !!game.war, resting = () => war && (game.state === 'wait' || game.state === 'pick' || game.state === 'over');
  const tags = new NameTags(game, $('names')), hud = war ? new BattleHud(game, map, { enter: (id) => void enter(id), menu: () => screen('menu'), kit: (c) => { pick.c = NATIONS[pick.n].classes.findIndex((k) => k.id === c); usePick(); }, side: (n) => { pick.n = n; usePick(); }, again: () => game.again(), fresh: () => location.reload(), leave: () => menu.quit() }) : null;
  let warned = false; game.onMap = () => map.toggle(); game.onFrame = (dt, al) => { hud?.frame(dt); if (map.open) map.frame(); else tags.frame(dt, al); const b = !!game.aimedAt && !map.open; if (b !== warned) { warned = b; body.toggle('friendly', b); } };
  /** In places without a battle the soldier is chosen on the pause page. */
  const who = () => { const box = el('div', 'who'), draw = () => { const sides = el('div', 'choose sides', ...SIDES.map((n) => { const b = button('', () => { pick.n = n; if (!NATIONS[n].classes[pick.c]) pick.c = 0; usePick(); draw(); }, svg(FLAG[n]), NATIONS[n].name); b.setAttribute('aria-pressed', String(n === pick.n)); return b; })), kits = el('div', 'kits', ...NATIONS[pick.n].classes.map((c, i) => { const b = button('', () => { pick.c = i; usePick(); draw(); }, c.name, el('small', '', [...c.guns.map((g) => WEAPONS[g].name), ...c.throws.map(([t, k]) => `${k} × ${THROWS[t].name}`)].join(', '))); b.setAttribute('aria-pressed', String(i === pick.c)); return b; })); box.replaceChildren(sides, kits); }; draw(); return box; };
  let been = false; const first = () => (war || been ? 'Continue' : 'Go in');
  /** Which screen is up: the menu, the map to choose a place on, the end, or the game itself. Before the first time in, the battle waits. */
  const screen = (s: Screen) => { if (s === 'play') been = true; body.toggle('playing', s === 'play'); body.toggle('choosing', s === 'pick'); body.toggle('ended', s === 'over'); game.loop.paused = s === 'menu' || (s === 'pick' && game.state === 'wait'); game.audio.pause(s === 'menu'); if (s !== 'play') map.set(false); if (s === 'pick') hud!.open(); else hud?.close(); if (s === 'over') hud!.end(); if (s === 'menu') menu.pause({ go: first(), title: front.name, under: front.when, on: () => void go(), extra: war ? undefined : who() }); else menu.hide(); };
  const rest = (): Screen => (game.state === 'over' ? 'over' : 'pick');
  /** Take the mouse and the keyboard; the browser refuses for a moment after Esc. */
  const grab = async () => { game.audio.start(); if (!(await game.input.lock())) return false; void game.input.capture(); return true; };
  const enter = async (id: string) => { if (game.input.locked) return; if (!game.landing(id)) { hud!.refuse(id); return; } if (!(await grab())) { hud!.ask(); return; } await changing; if (!(await game.deploy(id))) game.input.unlock(); };
  const go = async () => { if (game.input.locked || body.contains('choosing') || body.contains('ended')) return; if (resting()) { game.audio.start(); screen(rest()); return; } if (!(await grab())) menu.ask('Click once more'); };
  game.input.onCtrl = () => game.say('Crouch with C', 2.5); game.input.onLock((on) => screen(on ? 'play' : resting() ? rest() : 'menu')); canvas.addEventListener('click', () => void go());
  game.onState = () => { if (game.state !== 'pick' && game.state !== 'over') return; const s = game.state; setTimeout(() => { if (game.state !== s) return; if (game.input.locked) game.input.unlock(); else if (!body.contains('choosing') || s === 'over') { if (game.loop.paused && s === 'pick') return; screen(s); } else hud!.open(); }, s !== 'over' ? 0 : game.war?.battle.over?.why === 'fell' ? 4200 : 1800); };
  (window as unknown as { ffScreen: typeof screen }).ffScreen = screen; screen(war ? 'pick' : 'menu');

  // ---------------------------------------------------------------- the small things in the corners
  game.onScope = (on) => body.toggle('scoped', on); game.onSight = (on) => body.toggle('sighted', on); const ring = $('gunmark'); game.onGun = (x, y, on, ready) => { ring.style.display = on ? 'block' : 'none'; ring.style.transform = `translate(${(x * 0.5 + 0.5) * innerWidth}px, ${(0.5 - y * 0.5) * innerHeight}px)`; ring.classList.toggle('wait', !ready); };
  let sat = 0; setInterval(() => {
    if (!game.ride) sat = Date.now(); const k = game.kit, c = k.cur, g = k.gun, tank = game.ride?.v, near = game.near;
    $('gun').textContent = tank ? tank.def.name : g ? g.def.name : THROWS[c.id as keyof typeof THROWS].name;
    $('ammo').textContent = tank ? (tank.def.room ? `${game.ride!.riders?.length ?? 0} riding along` : tank.pick === 'mg' ? (tank.mg.reload > 0 ? 'Changing belt' : `${tank.mg.rounds} / ${tank.mg.spare}`) : tank.loaded ? 'Loaded' : tank.store.ap + tank.store.he ? `Loading ${tank.loading.toFixed(1)} s` : 'No shells left') : g ? `${g.rounds} / ${g.reserve}` : c.kind === 'throw' ? (c.w.primed ? 'Let go to throw' : `${c.w.count} left`) : '';
    $('stamina').style.width = `${tank ? tank.hp : game.player.body.stamina * 100}%`; $('rest').textContent = tank ? trouble(tank) : g?.reloading ? 'Reloading' : game.resting ? 'Resting the gun' : c.kind === 'throw' && c.w.item.lay ? 'Left mouse: lay it on the ground' : '';
    $('slots').replaceChildren(...(tank ? (tank.def.room ? [] : tankSlots(tank)) : k.items.map((q, i) => slot(i + 1, q.kind === 'gun' ? q.w.def.name : `${THROWS[q.id as keyof typeof THROWS].name} ${q.w.count}`, i === k.i)))); $('note').textContent = game.note.t > 0 ? game.note.text : '';
    $('hint').textContent = near ? (near.crew ? (near.v.def.room ? `F  Ride along on the ${near.v.def.name}, ${near.crew.name} drives` : `F  Take over the ${near.v.def.name} from ${near.crew.name}`) : `F  Drive the ${near.v.def.name}`) : tank && Date.now() - sat < 9000 ? (tank.def.room ? 'F  Get out    B  View from the seat    Space  Brake' : 'F  Get out    Right mouse  Gun sight    B  View from the hatch    Space  Brake') : game.player.body.climbing ? 'W  Up    S  Down    Space  Let go' : game.mineNear ? 'F  Pick up the mine' : game.store && !game.storeWait ? 'F  Take ammunition' : game.pouches ? 'F  Search the fallen soldier for ammunition' : game.store ? `More ammunition in ${game.storeWait} s` : '';
    $('hits').textContent = game.hits.join('\n'); body.toggle('aiming', !tank && (!g || g.aim > 0.5)); body.toggle('tanking', !!tank); if (body.contains('debug')) $('debug').textContent = game.debugText(); else if (body.contains('fps')) $('fps').textContent = rate();
  }, 100);
}
