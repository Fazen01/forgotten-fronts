import { checkMap } from './mapchecks';
import { BASES, EDGE, FLAGS, ROAD_BACK, WAYS, at, decks, uzhok } from '../src/maps/uzhok';
import { mountainPass } from '../src/testrange/uzhok';
const c = checkMap({ area: mountainPass, decks, edge: EDGE, flags: FLAGS, bases: [BASES.de, BASES.su], ways: WAYS, craters: [], items: () => uzhok().things.items.filter((i) => !/^rp_rata/.test(i.n)) /* what stands on the railway stands on rails */, part: /^(uz_(viadukt|tunneli|stollen|galerie|kalkki|liuku|stuetz)|rp_(auki|tavara|lava|palo|avo)|fence)/, house: /^(asema|talo|navetta|aitta|saegewerk|tsasouna|pirtti|lato|torppa|uz_saha|uz_kalkki)/, plants: /^(spruce|beech[ABC]|birch|pine)/, fight: [-150, -84, 150, 60], far: 520, ledges: true, shut: (x, z) => z < at(ROAD_BACK, x) + 1 /* the mountain above the road */,
  spots: { 'in the tunnel': [74, -18.8, 13], 'in the side tunnel': [60, -8, 13], 'on the spur over the tunnel': [58, -20, 21.4], 'on the viaduct': [6, -20, 13], 'under the viaduct': [10, -20, 5], 'on the roof of the gallery': [122, -16, 18.6], 'in the gallery': [124, -10, 13], 'on the lime kiln': [74, 8.2, 9.7], 'in the lime kiln': [74, 8.2, 2.4] } });
void c;
