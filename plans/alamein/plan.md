# El Alamein: the tank map in the desert

**In one sentence:** a wide stony plain between the sea and the hills, early in the morning after the great night bombardment, where tanks creep from ridge to ridge and the men in the trenches, among the railway wagons and down in the white quarry decide whether they get through.

Britain (from the east) against Germany (from the west), Egypt, the last week of October 1942. Tanks on both sides, driven by players and bots. Lorries bring men forward.

## Fixed rules
- No storm of any kind: no sandstorm, no wall of dust, no haze that comes and goes. The air stays clear for the whole battle. The same holds for every other new map (no snowstorm either).
- It must look clearly different from Wadi Akarit.
- Everything is our own: own layout, own models, own names for the places.

## What only this map has
- Open tank battle. A tank is strong as long as only its turret looks over a ridge, and lost when it drives down the front side.
- **Minefields.** Two belts cross the map from north to south. Only what drives sets the mines off. The gaps are marked with white tape, iron pickets and lamps. Whoever is on foot can walk anywhere.
- **The dummy camp.** Tanks and lorries of wood and canvas. From four hundred metres they look real. One shot, and they fold up.
- **The white quarry.** Cut in steps into the limestone, with galleries in the rock where no tank can follow, and a green pool at the bottom.
- The sea on the horizon.

## Not like Wadi Akarit
| | Wadi Akarit | El Alamein |
|---|---|---|
| Ground | red and rose rock, brown dust | bone-white limestone gravel, pale yellow sand, grey thorn bushes |
| Land | bowl with a mountain ridge, palms, river bed | open plain with low long ridges, nothing higher than a house but the water tower |
| Light | late afternoon, low sun in the south-west, haze | early morning, low sun in the south-east, blue shadows, clear air, pink edge of the sky |
| Far away | table mountains | white dunes and the turquoise sea |
| Fight | houses, tunnels, oasis | tanks, trenches, wagons, quarry |

## Size
Land 896 m, playable 770 × 480 m. x = east, z = south. 24 soldiers per side, four tanks and two lorries per side at the start; both come back after a while.
From flag to flag it is 150 to 190 m. Nobody walks further than 60 m without something to lie behind: shell holes, stone breastworks, old trenches, wrecks, waves of sand.

## The lie of the land
The plain falls slowly from the south (about 17 m) to the north (about 8 m); then come the railway, white dunes and the beach. So the sea is seen from every ridge.
Long low ridges, three to five metres high, lie slanting across the way between the camps, every sixty to eighty metres. No view along the ground is longer than about 250 m, except from the crests.

## The five flags
1. **The Gun Pits** (west, -225, 45; German at the start). Zigzag trenches round a big gun in its pit, a bunker of sleepers and sandbags for the staff, wire and mines in front. *Fight:* trench fight, grenades. Tanks can shoot into it but not drive through; two ways lead round it. Colour: dark, freshly dug red-brown earth.
2. **The Halt** (north, -70, -150). A small white railway station: station house, goods shed, water tower, platform, a train that has stood here since the bombing. *Fight:* among walls and wagons, from window to window, crawling under the wagons. The bank of the railway stops tanks except at the level crossing and one hole. Colour: white walls, faded blue doors, rust-red wagons.
3. **Kidney Ridge** (middle, 0, 10). A low ring of a ridge, shaped like a kidney, with a hollow in it. *Fight:* tanks all round it, turret down. Men lie in shell holes and behind burnt-out tanks. Colour: yellow sand, black wrecks.
4. **The Quarry** (south, 85, 155). White stone cut in steps, seven metres deep, one ramp for vehicles, stairs, two galleries with pillars, a crane, cut blocks. *Fight:* close, up and down, through dark galleries. Tanks can only shoot in from the edge. Colour: dazzling white, with a green pool.
5. **The Dummy Camp** (east, 225, -45; British at the start). Dummy tanks and lorries, nets, tents, stacks of petrol tins, slit trenches. *Fight:* hide and seek under nets; what looks like cover is only canvas. Colour: green-brown nets, sand-coloured canvas.

The five lie in a zigzag: west – north – middle – south – east. Every flag has at least three ways in, and one that is hidden:
- Gun Pits: old crawl trench from the south-west ridge.
- The Halt: behind the railway bank, through the dunes, and through the culvert under the line.
- Kidney Ridge: a dry gully from the south, deep enough to stoop in.
- The Quarry: the upper gallery, which comes out behind the ridge.
- The Dummy Camp: the dip in the north, behind the stacks.

## Mines
Belt A at about x = -125, belt B at about x = +125. Three gaps each, 9 m wide, on the tracks. Rows of mines that show a little in the sand, iron pickets with one wire, plain signs. Bots drive only on tracks and lanes. An anti-tank man can lay more.

## What everybody is good for
- **Heavy tank** (Sherman, Panzer IV): long duels from the ridges round Kidney Ridge. **Light tank** (Crusader, Panzer III): fast; round the flanks, first at a flag. **Valentine**: slow and thick, goes with the men against the Gun Pits.
- **Lorry**: nine men to the front in half a minute. Burns when it is hit.
- **Rifle and sniper**: ridges, water tower, roof of the station. **Submachine gun**: trenches, wagons, galleries. **Machine gun**: along the railway, across the hollow of Kidney Ridge.
- **Against tanks**: a fifth class on this map, with charges and mines. Best where a tank must pass: the gaps, the ramp, the level crossing.

## Light and colours
Sun 24° high in the south-east, warm; shadows long and blue. Sky clear, deep blue above, pale rose just over the horizon. A few thin black columns of smoke far off, from the night. Ground: bone-white and grey gravel, pale yellow sand in the dips, hard white limestone where the ridges break. Clumps of grey-green camel thorn. Every place has its own colour (see above) and something that stands out from afar: big gun barrel, water tower, burnt tanks, crane, nets.

## Order of work
1. Land, ground pictures, light, sea. 2. Models: halt, wagons, dummies, nets, gun, bunker, signs, crane. 3. Quarry cut from a formula. 4. Dressing. 5. Tanks, roads, mines, bots. 6. Pictures from everywhere, faults, frame rate. 7. Battles, second pass. 8. Menu, tests.

## As built
- **Kidney Ridge** shows what is left of the night at the outpost: six-pounder guns, one whole and one knocked out, and a burnt carrier. **At the halt** stand sleepers in stacks, a luggage trolley and a water cart.
- **Between the flags** lie more burnt out tanks to hide behind, and the sand changes its colour: red stony ground on Kidney Ridge, trodden ground in the yard.
- **Work for the graphics card:** 20 views, also the worst ones: 71 to 379 draw calls and 0.28 to 1.33 million triangles; Ruiskoski: 222 to 429 calls and 1.55 to 1.99 million.
- Signs: the sheets with Finnish words (sacks, boxes, wagons, posters) come as wordless copies on all seven new maps (`tools/gen/wordless.py`, `ABROAD` in `src/render/Surfaces.ts`).
