import './ui/hud.css';
import { Menu } from './ui/menu';
import { frontOf } from './ui/fronts';
/** The start page. It is small on purpose: the game itself and its maps are fetched when somebody presses Play. */
const menu = new Menu(document.getElementById('start')!), asked = frontOf(new URLSearchParams(location.search).get('area'));
menu.play = async (f) => {
  if (asked !== f) history.pushState(null, '', '?area=' + f.id); // the browser's Back button leads to the menu
  menu.load(f); let game: typeof import('./play'); const tried = 'ff.again';
  try { game = await import('./play'); sessionStorage.removeItem(tried); }
  catch (e) { /* a newer version was put in place while this page was open: fetch the page again, once */ if (!sessionStorage.getItem(tried)) { sessionStorage.setItem(tried, '1'); location.reload(); } else menu.fail(e); return; }
  try { await game.play(f, menu); } catch (e) { menu.fail(e); }
};
if (asked) menu.play(asked); else menu.show('home');
