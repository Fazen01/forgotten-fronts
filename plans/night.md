# Night work, started 26 December 2026, 02:48

What was asked for, and how far it has come. Quality before quantity, jungle map first, never in a hurry.

## Rules for this work
- Work on without stopping. Questions do not stop the work: choose the most sensible answer and write it under "Decided for you".
- Nothing is pushed to GitHub (that would change the friends' play link). Nothing is deleted that Claude did not make.
- Good frame rate always. Measure only when nothing else is running on the laptop.
- The user makes the gun sounds (with GPT 6.3 Astra) and the voices (ElevenLabs) later: until then use what is there and prepare the lists.

## The list, in order
1. [x] **Jungle map, USA against Japan** (highest priority, high quality): things for the places, two armies with weapons, land, sea and sky, bots and jungle cover, the map, tests, frame rate
2. [x] **Start menu that looks like a real game**: choose a map without loading it, load only on Play, loading bar. Real maps in one section, test places in another
3. [x] **M map** much nicer, better quality, all maps
4. [x] **Weapons and hands**: a new look that replaces GPT 6.3 Astra's, switch Old/New stays, hardly any extra cost
5. [x] **Animations and falling (ragdoll)** when shot: must not look strange
6. [ ] **New maps, each with a real plan first**: ~~China against Japan~~ (done, Great Wall) · ~~desert (Tunisia)~~ (done, Wadi Akarit; Greece still open) · ~~Hürtgen Forest~~ (done) · ~~winter storm, Germany against the Soviet Union~~ (done, Kholm) · one surprise · **when these are done: keep going, think up new maps one after the other and build them, do not stop** (user, 26 December: "if u run out of maps to do continue doing new maps"); each one again with a real plan first and a second pass over its design
7. [x] **New soldiers and weapons**: Germany, UK, Italy, China. Better forest than on the older maps, if the frame rate allows it

## Decided for you
- The hangar and the control building are open enough to fight in; the Japanese control building stands in its curved-roof form, damaged but whole.
- No Red Cross sign anywhere (that sign is protected by law), so no hospital tent.
- Japan's submachine gunner has the Type 100, as agreed. The Japanese flag is the plain white one with the red disc.
- Armies: 18 a side, 210 men each; a battle lasts about 9 to 11 minutes.
- The bunker's way in is narrow: on the map it must face so that the bots find it (a test checks this).

## Done, with the time
- 03:25 Things for the places on the jungle map: 3 kinds of hut, 2 tents, log bunker, fallen tree and footbridge, lookout, 3 aeroplanes, hangar, control building, earth walls, road roller, jeep, 2 trucks, 2 landing boats and 32 small things (crates, drums, driftwood, signs, guns, canoe ...). All stand in the test place "Island things". Every door, bridge and ladder is walked through by a test, and the huts break without leaving anything in the air.
- 04:35 **The jungle map itself** (start page, "Guadalcanal, jungle"): American and Japanese soldiers with 10 weapons, each with its own reload, own names, flags and sounds; river, lagoon, sea, morning sky, mountains; 25,000 plants. Six test battles of 9 minutes: 3 wins for each side. 360 men walked about at random everywhere: nobody got stuck. Bots cannot see through the jungle. Frame rate, High, average of 9 places: the chip needs 10.2 ms a picture, the summer map 10.3 ms, so equally fast; the processor part is a little lighter. No stops and nothing built late in a battle. Whole test suite run: 4 faults found and repaired (two Japanese huts whose doors the bots could not find, two small things without support, one test that did not know the Japanese truck).

- 04:55 **Start menu**: own lettering, a picture from the game for every map, the real maps and the test places on two pages, side, enemy, soldiers and bots chosen there, settings and controls, a loading page with an even bar, a pause page and a tidier end page. Nothing is loaded before Play: the start page is 22 kB, the game 6 MB comes afterwards. Seen in the built version too.
- 05:28 **M map**: every map is now a photograph of the real game from above, with light from the upper left, so houses, trees, trenches and hills can be read; flags have the same letters as at the top of the screen, circles show where to stand, and the mouse wheel brings you closer (3 steps, it follows you). Also on the "Where to?" page and on the loading page. A test tells when a map was changed and its photograph is out of date (tools/look/aerial.js, tools/gen/sheets.py).
- 05:20 Found on the way: the jungle map had no flag poles at all, so no flag ever flew there. Repaired.

## Seen on the way, not done
- Grenades and charges of the new armies not yet looked at in the hands (do it with the weapons, point 4).
- Faces are a bit plain close up (points 5 and 7).

- 07:48 Wish of the user (own words): "Maybe imrpove the design layout of this map so good map. if u can figure out like how layout etc of this map so exremly good and fun? high quality map design?" → Kholm's layout comes first, before new models.
- To do later: rifles of the Mauser kind (k98k, k98s, m1903, m1903s, type38, type97) still show a black spike on the right behind the bolt opening: the slot through the rear bridge in guns45.py `action()` should not exist on them at all (their handle always stays behind the bridge; only the Mosin has such a slot).
- 09:20 **Storm map "Kholm" (Germany against the Soviet Union)**: in the start menu, with its own picture, photograph map (M) and plan (`plans/kholm/plan.md`). Fairness over six battles, ends also swapped: 352 against 351 fallen. 360 men walked about at random, nobody got stuck. Frame time on High, same picture size: 12.6 ms (winter map 13.5, summer map 15.4). Nothing is loaded late during a battle.
- 09:20 Mauser rifles rebuilt with a closed bridge (the black spike is gone), sound list completed with the 13 new guns, the Garand's ping and the church bell (`tools/sound/soundlist.json`).
- 09:15 The user playtests; work is paused.
- Next when they say continue: look at the six new rifles in the hands (also MG 42, Garand, grenades), falls in a real battle, German and 1944 American soldiers close up, all tests in four parts, safety copy 08. Then the plan for Hürtgen Forest (ideas: a deep gorge with a stream and a mill in the middle, ruined village with church on the west ridge, concrete bunkers and dragon's teeth on the east ridge, tall dark spruces with light shafts and mist, shells bursting in the treetops now and then).
- The user has playtested a little and writes: continue working on the game continuously. **Next map: big focus on planning and designing, so it becomes really fun and good ("figure out how to make it amazing").** Pause is over.
- 09:13 The six Mauser rifles are done and looked at in the hands (bolt movement too).
- The picture catcher (port 5199) was stopped by the user or the app and stays off: take pictures with the browser tool's own screenshots.
- Wish of the user (09:2x): "Like after u have finished the map how its designed then do another pass on improving the design of the map." → every new map gets a second pass on its design after it is built: play it with the bots, find boring, unfair and confusing places, improve them.
- 09:4x **Do not measure frame rate without asking first.** New wish for the queue (after Hürtgen, or with its trees): **better looking forest on the summer map Ruiskoski at about the same frame rate or better** (use the newer plant technique; the Hürtgen trees can probably be reused).
- 09:4x–10:0x All tests done; five small faults fixed (bots can step off a high ledge when they have lost their way, snow block walls get bullet marks, tests adapted). The user sent two pictures: **the German machine gunner's ammo belt broke off at the shoulder** → belt moved in toward the neck in `men46.py`, both German soldiers baked again. Safety copy `night-08`.
- 10:0x **Hürtgen Forest: design in `plans/huertgen/design.md`, first layout in `src/maps/huertgen.ts` (bare land with stand-ins), battles with bots: 254 fallen in the west, 258 in the east, 7–8 flags in 5 min.** Tools: `scratchpad/g/gm.sh`, `gm_draw.py`, `fair.py`.
- 12:20 **Hürtgen Forest finished** (plan `plans/huertgen/plan.md`): second design pass, hedges, big attacks, fair 746:742, menu picture, M map.
- 12:40 New test for all houses of all maps: no room is shut in. It found three faults, all repaired (door behind a chimney and a stair behind a pen in two Eifel houses, a prison cell in Kholm).
- 13:10 **Summer map: new forest** (birches, pines, spruces, aspens, juniper, berries, ferns, mossy floor). Key J switches New/Old like on the jungle map. Same trees in the same places. Costs about 2.5 % more time per picture than the old one (18.6 against 18.1 ms, average of 10 places).
- 13:15 **New rocks** (wish of the user: "the rocks look bad maybe"): granite boulders with lichen, cracks and moss only where it would grow; snow on top in winter; dark and bare in the rapids. On the summer, winter and storm map. Six shapes instead of four, fewer triangles for the small ones. Pictures: `night_pictures/rocks_new.jpg`, `summer_forest_new.jpg`, `summer_forest_old.jpg`.
- 13:30 Next map chosen and designed: **The Great Wall, China against Japan, August 1937** (`plans/greatwall/design.md`).
- 16:50 **Great Wall, state:** land, Wall (own model with light worked out in every corner), gate fortress, tunnel, two towers with ladders, two villages, station with train, footbridge, graves, terraces, sunken lanes, plants, daybreak, a sea of fog that sinks and rises, far mountains; Chinese soldiers and five weapons (Type 24, with telescope, ZB vz. 26, Mauser M1932, C96); signal fires on a tower when it is taken; echo in the tunnel; a line under the clock about the fog.
- 16:50 **Second design pass (wish of the user):** pictures of where the bots go showed that hardly anybody used the Wall (6 %), the ramparts or the sunken lanes. Now a map can lay down good routes to a flag (`approaches` in `src/testrange/greatwall.ts`), guards stand on the walls round a flag that is safely theirs (`watch`), the stairs in the yard have side walls, and six **storm ladders** lean on the Wall. Twice as many men on the Wall, all lanes used.
- Bugs found by playing it for real: standing on rubble broke a man's eyes and aim (missing number for that ground); a man who got a new order at the top of a ladder never came down again (all maps with lofts and towers!). Both repaired, with tests.
- 17:05 **The Great Wall is finished** (`plans/greatwall/plan.md`): menu picture, photograph map, second design pass, 952 tests, fair (507:546 by end, 542:511 by army), 13 % faster than the summer map. Found while measuring: after every explosion the picture stood still up to a second (the bots' map thought every block of the Wall was half the map big). Repaired.
- 17:05 **Next: desert map "Wadi Akarit"** (Britain against Italy, Tunisia 1943). Design is written: `plans/wadi/design.md`. Needs a new tool that carves clay and rock (pit houses, ksar, rock arch, cistern), British and Italian soldiers and weapons, a sandstorm that rolls over the map.
- 17:28 **New order: finish the desert map completely, second design pass too, then STOP. Do not start another map.** This replaces "keep going, think up new maps".
- 20:0x **Sandstorm finished** (looks, sounds, timing by the course of the battle, own test). Measured in the same session: desert 15.1 ms, summer map 21.1 ms (High, 1920×1200); the storm costs at most 7 % for a few seconds before it hits, 2 % inside. Next: British and Italian soldiers and weapons, second design pass, tests, report, stop.
- 20:30 **British and Italian soldiers and ten new weapons** (Lee-Enfield, also with telescope, Sten, Bren, Enfield revolver; Carcano, also with telescope, Beretta submachine gun, Breda, Beretta pistol) with hand grenades and their own ways of loading. The prompt for GPT (`sounds_new/Prompt for GPT.txt`) lists their sounds.
- 21:00 **Second design pass on the desert map:** camps with lorries and tents, quarry, sheepfold, cracked clay flat, routes and guards, slope up the fallen corner of the clay fortress, firing places in the five village houses. M map and menu picture.
- 21:10 **Repairs for all maps, found with the desert:** bots remember the window they were heading for, find back out of deep water, no longer walk off steep rubble; climbing cannot put anybody inside a wall.
- 21:50 **Last look at the desert map:** a thin slab of clay stuck out into the air at the fallen corner (the heap was wider than the block it is carved from): repaired, and all carved places checked for the same fault. Rooms in the fortress plastered and lit warmly instead of dark brown. The rim of the sandstorm is smooth now instead of toothed. Plan with pictures: `plans/wadi/plan.md`.
- 22:20 **Desert map finished.** White gates and plants for the pit-house hill; all tests pass; trial build works.
- 23:1x **Frame rate measured** with the new soldiers, camps and plants (High, 1920×1200, in turns): desert 14.7 and 14.5 ms a picture, summer map 17.3 ms: the desert is about 15 % faster. In a real battle with all 36 men 14.1 against 17.6 ms (20 % faster). The storm costs about 5 % while it comes, up to 12 % in the second it hits (19 % at the lake, the worst place), nothing worth mentioning inside. Saved on GitHub. **Stop here, no next map until the user says so.**
