# The game on two processor cores

Settings, Battle, "Processor cores": 1 or 2. With 1 everything runs as it always did. With 2 the bots look round and find their ways on a second core (a Web Worker), and the first one keeps the picture, the controls, the bodies, the shots and the decisions.

2 is the default where the browser reports at least four logical cores. Where there is no second core to be had, where it does not start, breaks or stops answering, the game carries on with one by itself and says so only in the F3 text ("cores 1, no answer"). The switch works at once, also in the middle of a battle.

## What runs where

| First core | Second core |
|---|---|
| picture, sound, controls, you | ways for everybody (`NavGrid` search, coarse map `Blocks`) |
| bodies of the bots, tanks | who sees whom: rays, leaves, mist and storm (`Perception.glance`) |
| shots, hits, breaking walls, falling trees | what the realistic soldiers fear when they choose a way (`Fears`), for the search only |
| what the bots decide, their aim, cover | |
| memory of what was seen (`Perception.learn`) | |
| changes of the map (`NavGrid.repair`), the lie of the land (`Ground`) | |

The files are in `src/second/`: `Second.ts` is the end on the first core, `Twin.ts` everything that runs on the second, `wire.ts` what they say to each other, `worker.ts` and `start.ts` the few lines for the browser.

The second core has a world of its own: the ground, everything solid, fences one can see through, trees and bushes, the map of the ways, and the tanks with their turrets. It does the same sums with the same code (`Twin` uses the very same `NavGrid`, `Perception`, `Leaves`, `Fears`), so its answers are the same, one or two steps later. It decides nothing and moves nobody.

## What is sent

No shared memory (GitHub Pages does not allow it). Lists of numbers are handed over, not copied.

- **Once, at the start:** the whole still world. Packing it takes the first core 50 to 350 ms while the start screen is up; the second is ready a quarter to two thirds of a second later. Until then one core does everything.
- **With every step:** one sheet of numbers (32 KB, seldom more; it changes hands, nothing is copied): what happened in the order it happened (danger, trodden snow, tanks that moved, new questions for ways), then 17 numbers for each soldier and who knows whom. The same sheet comes back with what was seen written behind it.
- **When something breaks, falls or is built:** which solid things are gone, which are new, which pieces of a fence are broken, which trees lie; and the new squares of the map of the ways.
- **Once for the realistic soldiers:** the lie of the land, as soon as the first core has worked it out (as before, while the start screen is up). The second then draws its coarse map, 0.05 to 0.25 s. Until then the first core looks for their ways, as with one core.
- **Back:** the ways that were found.

## What keeps it honest

- A way that comes back is checked against everything that changed on the map since it was asked for. If it leads through something new it is thrown away and looked for again.
- What was seen does not count when one of the two has died or been moved (4 m or more) since.
- A way that takes more than 240 steps (4 s) is looked for on the first core.
- No answer for 90 steps and 1.5 s, an error, or no start within 7200 steps: the first core takes everything back, together with all open questions. Nobody stands waiting.
- When the second core falls 8 steps behind, no new looks are sent until it has caught up, so nothing piles up.

## Numbers

Battles of 24 against 24 without pictures, on Honkajärvi, Viipuri, Ruiskoski and Provence, in Node with a real second thread (`tools/map/bots.py`). Milliseconds on the first core for one step; there are 60 in a second. Bots, paths, cover and sight together, the first half minute not counted, two battles at a time.

| 16 battles of 2.5 minutes each | 1 core | 2 cores | |
|---|---|---|---|
| average | 1.49 | 1.27 | -15 % |
| of it paths, sight and answers | 0.50 | 0.20 | -60 % |
| of it bots | 0.99 | 1.07 | +8 % |
| 1 step in 100 is over | 4.34 | 3.61 | -17 % |
| 1 step in 1000 is over | 7.69 | 7.08 | -8 % |
| longest step, average of the battles | 15.8 | 13.8 | -13 % |
| longest step of all | 21.0 | 21.1 | |

| average, by map | 1 core | 2 cores |
|---|---|---|
| Honkajärvi | 1.07 | 0.91 |
| Ruiskoski | 1.18 | 0.92 |
| Provence | 1.45 | 1.34 |
| Viipuri | 2.26 | 1.92 |

Classic 1.46 and 1.24, Realistic 1.52 and 1.30. That "bots" gets a little dearer was seen in most rounds of measuring, not in all; why was not found out. It may be the way this tool waits for the other thread.

In the game itself (Chromium without a graphics card, Honkajärvi, one minute, one run each): 0.61 and 0.37 on average, 1 in 100 over 2.7 and 1.2, 1 in 1000 over 5.7 and 4.5, longest 12.6 and 15.9 (both in the first steps). The answers came one step late.

So the gain is a fraction of a millisecond on average, and somewhat fewer long steps. The long steps are not gone: most of what is left is moving the bodies and the browser cleaning up.

### Do they fight as before?

96 battles of 5 minutes, 24 on each side, the same four maps, six seeds.

