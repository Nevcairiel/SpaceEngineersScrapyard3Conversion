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
so it can be some points off.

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
