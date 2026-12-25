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
