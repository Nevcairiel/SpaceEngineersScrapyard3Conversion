# The themes: what the check found

Part 2 of the [conversion](2026-12-23-conversion-design.md), done by [its plan](plans/2026-12-25-part-2-themes.md).

## How the track joins

**25 December 2026.** Before the themes were written, two pieces of each kind were stood in a line on the dev
server, one of them raised to make a step. It was measured with SY's `tools/Check-Content.ps1 -Steps load,pieces`,
two runs with all kinds and two more with other heights for ballast 1 to 3. The rails end where the next ones
begin. Only the ballast of the two pieces overlaps.

A step is how far the track's piece stands over the one before it, as it was measured. The ground is part of it.
`Alone` is what the rails, or the car on 1B, 3A and 3B, do without a neighbour. All pairs stood with both pieces
and with no hole between them.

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

- **Every kind joins as the design has it,** rail to rail, and none needed its full box.
- **Ballast 1 is the one with a limit.** Up to 1.64 m its rails stay within what the check allows, and from about
  1.5 m on they move a little more than alone. A track 2 m higher pushes them and can break two blocks: on the
  plain piece in one of two runs, and under the car of 1B in one of two. So `MaxHeightVariation` of its track
  stays at 1 m or less, as the step between two pieces of track is no larger than that.
- **The first join of a line can still be higher.** It counts the limit of the piece that starts it too, which is
  2 m for ballast 1. So on the roughest ground the piece takes, its rails can still be pushed.
- 1B, 3A and 3B move more than the plain pieces, but they do so without a neighbour too.
- Rail Bridge 1C always comes in two parts, as it did in the old mod.

## How rough the ground under the track may be

**25 December 2026.** `MaxHeightVariation` of the track structures decides two things: how high a step between two
pieces that touch can get, and how often a piece finds ground. The step `themes` stood them at each limit, on
1000 jobs of `Trains`. The figures are the share of the rolled pieces that stood. Each comes from 95 to 187 pieces,
so it can be some points off. They are from before part 3: since then a line goes on when its first piece finds no
ground, and at the limits set 1 to 5 points more stand.

| Track | 0.5 m | 1 m | 1.5 m | 2 m | 2.5 m | 3 m | 3.5 m | 4 m | Set to |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `RailTrack1` | 35 % | 48 % | 62 % | 75 % | 81 % | 86 % | 88 % | 89 % | 1 m |
| `RailTrack2` | 10 % | 13 % | 21 % | 25 % | 32 % | 41 % | 50 % | 53 % | 2 m |
| `RailTrack3` | 16 % | 21 % | 26 % | 30 % | 37 % | 49 % | 56 % | 65 % | 2 m |
| `RailTrack4` | 19 % | 27 % | 36 % | 48 % | 54 % | 59 % | 68 % | 70 % | 2 m |
| `BridgeTrack1` | 8 % | 12 % | 12 % | 19 % | 25 % | 31 % | 32 % | 37 % | 4 m |
| `BridgeTrack2` | 5 % | 11 % | 14 % | 20 % | 28 % | 36 % | 42 % | 44 % | 4 m |
| `BridgeTrack3` | 10 % | 16 % | 22 % | 34 % | 37 % | 43 % | 46 % | 50 % | 4 m |

- **None reaches half at 0.5 m,** the step the design aims at. Only `BridgeTrack3` reaches it within its limit.
- **The limits stop where the joins were tried.** Ballast 1 stays at 1 m, as a step of 2 m broke its rails. Ballast
  2 to 4 stay at 2 m, as nothing higher was tried with them.
- **What stands joins.** In the clusters that were spawned no two touching pieces of track had a step higher than
  their limit, and most had a few centimetres.

## What finds no room

**25 December 2026.** The step `themes` planned 1000 jobs of every theme. Each theme found a site for at least 80 %
of its jobs: 810 for `Hangar`, 814 for `Warehouse` and 914 for `ServiceStation`, all others over 960. Every one of
the 206 prefabs stood in a cluster that was spawned. The figures down to the next table are those of part 2 (*The last
run*).

These slots were corrected first, as they were over the limit of 20 %:

| Slot | What changed | No room before | After |
| --- | --- | --- | --- |
| `Industrial`, `Industrial` | Up to 80 m away instead of 60 | 21 % | 19 % |
| `Industrial`, `Pylons` | 4 m of height difference under the standing pylon | 42 % | 37 % |
| `PowerLine`, `Pylons` | The same | 52 % | 47 % |
| `Pipeline`, `PipeRun` | 4 m of height difference under the pipes | 50 % | 38 % |
| `Silo`, `Fences` | Up to 40 m away instead of 25, and the first slot | 30 % | 21 % |
| `WaterTower`, `Fences` | The same | 23 % | 19 % |
| `WindTower`, `Fences` | Up to 40 m away instead of 25 | 21 % | 19 % |

What didn't help was taken back: warehouses and tower cranes up to 80 m away, and the pylons of `Industrial` up to
80 m, which came to 35 %. With these pylons before the buildings they came to 29 %, but the buildings to 22 %.

**Since 26 December 2026 a place is built at the best of four sites,** instead of the first where its anchor stands
(SY `cf08ffd`, run `2026-12-26T00:40:46`). Every theme found as many sites as before. These slots were over 20 %, and
three still are. The anchor of a place always stands, so a place is never empty.

