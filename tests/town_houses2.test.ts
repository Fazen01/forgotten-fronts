import { CASTLE, TOWN } from './green';
import { houseChecks } from './housechecks';
/** Every other house of the town, so that all of them are checked at the same time. */
houseChecks([...TOWN, ...CASTLE].filter((_, i) => i % 2 === 1), ['linnantorni', 'linnanhalli']);