| | Classic 1 | Classic 2 | Realistic 1 | Realistic 2 |
|---|---|---|---|---|
| battles | 24 | 24 | 24 | 24 |
| first side ahead / second / even | 13 / 8 / 3 | 8 / 9 / 7 | 11 / 8 / 5 | 12 / 5 / 7 |
| fallen a minute, each side | 12.0 | 12.0 | 7.9 | 8.3 |
| flags taken in a battle | 6.7 | 6.5 | 6.4 | 5.8 |
| seconds to the first fight | 46 | 47 | 49 | 54 |
| an enemy could shoot at him % | 42.5 | 42.5 | 31.7 | 31.6 |
| shots a minute, each side | 925 | 924 | 577 | 566 |
| gets nowhere % | 0.08 | 0.07 | 0.11 | 0.10 |
| from asking for a way to having it, ms | 16 | 17 | 24 | 22 |

Nobody was stuck longer than 11 seconds (14 with one core), and in 48 battles with 113 000 ways on two cores the second one never fell silent and no way came too late.

In the first 48 battles three things leaned to one side with two cores: fewer flags (-1.0 +- 0.5), a later first fight (+4.7 +- 2.4 s), and more realistic soldiers who fell upright (+5.4 +- 1.6 %). They had been picked out of about thirty after looking, so 48 battles with new seeds (they are in the table too) were fought to test just these three: +0.2 +- 0.5, +1.3 +- 2.2 s, +1.8 +- 2.4 %. None came back, so it was most likely chance; a small difference cannot be ruled out with so few battles.

## Tried or weighed, and dropped

- **Handing over the world as Rapier writes it down** (`takeSnapshot`): 4 to 35 MB for each map. Now only shapes and places are sent.
- **Sending the world anew with every change:** not tried, it is far too large for that. Only the changes go over.
- **Step 3, the decisions of the bots:** not moved. Thinking takes 0.05 to 0.14 ms a step, all the soldiers together. It reads and writes nearly everything (weapons, comrades, flags, tanks, cover, shouts, bodies), so all of that would have to go to and fro with every step. Sending the little that goes over now already costs about 0.1 ms, so there is nothing to win, and every decision would come later. This was reckoned, not built. What is still dear in "bots" is moving the bodies (0.2 to 1.5 ms, depending on the map), and that has to stay where the shots and you are.
- **Cover** (0.001 to 0.002 ms a step): not worth a message.
- **Physics of the wreckage and tanks:** not touched.

## Still open

- **Not measured where it counts.** All these numbers come from a computer without a screen or graphics card. Please compare 1 and 2 on a laptop; F3 shows which it is and how many steps late the answers come.
- **Only tried in Chromium.** Firefox and Edge were not at hand. It uses nothing special (a module worker, `postMessage` with buffers that are handed over); if Firefox does not start it, the game plays with one core.
- A browser that hides how many cores there are (Firefox can be set to do so) may report fewer than four: there the default is 1. It can still be set to 2.
- **Size:** the second core brings a physics engine of its own: one more file of 4.75 MB (1.75 MB packed), loaded only when two cores are used, and the memory for a second copy of the still world.
- **The start** of a battle takes longer by the packing of the world (50 to 350 ms on the first core, once).
- **Long single steps that remain** on the first core: the browser cleaning up its memory (4 to 8 ms), `NavGrid.repair` when a wall falls (up to 5 ms), the first look through a new kind of fence (`Looks.near`, up to 5 ms), the first steps of a battle. None of them is new.
- Room for cleverer bots: in battles of 14 against 14 the second core is busy 2 to 5 % of the time, so there is plenty.

## How it is tested

`tests/second.test.ts`: the same 1500 looks and 24 ways on both cores on three maps, and the ways of the realistic soldiers; walls, trees, tanks and turrets; a way that is closed while it is on its way back; what happens when the second core breaks, falls silent, talks nonsense or never comes. `tests/second_war.test.ts`: whole battles on four maps. `tests/menu.test.ts`: the default.

The whole suite without the `*bake` tests was run once near the end: 288 of 289 files passed. The one that did not was the new `second.test.ts` itself (it kept the year of the map before, and wanted the traces of who walked where to be exactly alike); it was put right and passes. In Chromium the built game and the development server were tried: the switch clicked in the settings from 2 to 1 and back during a battle, a battle started anew, and the second core stopped in the middle. One core gives the same battle as before this work, shot for shot (the version before and the last one compared on Ruiskoski and Honkajärvi, 1.3 minutes each, with a clock and dice that always run the same).

A short battle on each of the 32 maps: the second core started everywhere and kept up.

Whole battles for comparison, with a real second thread:

    python3 tools/map/bots.py /tmp/battles -m viipuri,ruiskoski -k cc,rr -c 1,2 -n 24 -t 2 -w 0.5 -j 2

`-c 1,2` = with one and with two cores, `-w` = minutes at the beginning that are not measured, `-j 2` = not more than two at a time when the speed counts.
