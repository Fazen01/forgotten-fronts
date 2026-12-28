import { bigChecks } from './bigchecks';
import { HEADS, gorgeWorld } from './gorgemap';
import { bigGorge } from '../src/testrange/bigwood';
/** The big map of the Hürtgen Forest. */
bigChecks({ area: bigGorge, make: () => gorgeWorld(true, true) as never, heads: HEADS, shrubs: /^(stump|log|young|hedge)/, row: /^(feldmauer|zaun_|stacheldraht|hoecker|trench)/, laid: /^(tunnelilamppu)/, over: /^(kallbruecke|stollen|regelbau|unterstand|muehle|saegewerk|mgstand|hoecker|tunnelilamppu|bootssteg|ausflugsboot)/, houses: /^(eifel|haus_|kirche|gutshof|scheune|forsthaus|muehle|saegewerk|gasthaus|waerterhaus|schieberturm|kapelle|mgstand)/, far: 560 });
