import { NEW } from './green';
import { roomChecks } from './housechecks';
/** The houses of the summer map. The lookout post up in the water tower is only reached by its ladder: see ladder.test.ts */
roomChecks(NEW, { talo: /near -1\.\d, 4\.\d, height 3\.8/, asema: /height 4\.2/ }, { vesitorni: 6 });
