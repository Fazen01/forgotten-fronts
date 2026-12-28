# Hedge Country (`bocage`), Normandy, July 1944

American infantry against German infantry, 24 a side, no vehicles. 428 by 300 metres.

![Plan](plan.svg)

Green lines: earth banks with a hedge on top (nobody climbs over them, nobody shoots through the bank, but one can shoot through the hedge). Yellow dots: gates. Orange: gaps. Red: windows (notches to shoot from). Light blue: stiles, one man at a time. Brown: sunken lanes. Grey: the straight road.

## The shape in one sentence

**A big house without a roof:** the fields are the rooms, the sunken lanes the corridors, gates and gaps the doors, notches in the hedges the windows, and one straight road is the great hall that everybody can look down.

No other map of the game is made of rooms outdoors. All the others give one a landscape with cover on it; here the cover is the landscape, and one decides again and again: through which door?

## What was compared

![Alternatives](alternatives.svg)

- **A. Lattice.** Nothing but fields. Drawn first, and thrown away: every room is like the next, nobody knows where they are, and there is no quick way anywhere.
- **B. Comb.** One lane with fields to the left and right. Easy to learn, but everything goes through one tube.
- **C. House without a roof.** Fields of very different size and crop, three lanes that wind from west to east, three short ones that join them, and across everything one straight road where one can see 170 metres. Chosen, because it has a slow way (field to field), a middle way (lane) and a quick but deadly way (road) between nearly all neighbours.

## Flags: 2, 3, 2

| Flag | Kind of fight |
|---|---|
| The Walled Farm | A yard with walls: gate in the south, breach in the east, small door in the north, a barn to walk through |
| The Mill | Down in the hollow at the brook: come over the footbridge, along the bed of the brook, down the lane or through the flax |
| The Glider Field | The arena. A big open field with a broken glider in the middle; everybody round it can look in through the hedges, whoever stands in it sees only hedges |
| The Crossroads | An inn, a smithy, a small house and a ruin where road and lanes meet; the crest of the road is here, so nobody sees over it from one end to the other |
| The Dug-in Field | The opposite of the glider field: trench and dugout inside the hedge look out on all sides. Strong, but it has six doors |
| The Church | On the only hill (ten metres). The flag stands inside, in the nave without a roof: tower door, side door and torn walls. From the broken tower one sees over the hedges; a hollow path leads up on the blind side |
| The Cider Orchard | Low crowns: standing one sees leaves, lying one sees 60 metres |

The flags stand in the order two, three, two, so that from each camp two flags are near and three more are the next choice; the crossroads is one of three in the middle and not the only one.

## Numbers (measured, metres on foot)

- American camp to farm 115, mill 147, crossroads 211, dug-in field 239, glider 254. German camp to church 119, orchard 135, crossroads 204, dug-in field 220, glider 236. That is 25 to 32 seconds to the first flag, 45 to 55 to the middle.
- Between neighbours 106 to 230 metres, three to six ways each.
- Sight: half of all views end after 20 metres, a quarter go further than 35, seven in a hundred further than 90 (the road, the glider field, the church tower).
- Heights: brook at -1, crossroads at 5.5, church at 10.7.
- Cover within 5 metres at three places of four, within 12 metres everywhere.
- Landmarks: church ruin on its hill, white star on the glider, the poplars along the road, the mill by the water. Signposts with place names stand where lanes meet.

## Learned from others (principles only, no layout was copied)

- Ernie Pyle's report of July 1944 and the accounts of the hedgerow fighting: fields 50 to 100 metres long, banks as high as a man, lanes sunk between them, one gate per field, a machine gun in the far corners. This is why gates lie in corners, and why every field has at least three doors: one is a trap.
- Forgotten Hope 2 and other shooters with flags: the first flag of each side is quick to reach, so the fight is about the middle; and no flag can be watched from the camp of the other side.
- Articles about map making (three lanes joined by short cross ways; places to fight are islands, ways are bridges; a way that is quicker must be more dangerous).
- Our own `plans/layouts.md`: usual view 20 to 35 metres plus one long view; no strong point without a way in from below or behind.

## What the bot battles changed

Four battles of eight minutes for each step, two of them with the sides exchanged. "Ends" counts the tickets that the west and the east end of the map won, "armies" those of Americans and Germans.

| Step | What was seen | What was changed |
|---|---|---|
| 1 | Even (589 to 587), but all soldiers walked in the lanes, the fields stayed empty | Good ways through the fields for every flag, more gaps and stiles |
| 2 | Empty corner fields; Americans win 502 to 365 because of their quick rifles | Two corner fields cut away, map made smaller; both armies weighted a little |
| 3, 4 | The orchard never changed hands, the church hardly: too easy for the east | American camp nearer to the middle; the orchard belongs to nobody at the start; hollow path up the blind side of the church hill |
| 5, 6 | Dug-in field too easy to run over | Real trench round it, dugout |
| 7 | Ends 429 to 441. Every flag is taken two to six times in every battle. 34 of 51 windows are used. Nobody gets lost. But the two fields behind the church stay empty, in one battle the church never falls, and the square at the crossroads, the hottest place of all, is bare | The flag of the church moved from the yard into the ruined nave, so that all four sides count; two wrecked lorries, a trough and firewood on the square |
| 8 | Ends 501 to 491. Every flag falls two to eight times in every battle, the church too. Fewer men fall in the lanes (43 instead of 49 of 100) | |
| 9 | **Whole matches** (15 to 19 minutes) instead of the first eight minutes: the Americans with their quick rifles win eight of ten, the last four all by about 100 points of 360. Steadier hands for the Germans alone did not help | Both camps moved: the German one eight metres nearer to the middle, the American one four metres further away |
| 10 | Four whole matches: two won by each side (33, 73, 101 and 127 points left). Every flag falls four to fourteen times | The bots may choose longer ways round (`bend` 2.2 in the data of the map) |
| 11 | Four whole matches: two won by each side again (35, 28, 163 and 118 points left). Every flag falls four to thirteen times, the crossroads ten to thirteen | |
| 12 (now) | Walked through once more: at every gate one looked at the bare dark inside of the hedges. A thorn bush stands at each open end now. Four more matches after it: three for the Americans, one for the Germans (166, 97, 153 and 113 points left) | |

## Wishes for the session that works on the bots (nothing was changed there)

- Bots use houses little (three men in a hundred). The inn and the farm house have good windows upstairs.
- About four of ten are in the lanes. More of them could shoot through the notches in the hedges.

## Weak points

- Seven flags for 24 a side need a full server; with few soldiers the outer flags are quiet.
- Hedges are made of large pieces; leaves where two pieces meet are for the later beauty pass.
