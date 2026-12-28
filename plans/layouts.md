# Why some maps are fun and some are not

> The three maps measured here are not a model to copy. Their owner is not sure they are the best ones. The numbers are a rough guide to walking times and sight lines; every new map is judged by whether it plays well itself.

Measured with `tools/map/measure.test.ts` (it walks every map with the bots' own path finder, counts really different ways and looks round from 700 places). Everything on foot; 4.6 metres a second, a mix of walking and running.

## The three favourites in numbers

| | Honkajärvi | Viipuri | Ruiskoski | *Suzhou Creek* | *big maps (4)* |
|---|---|---|---|---|---|
| Soldiers a side | 12 | 18 | 18 | 16 | 24 |
| Flags | 5 | 5 | 5 | 6 | 7 |
| Camp to its nearest flag | 25 s | 17 to 19 s | 36 to 38 s | **8 to 12 s** | **12 to 14 s** |
| Camp to the flag both sides want | 38 to 43 s | 35 s | 42 to 57 s | 20 to 25 s | 35 to 55 s |
| From flag to neighbour flag | 127 to 247 m | 104 to 165 m | 140 to 275 m | **48 to 95 m** | 71 to 252 m |
| Different ways between two neighbours | 7.6 | 3.7 | 7.6 | **2.8** | 4.4 to 6.8 |
| How far one usually sees | 24 m | 24 m | 29 m | **14 m** | 25 to 41 m |
| Longest view from an ordinary place | 122 m | 111 m | 169 m | 81 m | 138 to 210 m |
| Places that see less than 25 m | 1 % | 4 % | 1 % | **11 %** | 0 to 3 % |
| Highest flag above the lowest | 10 m | 3 m | 12 m | 14 m | 1 to 25 m |

## What makes the favourites work

1. **You choose your fight at once.** From each camp two flags lie to the left and to the right, and the third straight ahead. All are in reach within 20 to 45 seconds. Nobody has to walk through one flag to get to the next.
2. **The place in the middle leads to all the others.** Who holds the village, the market or the mill can go on to four places, and is attacked from four.
3. **Near and far at the same time.** One usually sees 25 metres, but almost everywhere there is one direction with a view of 110 to 170 metres. So the man with the submachine gun and the man with the telescope both have work, on the same spot.
4. **Every flag is a place with a name and its own kind of fight.** A church on a hill, a frozen shore, a trench line, a castle with walls one can walk on, a square with streets at its corners. One can say "I am at the sawmill" and everybody knows.
5. **Two or three landmarks stand above everything:** church tower, castle tower, bridge, water tower. One never has to look at the map.
6. **Three kinds of way between neighbours:** the road (quick, seen from far), the ditch, the yards or the forest edge (slow, hidden), and a third that costs something: over the ice, through the ford, over the wall.
7. **Calm ground lies between the flags.** 100 to 200 metres where one can breathe, plan and flank. A flag every 50 metres means shooting without a pause and no plan.
8. **Height is given in small coins.** Three to ten metres are enough: a hill one can attack from three sides. Height decides who sees, not who wins.

## What makes a map boring

**Too small and cramped (Suzhou Creek):** flags 48 to 95 metres apart, the first one 8 seconds from the camp, fewer than three ways between them, one place in nine without any view. The enemy is always just round the corner, one never plans anything, and one house holds three flags, so all fights feel the same.

**Too big without reason (the enlarged maps):** two more flags were hung on the outside of a map that was already complete.
- The camps stayed where they were, now beside a flag nobody has to fight for: 12 seconds away, and boring.
- The new flags lie at the ends. One goes there once, finds nobody, and walks back for a minute.
- The same soldiers spread over seven places instead of five, so in most places nothing happens.
- What was added is more of the same ground: more walking, no new decision.

**Dead ends in general:** a flag with one way in; a height that sees everything and can be reached from one side only; a long way without anything to look at or hide behind; a flank that takes twice as long and ends at the same door as the road.

## The rule book for new maps

- 5 flags for 12 to 18 soldiers a side. A sixth only if the shape needs it.
- Camp to its nearest flag 20 to 30 seconds, to the first flag both sides want 30 to 50.
- 90 to 180 metres on foot between neighbours, with at least three ways that differ **in kind**, not only in place.
- Usual view 20 to 35 metres, and from most places one view of 80 to 170.
- At least one big thing to steer by that is seen from every flag.
- From every flag two or more others can be reached directly.
- No spot commands more than two flags, and each strong point has a way in from behind or below.
- **One idea of the shape that one can say in one sentence.** All three favourites are the same figure: the five on a dice, two flags near each side and one in the middle. It works, but the game has it three times. New maps need another figure.

## What building four new maps taught

Marble Mountain, Dockyard Island, Red Gorge and Railway Bank were each fought over in 24 to 40 bot battles while they grew. What helped most, and will help the next map too:

- **Look at the picture of where men walk and die, not only at the score.** A battle can be even while a third of the map is empty. The floors of two docks, a chapel hill and a whole strip of forest were found that way.
- **A place that is empty needs a reason, not decoration.** A flag on the dock floor and one in the churchyard did at once what ten stacks of timber had not done.
- **A home flag nobody attacks usually hides behind another flag that never falls.** Move the one in front to the attackers' side of its place, and the one behind comes alive as well.
- **Nobody should be seen while he is still in his camp.** From 35 to 95 metres away an enemy saw half to two thirds of the camps; bots never used it, a human sniper would. A broken ring of earth banks, 3 metres high and 24 metres from the middle, open where the roads leave, brings that down to a fifth or less.
- **The floor round a middle flag needs something to kneel behind every 6 to 10 metres.** Bots do not mind 15 to 20 metres of bare floor (a flag changes hands just as often with and without cover), but a player who has to run across it does. Walk every map on foot: the numbers do not show this.
- **Dead corners cost more than they give.** On the Railway Bank the southern edge was pulled in twice, and only then was the whole width of the forest fought over.
- **Look whether anybody uses the houses.** New houses need their firing places worked out (`WRITE=1 ONLY=name npx vitest run --dir tests dens`), otherwise bots walk past every window and a village is only scenery.
- **Fair ground and fair weapons are two things.** Fight every map twice, with the sides swapped: if the same army wins both times it is the weapons; if the same camp wins, it is the map.
- **Half of all men should have an enemy within 60 metres 20 to 40 seconds after they start.** All four maps do.
