import { CASTLE, TOWN, TUCKED } from './green';
import { roomChecks } from './housechecks';
/** Every fourth house of the town, so that all of them are checked at the same time. */
roomChecks([...TOWN, ...CASTLE].filter((_, i) => i % 4 === 0), TUCKED);
