export type Action = 'forward' | 'back' | 'left' | 'right' | 'jump' | 'sprint' | 'crouch' | 'prone' | 'leanLeft' | 'leanRight' | 'fire' | 'aim' | 'reload' | 'use' | 'grenade' | 'melee' | 'next' | 'prev' | 'slot1' | 'slot2' | 'slot3' | 'slot4' | 'slot5' | 'map' | 'paths' | 'scores' | 'menu' | 'camera' | 'debug' | 'class' | 'hands' | 'look' | 'sounds' | 'jungle';
export const DEFAULT_KEYS: Record<Action, string[]> = {
  forward: ['KeyW', 'ArrowUp'], back: ['KeyS', 'ArrowDown'], left: ['KeyA', 'ArrowLeft'], right: ['KeyD', 'ArrowRight'], jump: ['Space'], sprint: ['ShiftLeft'], crouch: ['KeyC', 'KeyX'], /* not Ctrl: Ctrl + W closes the page, and Firefox never lets a game stop that */ prone: ['KeyZ'],
  leanLeft: ['KeyQ'], leanRight: ['KeyE'], fire: ['Mouse0'], aim: ['Mouse2'], reload: ['KeyR'], use: ['KeyF'], grenade: ['KeyG'], melee: ['KeyV'], next: ['WheelDown'], prev: ['WheelUp'],
  slot1: ['Digit1'], slot2: ['Digit2'], slot3: ['Digit3'], slot4: ['Digit4'], slot5: ['Digit5'], map: ['KeyM'], paths: ['KeyP'], scores: ['Tab'], menu: ['Escape'], camera: ['KeyB'], debug: ['F3'], class: ['KeyK'], hands: ['KeyY'], look: ['KeyL'], sounds: ['KeyN'], jungle: ['KeyJ'],
};
/** Keyboard and mouse mapped to actions. Presses are queued so none is lost between simulation steps. */
export class Input {
  sensitivity = 1; invertY = false; enabled = true;
  private held = new Set<string>(); private queued = new Set<string>(); private stepEdges = new Set<string>(); private mx = 0; private my = 0; private binds: Record<Action, string[]>; private off: (() => void)[] = [];
  constructor(private el: HTMLElement | null = null, binds: Partial<Record<Action, string[]>> = {}) { this.binds = { ...DEFAULT_KEYS, ...binds }; if (el) this.attach(el); }
  private attach(el: HTMLElement) {
    const on = (t: EventTarget, k: string, f: (e: never) => void, o?: AddEventListenerOptions) => { t.addEventListener(k, f as EventListener, o); this.off.push(() => t.removeEventListener(k, f as EventListener, o)); };
    on(window, 'keydown', (e: KeyboardEvent) => { if (this.locked && e.code !== 'F12' && e.code !== 'F5') e.preventDefault(); if (this.free && e.code === 'Escape') return this.unlock(); if (!e.repeat) { this.press(e.code); this.guard(); if (this.locked && e.code.startsWith('Control')) this.onCtrl(); } });
    on(window, 'keyup', (e: KeyboardEvent) => this.release(e.code)); on(window, 'blur', () => this.reset()); on(window, 'beforeunload', (e: BeforeUnloadEvent) => { if (this.locked) e.preventDefault(); });
    on(el, 'mousedown', (e: MouseEvent) => { if (!this.locked) return; this.press('Mouse' + e.button); this.button(e.buttons); this.guard(); if (this.free && window === window.top) void Promise.resolve(el.requestPointerLock()).then(() => { if (document.pointerLockElement === el) this.free = false; }, () => {}); }); // the mouse was refused at first: ask again
    on(document, 'fullscreenchange', () => { if (this.free && !document.fullscreenElement) this.unlock(); }); on(window, 'mouseup', (e: MouseEvent) => { this.release('Mouse' + e.button); if (e.button === 2) this.up = performance.now(); this.button(e.buttons); }); on(el, 'contextmenu', (e: Event) => e.preventDefault());
    on(window, 'mousemove', (e: MouseEvent) => { if (this.locked) this.button(e.buttons); if (this.locked && Math.abs(e.movementX) < 400 && Math.abs(e.movementY) < 400) { this.mx += e.movementX; this.my += e.movementY; } }); // ignore browser pointer-lock glitches
    on(el, 'wheel', (e: WheelEvent) => { if (!this.locked) return; e.preventDefault(); /* Ctrl + wheel would make the page bigger */ this.queued.add(e.deltaY > 0 ? 'WheelDown' : 'WheelUp'); }, { passive: false });
    on(document, 'pointerlockchange', () => { if (!this.locked) this.reset(); this.change.forEach((f) => f(this.locked)); });
  }
  /** Somebody tries to crouch with Ctrl, as in many other games. */ onCtrl: () => void = () => {}; private misses = 0; private busy: Promise<boolean> | null = null; private keys = false; private tries = 0; private tried = 0;
  /** True when Ctrl + W and the like come to the game and not to the browser. */
  get guarded() { return this.keys && !!document.fullscreenElement; }
  /** Not safe yet although the game is running? Every key and click is a new chance to ask the browser. */
  private guard() { if (!this.locked || this.guarded || this.tries > 5 || performance.now() - this.tried < 800) return; this.tries++; void this.capture(); }
  private free = false; private change: ((on: boolean) => void)[] = [];
  /** True while the game owns the mouse and keyboard. */
  get locked() { return this.free || (!!this.el && document.pointerLockElement === this.el); }
  /** Playing without mouse capture, because the page is embedded somewhere that forbids it. */
  get uncaptured() { return this.free; }
  onLock(f: (on: boolean) => void) { this.change.push(f); }
  /** Returns false if the browser wants another click first (it refuses for a moment after Esc). */
  lock(): Promise<boolean> { return (this.busy ??= this.ask().finally(() => { this.busy = null; })); }
  private async ask(): Promise<boolean> {
    if (!this.el || this.locked) return this.locked; this.tries = 0;
    for (let k = 0; k < 6; k++) {
      try { await this.el.requestPointerLock(); this.misses = 0; return true; } catch (e) { const n = (e as DOMException).name; if (n === 'NotSupportedError' || window !== window.top) { if (n !== 'NotSupportedError' && n !== 'WrongDocumentError') return false; break; } if (n !== 'WrongDocumentError') return false; await new Promise((r) => setTimeout(r, 120)); } // the window is only just becoming the active one: ask again
    }
    if (window === window.top && this.misses++ < 1) return false; this.free = true; this.change.forEach((f) => f(true)); return true;
  }
  /** Go fullscreen and take over keys the browser normally keeps. Without this, Ctrl + W would close the tab. Call right after a click. */
  async capture() { if (window !== window.top) return; this.tried = performance.now(); const kb = (navigator as Navigator & { keyboard?: { lock?: (k: string[]) => Promise<void> } }).keyboard; try { if (!document.fullscreenElement) await document.documentElement.requestFullscreen({ navigationUI: 'hide' }); if (!kb?.lock) return; await kb.lock(['ControlLeft', 'ControlRight', 'KeyW', 'KeyA', 'KeyS', 'KeyD', 'KeyQ', 'KeyE', 'KeyR', 'KeyF', 'KeyG', 'KeyN', 'KeyT', 'KeyC', 'KeyV', 'KeyM', 'KeyP', 'Tab', 'Digit1', 'Digit2', 'Digit3', 'Digit4', 'Digit5', 'KeyX', 'KeyZ', 'KeyB', 'KeyH', 'KeyJ', 'KeyK', 'KeyL', 'KeyO', 'KeyU', 'Space', 'Digit6', 'Digit7', 'Digit8', 'Digit9', 'Digit0', 'Minus', 'Equal']); this.keys = true; } catch { /* not allowed here: the leave-page question still protects the game */ } }
  unlock() { if (this.free) { this.free = false; this.reset(); this.change.forEach((f) => f(false)); } else if (this.locked) document.exitPointerLock(); }
  press(code: string) { this.stale.delete(code); this.held.add(code); this.queued.add(code); }
  release(code: string) { this.stale.delete(code); this.held.delete(code); }
  /** Is the right button really down, whatever became of its click? For the log. */ right = false; /** How often the browser lost it while it was held. */ lost = 0; private up = 0; private stale = new Set<string>();
  /** What the mouse itself says about its buttons. When the browser swallows a click or the window loses the keys for a moment, he goes on aiming. Only for aiming: a shot nobody asked for would be worse than none. */
  button(all: number, t = performance.now()) { this.right = (all & 2) > 0; if (this.right && !this.held.has('Mouse2') && !this.stale.has('Mouse2') && t - this.up > 90) { this.held.add('Mouse2'); this.lost++; } }
  look(dx: number, dy: number) { this.mx += dx; this.my += dy; }
  reset() { this.held.clear(); this.queued.clear(); }
  /** Call once at the start of each simulation step. */
  beginStep() { this.stepEdges = this.queued; this.queued = new Set(); }
  private quiet = new Set<Action>();
  /** Actions that do nothing for a while, such as shooting while the map covers the view. A button that is still held afterwards has to be pressed again. */
  mute(list: Action[], on: boolean) { for (const a of list) { if (on) this.quiet.add(a); else this.quiet.delete(a); for (const k of this.binds[a]) if (this.held.delete(k)) this.stale.add(k); } }
  down(a: Action) { return this.enabled && !this.quiet.has(a) && this.binds[a].some((k) => this.held.has(k) || this.stepEdges.has(k)); }
  pressed(a: Action) { return this.enabled && !this.quiet.has(a) && this.binds[a].some((k) => this.stepEdges.has(k)); }
  axis(neg: Action, pos: Action) { return (this.down(pos) ? 1 : 0) - (this.down(neg) ? 1 : 0); }
  /** Mouse movement in radians since the last call. */
  takeLook(scale = 1) { const k = 0.0021 * this.sensitivity * scale; const r = { yaw: -this.mx * k, pitch: -this.my * k * (this.invertY ? -1 : 1) }; this.mx = this.my = 0; return this.enabled ? r : { yaw: 0, pitch: 0 }; }
  rebind(a: Action, keys: string[]) { this.binds[a] = keys; }
  dispose() { this.off.forEach((f) => f()); }
}
