import { checkMap } from './mapchecks';
import { BASES, CRATERS, EDGE, FLAGS, WAYS, at, WALLS, decks, saline } from '../src/maps/saline';
import { thornWalls } from '../src/testrange/saline';
const [A, B, C] = WALLS, on = (w: typeof A, a: number, b: number, y: number): [number, number, number] => [...at(w, a, b), y];
const c = checkMap({ area: thornWalls, decks, edge: EDGE, flags: FLAGS, bases: [BASES.us, BASES.de], ways: WAYS, craters: CRATERS, items: () => saline().things.items.filter((i) => !/^rp_rata/.test(i.n)), part: /^(sa_(wand|tor|bruch|haufen|gel|stiege|ende|rohr|windturm|pumphaus|hecke)|rp_(auki|tavara|avo)|feldmauer)/, house: /^(sa_(siede|magazin|halle|pavillon)|haus_a|haus_b|forsthaus|scheune|kirche|gutshof|gasthaus)/, plants: /^(oak|ash|poplar|apple)/, fight: [-150, -110, 150, 84], far: 420,
  spots: { 'on wall A': on(A, 40, 1.8, 9), 'inside wall A': on(A, 48, 0, 0.1), 'on wall B': on(B, 20, -1.8, 9), 'inside wall B': on(B, 72, 0, 0.1), 'on the breach': on(B, 52, 0, 2), 'on wall C': on(C, 60, 1.8, 9), 'in the boiling house': [-46, -28, 0.1] } });
void c;