| Slot | No room before | Now | Why some still find none | What would help |
| --- | --- | --- | --- | --- |
| `Trains`, `RailTrack2` and `RailTrack3` | 71 and 66 % | 31 % each | One try for each place in a line, and 2 m of height difference at most | Nothing simple. A place without more track is still a bit of railway |
| `Trains`, the other track | 45 to 60 % | 10 to 19 % | The same | |
| `Pipeline`, `PipeRun` | 35 % | 8 % | One try for each place in a line | |
| `PowerLine`, `Pylons` | 47 % | 16 % | One try for each place in a line | Perhaps a shorter `Gap` |
| `Industrial`, `Pylons` | 37 % | 16 % | The first has eight tries, and each after it one | |
| `Silo`, `Fences` | 21 % | 3 % | The same | |
| `Industrial`, `Warehouses` | 55 % | 23 % | They are large and take 2 m of height difference at most | A deeper foundation |
| `Office`, `TowerCranes` | 32 % | 11 % | The ground differs by more than the 4 m they take | |

**The fallen pylon.** The broken off top of High Tension #02 is held by nothing and hung 2.5 m over the bottom. On
level ground it fell 4.3 m and could lose three blocks. The piece stands 3.5 m deep now, and the top stayed where it
was, 13 times out of 13.

Faults of the prefabs are in the [list of the pieces](pieces.md#faults-of-the-prefabs). The clusters added Rail
Ballast 2C to it.

## The tour

**25 December 2026.** Hendrik flew past three clusters of every theme and found nothing to correct. Two things
came of it:

- **The other bit of pipe at a pipeline faces any way,** as in the old mod. At one place it stood square to the
  line. That stays, and the theme says so.
- **The place was a forest.** Worlds to look at are built in the savannah now (SY, `CheckPlaces.Savannah`). All 51
  clusters and all 215 structures stand there.

After it Hendrik had the vehicles sorted: the Flatliners and the smallest cars have a pool of their own, and
Flatliner #02 lies on its side again, as its author meant it to. No odds changed.

## The last run

**25 December 2026,** SY `ff1c5b5` and this repository at `ad30344`. The check with all its steps passed twice in a
row (`2026-12-25T16:33:46` and `2026-12-25T16:46:47`). What was planned is the same in both, line by line. Every
warning and every figure over a limit has a reason in `tools/accepted.txt`.

- **Rolls.** All 17 themes roll each slot as often as the design says (`tools/compare_themes.py`).
- **Joins.** In the 29 joins of track that stood, the median step was 0.09 m and the highest 1.51 m, between two
  bridges. No hole was left between pieces that touch.
- **SY's suite** passed on the same commits' code: 51 of 51 at the origin, far out and with a damaged table
  (`2026-12-25T16:21:00`, `16:26:37` and `16:32:46`).

- **Reviews.** Opus reviewed each task and the whole part, and Fable the whole part. Neither found anything
  critical or major at the end. Three small points were corrected: two counts in documents, and a test that fences
  and passing pylons stand across the view.

## For part 3

What the engine could do better, as part 2 found it. Part 3 answered all of it, as each point says.

- **A line whose first piece failed was dropped whole.** Every later piece that failed only left a hole. In the
  clusters of 25 December 2026 (run `2026-12-25T10:49:33`) 41 pieces of track were missing: 18 had too uneven
  ground of their own, and 23 were never tried, as the first of their line had failed. Done since, as Hendrik
  chose: a line with an `Offset` goes on to its later places, with a hole beside the piece it starts from. In the
  1000 jobs of each theme (run `2026-12-25T21:49:16`) 421 of 966 pieces of track stood instead of 384, and 1950 of
  2996 pipes instead of 1872. It is not more, as ground that is too uneven for one piece mostly is so for the next.
- **The site and the direction were chosen by the anchor alone,** without a look at whether a line fits there.
  Done since, as Hendrik chose: a place with holes is compared with up to three other sites, and built where most of
  it stands. Of the pieces of all lines 7 % find no room instead of 28 %. Several directions at the same site
  were measured too and gained less, 12 %.
- **How long a job looks for a site.** On average it tried 6 candidates for a lone wreck, 9 to 14 for most places,
  18 for `ServiceStation`, 22 for `Warehouse` and 23 for `Hangar`. At the best of four sites it is 15 to 20 for most, 25
  for `PowerLine`, 28 for `Warehouse` and 32 for `Industrial`. With 96 candidates 19 % of the jobs of the last two
  found none. Hendrik decided to leave it: more than 2 m of height difference would bring the ground through their
  floors. A theme that is too rare in play gets more weight.
- **Each piece of a line takes its height from its own ground, and static ones stand upright.** So track on a slope
  goes in steps. One height or slope for a whole line was measured and dropped: four pieces of track in a row
  find ground that is level enough at 2 to 5 % of the places, and on a common slope pylons and fences would lean.
  That a piece sinks some way deeper to meet its neighbour was dropped as well. The steps are larger than the 29 joins
  above let expect: in the 1000 jobs of each theme (run `2026-12-25T23:54:33`), at the best of four sites, half of those
  between pipes are over 0.57 m and one in ten over 2.24 m. For track these are 0.27 and 1.61 m, for fences up to 0.28
  and 0.88 m.
- **A piece could lie in several ways, and a slot could face several ways.** A car upright or on its side, and a
  vehicle in a hangar facing either end. Done since: the Flatliners and the parked vehicles use it, see
  [the pieces](pieces.md) and the
  [design](https://github.com/Nevcairiel/SpaceEngineersScrapyard3/blob/master/docs/plans/2026-12-25-poses-design.md).
