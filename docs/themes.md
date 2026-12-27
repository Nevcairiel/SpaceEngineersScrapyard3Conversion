# The themes

How the 17 places of the mod came out of the old Scrapyard, how the track joins, and what finds no room. The
[pieces](pieces.md) have a document of their own.

- [What the old mod had, and what became of it](#what-the-old-mod-had-and-what-became-of-it)
- [Why some things spawn more or less often](#why-some-things-spawn-more-or-less-often)
- [What belongs together in a line of track](#what-belongs-together-in-a-line-of-track)
- [How the track joins](#how-the-track-joins)
- [How rough the ground under the track may be](#how-rough-the-ground-under-the-track-may-be)
- [What finds no room](#what-finds-no-room)
- [What to change when a slot finds too little room](#what-to-change-when-a-slot-finds-too-little-room)
- [Left on purpose](#left-on-purpose)

## What the old mod had, and what became of it

The comment above each theme says what the old mod did there and what is different now.

| In the old mod | Here |
| --- | --- |
| 191 spawn groups for planets with 208 prefabs. Water Tower #02 is written twice with the same content | 206 structures, each prefab under its own id. The Cluster Core and the Dummy Grid fall away |
| 35 spawners, each a list from which one group is picked | Pools. A list that held another one is a pool in a pool. The Dummy Grid in a list became the `Chance` of a slot, and a `NothingWeight` where the pool is always used with the same chance |
| 19 actions, each a list of spawners. One was picked, all as likely | 17 themes. The three for civilian vehicles are one with the weight 3 |
| Actions of a building that spawned at a fixed offset from its Remote Control, the same for all buildings of a kind | Pinned slots of the structure, at places measured in the prefab |
| Distances from the middle of the cluster to the middle of a piece | Distances from edge to edge. The figures can't be compared, only what they meant: beside, near or further out |
| Aircraft and harvesters dropped from some metres up | Every piece is set down on the ground |

- **Two spawners were named and didn't exist,** `VehiclePlaneSecondary` at hangars and `WarehouseSecondary` at works, so
  nothing ever spawned there. The aircraft before the hangar and the warehouse at the works stand for them.
- **The list for more track on ballast** had only Rail Ballast 1D, 2D and 3D, and any of them could spawn at any set.
  Each set goes on with its own plain piece here, and set 4 with its own 4C.
- **Excavators** ran the behaviour of the service station, which gave them a car and a dumpster at offsets made for a
  petrol station. That looks like a copying mistake and wasn't converted.
- **New here:** lines for track, pipes, pylons and fences, datapads in lockers, markers, and that farms, wind towers and
  aircraft spawn only where there is an atmosphere.
- **Left out:** the three spawn groups for space (cargo ships, random encounters, drones), as the engine has no clusters
  in space.

## Why some things spawn more or less often

The old lists repeat a name to make it more common, above all the empty dummy. Modular Encounters Systems only asks
whether the name of a group is in the list, so a repeat changed nothing. The maintainer decided that the conversion
takes the chance that **the list means**: a repeated name counts as often as it is written. So somebody who knows the
old mod sees fewer sheds, cranes and second cars. The figures were worked out from the files, not counted in the game.

| Old list | Chance it means, as here | What spawned in the old mod |
| --- | --- | --- |
| Rare vehicle | 7 % | 32 % |
| Second vehicle | 43 % | 82 % |
| Shed beside a building | 21 % | 77 % |
| Tower crane | 15 % | 41 % |
| Excavator | 23 % | 38 % |
| More track on ballast | 67 % | 33 % |
| More track on a bridge | 50 % | 33 % |
| Station benches among the trains | 36 % | 13 % |
| Farm thing, office | 55 %, 50 % | the same |

This binds: the tests hold every pool and theme to these odds (`test_odds`, `test_what_the_themes_roll`), and
`tools/compare_themes.py` holds what the engine rolled to them.

**The weights** are the old frequencies, scaled so that the most common value in a pool is 1. Groups of several prefabs
(the trains) share theirs evenly. A pool in a pool shares its scale with the one that holds it, and its entry has no
`Weight`. The engine then weighs it by what is in it, so each piece spawns as often as if it stood in the outer pool.
`Trains` holds pools only. Each has a `Weight`, as they are equally common whatever is in them, apart from the benches.

Loot counts such as `0-8` are taken as written, both ends included. The old mod left out the upper one, so a little more
can lie in a wreck now.

## What belongs together in a line of track

When one of these is changed, the others have to follow. The tests named find most slips.

- **Without a narrower `Footprint`** ballast 1 to 3 would have holes of 2.5 to 7.5 m in the rails: the pieces are 27.5,
  32.5 and 30 m long and their rails 20, 30 and 24.5 m. So the ragged ballast of two pieces overlaps.
- **The narrowed footprint keeps the full width and height of the piece.** Two pieces of track may overlap, but nothing
  else may stand on the ballast.
- **Only the track that a line goes on with is narrowed.** The pieces in the pools keep their full box, as a line may
  start inside its parent.
- **The `Offset` of a slot profile** is the front end of the set's rails less half the length of the track's footprint.
  So a changed `Footprint` changes the `Offset` in the manifest too (`test_the_rails_meet`).
- **A `Footprint` moves the pivot** to the middle of its own bottom. The `Offset` counts on that.
- **Some holes stay.** Ballast 4 and the bridges join box against box, and their girders and the walkway have ragged
  ends.
- **Pipes** run across their forward and meet at one height (`test_the_pipes_meet`). Pipe #01 has its left end on the
  ground, so it only starts a line that runs to its right.
- **The highway is no line,** as no two ends of its segments match. One ends in a collapsed ramp, and two of the other
  in a row leave 15 m without a full deck.

## How the track joins

Two pieces of each kind were stood in a line on the dev server, one of them raised to make a step. The rails end where
the next ones begin. Only the ballast of the two pieces overlaps.

A step is how far the track's piece stands over the one before it, as it was measured. The ground is part of it. `Alone`
is what the rails, or the car on 1B, 3A and 3B, do without a neighbour. All pairs stood with both pieces and with no
hole between them.

| Kind | Steps tried | Rails or car alone | In the line, the worst | Decision |
| --- | --- | --- | --- | --- |
| Ballast 1 | −2.48 to 1.64 m | 0.06 m, 0.6° | 0.14 m, 0.9° | Joins. Never more than 1 m |
| Ballast 1, at 2.01 m | | | 0.43 m, 2.0°, 2 blocks lost | |
| Ballast 1, start 1B | 0.42 to 1.50 m | 0.16 m, 1.0° | 0.17 m, 1.1° | |
| Ballast 1, start 1B, at 2.00 m | | | 0.29 m, 2.2°, 2 blocks lost | |
| Ballast 2 | −1.80 to 2.60 m | 0.05 m, 0.6° | 0.06 m, 0.6° | Joins, up to 2 m |
| Ballast 3 | −1.82 to 2.00 m | 0.24 m, 2.7° | 0.27 m, 3.0° | Joins, up to 2 m |
| Ballast 3, start 3A | −0.43 to 1.99 m | 0.40 m, 4.7° | 0.45 m, 5.0° | |
| Ballast 3, start 3B | 0.00 to 2.00 m | 0.40 m, 4.2° | 0.44 m, 4.7° | |
| Ballast 4 | −2.41 to 2.28 m | static | 0.00 m | Joins |
| Bridge 1 | −2.25 to 1.72 m | static | 0.00 m | Joins |
| Bridge 2 | −2.00 to 2.16 m | static | 0.00 m | Joins |
| Bridge 3 | −2.33 to 1.97 m | static | 0.00 m | Joins |

- **Every kind joins rail to rail,** and none needed its full box.
- **Ballast 1 is the one with a limit.** Up to 1.64 m its rails stay within what the check allows, and from about 1.5 m
  on they move a little more than alone. A track 2 m higher pushes them and can break two blocks: on the plain piece in
  one of two runs, and under the car of 1B in one of two. So `MaxHeightVariation` of its track stays at 1 m or less, as
  the step between two pieces of track is no larger than that.
- **The first join of a line can still be higher.** It counts the limit of the piece that starts it too, which is 2 m
  for ballast 1. So on the roughest ground the piece takes, its rails can still be pushed.
- 1B, 3A and 3B move more than the plain pieces, but they do so without a neighbour too.
- Rail Bridge 1C always comes in two parts, as it did in the old mod.

### How to try a join before a limit is raised

This is needed for a `MaxHeightVariation` over 1 m on ballast 1 or over 2 m on ballast 2 to 4, and for a new kind of
track.

1. Make a small content mod of its own with a copy of the plain piece, the faction and the schema.
2. Give it the track alone, and pairs of a start and the track. One of the two stands 0.5, 1 or 2 m less deep: the track
   for a step up, the start for a step down. **Never set one deeper.** The rails of ballast 1 to 3 lie 4.5 to 4.6 m over
   the bottom and the pieces stand 3.7 to 3.8 m deep, so 1 m deeper brings the rails into the ground, and the engine
   refuses that.
3. Take a `MaxHeightVariation` of 1 for all, so that the ground adds little, and 1.5 for a pair that finds no place.
4. Take 1B, 3A and 3B as the start as well. They carry a train car over the part where the next ballast overlaps, only
   0.14 to 0.18 m above it.
5. Run the steps `load,pieces` of the content check twice. The step that counts is the one measured, not the one that
   was meant. A pair whose second piece was dropped is no result.

A kind passes when no piece of the pair is over a limit of the check that it isn't over alone, and its largest dynamic
grid (the rails, or the car on 1B, 3A and 3B) moves at most 0.25 m and turns at most 2° more than alone. A kind that
fails at 1 m gets its full box, with holes in the rails.

## How rough the ground under the track may be

A 20 m piece steps by 0.7 m on a slope of only 2°. The maintainer decided that track may have steps and gaps, and that
the engine isn't changed for it. `MaxHeightVariation` of the track structures decides two things: how high a step
between two pieces that touch can get, and how often a piece finds ground.

**How the limits were chosen.** The aim was a step of 0.5 m at most. Each kind began there and was raised by half a
metre at a time until half of the rolled pieces stood, to 4 m at most. On ballast it also never went over the step at
which the join was tried and held. The bridges have nothing dynamic that a step could push, so they went to 4 m, though
joins were tried on them only up to about 2 m.

The figures are the share of the rolled pieces that stood, in 1000 jobs of `Trains`. Each comes from 95 to 187 pieces,
so it can be some points off. **They were measured on an earlier state of the engine,** which built a place at the first
site and dropped a line whose first piece found no ground.

| Track | 0.5 m | 1 m | 1.5 m | 2 m | 2.5 m | 3 m | 3.5 m | 4 m | Set to |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `RailTrack1` | 35 % | 48 % | 62 % | 75 % | 81 % | 86 % | 88 % | 89 % | 1 m |
| `RailTrack2` | 10 % | 13 % | 21 % | 25 % | 32 % | 41 % | 50 % | 53 % | 2 m |
| `RailTrack3` | 16 % | 21 % | 26 % | 30 % | 37 % | 49 % | 56 % | 65 % | 2 m |
| `RailTrack4` | 19 % | 27 % | 36 % | 48 % | 54 % | 59 % | 68 % | 70 % | 2 m |
| `BridgeTrack1` | 8 % | 12 % | 12 % | 19 % | 25 % | 31 % | 32 % | 37 % | 4 m |
| `BridgeTrack2` | 5 % | 11 % | 14 % | 20 % | 28 % | 36 % | 42 % | 44 % | 4 m |
| `BridgeTrack3` | 10 % | 16 % | 22 % | 34 % | 37 % | 43 % | 46 % | 50 % | 4 m |

Now that the engine compares four sites, 70 % of `RailTrack2` and `RailTrack3` stand at the limits set, and 81 to 90 %
of the others. So every kind passes the half. Whether narrower limits, and so smaller steps, would do now was not tried.

**What stands joins.** In the clusters that were spawned no two touching pieces of track had a step higher than their
limit. In the last check these were 42 joins, half of them with a step of 0.21 m at most, the highest 1.64 m.

## What finds no room

The step `themes` of the content check plans 1000 jobs of every theme. A theme should find a site for at least 80 % of
them, and a slot room for at least 80 % of what it rolls. For track half is enough. A piece that is left out does no
harm, it only makes the place poorer, and the anchor of a place always stands. In the clusters that the check spawns,
every one of the 206 prefabs stood.

**Sites.** `Warehouse` finds one for 814 jobs, `Hangar` for 815 and `ServiceStation` for 916, all others for over 960.
On average a job looks at 6 places for a lone wreck, 10 to 20 for most themes, 23 for `Hangar`, 25 for `PowerLine`, 28
for `Warehouse` and 32 for `Industrial`.

**Slots.** These find no room most often:

| Slot | No room | Why | What would help |
| --- | --- | --- | --- |
| `Trains`, `RailTrack2` and `RailTrack3` | 31 % each | One try for each place in a line, and 2 m of height difference at most | Nothing simple. A place without more track is still a bit of railway |
| `Industrial`, `Warehouses` | 23 % | They are large and take 2 m of height difference at most | A deeper foundation |
| `Trains`, the other track | 10 to 19 % | One try for each place in a line | |
| `PowerLine`, `Pylons` | 16 % | The same | Perhaps a shorter `Gap` |
| `Industrial`, `Pylons` | 16 % | The first has eight tries, and each after it one | |
| `Office`, `TowerCranes` | 11 % | The ground differs by more than the 4 m they take | |
| `Pipeline`, `PipeRun` | 8 % | One try for each place in a line | |

## What to change when a slot finds too little room

Try in this order, and only as far as needed:

1. a wider ring,
2. more room between the large pieces,
3. another order of the slots, as an earlier one has the first choice of the ground,
4. more `MaxHeightVariation`, where the floor of the piece allows it.

Rings and counts may change. **The chances may not,** they are those of the old lists. What is still over the limit gets
a line in `accepted.txt` with the reason and a bound 5 points over the measured share, so that a later change that makes
it worse is noticed. If a piece breaks or tips, first find out why: one that is hit by its neighbour is a fault of the
theme, one that does the same alone on such a slope gets a wider bound.

What helped so far: fences up to 40 m away instead of 25 and as the first slot, 4 m of height difference under pylons
and pipes, and up to 80 m instead of 60 for the buildings of `Industrial`. What didn't: warehouses, tower cranes and
pylons up to 80 m away. Pylons before the buildings of `Industrial` took the room from the buildings.

## Left on purpose

- **The other bit of pipe at a pipeline faces any way,** as in the old mod. At one place it stood square to the line.
  The theme says so.
- **`Hangar` and `Warehouse` find no site in 19 % of their jobs.** More than 2 m of height difference would bring the
  ground through their floors, so the maintainer left it. A theme that is too rare in play gets more weight.
- **Track, pipes and fences go in steps on a slope.** Each piece of a line takes its height from its own ground, and
  static ones stand upright. In 1000 planned jobs of each theme, which show more than the few places the check spawns,
  half of the steps between pipes are over 0.57 m and one in ten over 2.24 m. For track that is 0.27 and 1.61 m, for
  fences up to 0.28 and 0.88 m. One height or slope for a whole line was measured and dropped: four pieces of track in a
  row find ground that is level enough at 2 to 5 % of the places, and on a common slope pylons and fences would lean.
