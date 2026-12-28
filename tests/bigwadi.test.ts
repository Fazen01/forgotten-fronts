import { bigChecks } from './bigchecks';
import { HEADS, wadiWorld } from './wadiworld';
import { bigSands } from '../src/testrange/bigwadi';
/** The big map of the desert. */
bigChecks({ area: bigSands, make: () => wadiWorld(true) as never, heads: HEADS, shrubs: /^(dateY|pom|tamarisk|cactus)/, row: /^(kuja_|savi_|kiviaita|pylvas|teatteri|kaupunki|bab|katettu|akvedukti|gigant|lasti|lohkareet|sabat)/, laid: /^(matto|mosaiikki|kilimi|varjo_|mattonaru|ksartikut|kuoppaovi|ksarovi|palmukatos|vuode|varjokatos|viitta|kankaat)/, over: /^(matto|mosaiikki|kilimi|varjo_|mattonaru|ksartikut|kuoppaovi|ksarovi|palmukatos|vuode|varjokatos|viitta|teatteri|akvedukti|lohkareet|gigant|kaari|ruina|temppeli)/, houses: /^(menzel|dar|souk|ghorfa|kubba|funduq|hammam|bab|riad|kortteli|katettu|sabat|kaupunki|gigant|akvedukti|temppeli|kaari|teatteri|truck|sherman|panzer|jeep)/, far: 480 });
