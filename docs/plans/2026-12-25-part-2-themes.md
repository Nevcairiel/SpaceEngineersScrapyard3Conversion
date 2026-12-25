# Conversion part 2: the themes

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan
> task by task. Steps use checkbox (`- [ ]`) syntax for tracking.

**25 December 2026 · Approved by Hendrik and done the same day,** see [what the check found](../themes.md).
The plan was reviewed by Opus and Fable, twice each, findings worked in.

**Goal:** The 206 pieces come into the world as 17 kinds of places, composed by hand, checked on the dev server
and seen by Hendrik.

**Architecture:** The content check in SY learns to measure lines, to look for a site for every theme and to
spawn whole clusters. With it the joins of the track are tried first. Then the themes are written as XML in
SY-Content, held to the odds of the old lists by tests, and corrected until the check has nothing left to say.

**Tech stack:** Scrapyard content XML, C# 6 mod scripts, PowerShell 5.1, Python 3.11 without packages, the Torch
dev server.

**Spec:** [the design](../2026-12-23-conversion-design.md), *Part 2*, *The mod as an example* and *How it is
checked*, with [what part 1 found](../pieces.md).

*SY* is the engine's repository, *SY-Content* this one. `Work` is the folder next to both for what no commit
holds.

## Global constraints

- No prefab is edited. The engine's `ScrapyardCore` stays as it is, unless a fault in it blocks this part.
- `tools/convert.py` is not run. The XML under `Content` is the source.
- Chances are what the old lists mean, unless the design's table says *new*.
- LF line endings. No comment inside a text element of the XML. Lines of 120 characters at most.
- Every file, theme and value that isn't obvious has a comment, as the design's *The mod as an example* asks.
- C# 6 and the script whitelist for everything under `mods`.
- Never two Torch servers at once. Only `SY-Torch-DevServer` is used.
- Conventional Commits, no attribution lines, no push. A commit in SY takes the scope `tools`.
- Nothing in `Work` or in Hendrik's saves is deleted without asking.
- Reviews follow *Reviews* in SY's `CLAUDE.md`. Opus reviews each task before the next one starts, Fable the
  whole part at its end.

## Review focus

1. **A theme that finds no site on some ground.** The check must say how often and go on, not end as failed run.
   Task 2.
2. **A rare piece that is never rolled or never finds room.** It must be named as never stood. Task 3.
3. **A line whose middle piece finds no ground.** Its hole must be told, and the step measured across it. Task
   1.
4. **A slot that is rolled too seldom to judge.** Three vehicles must not make a limit of 80 %. Task 2.
5. **A mistyped theme or structure in `-Only`.** The run must fail, not pass with nothing checked. Task 2.
6. **A `Ref` to a pool that can give nothing, in an anchor.** The engine rejects the theme. A test in Python
   says so without a server. Task 4.

## Decided here

**The odds**

- **"Up to N at a chance each"** is written as `Count="N"` on a pool that can also give nothing. `Count="0-4"`
  would make every number as common, which is something else. `FarmThings` is such a pool already. The offices
  get a second pool around theirs, `MoreOffices`, with `Offices` and `NothingWeight` at 1 each.
- **The exact chances** are 6/11 (.5455) farm thing, .2073 shed, .0712 rare vehicle, .4340 secondary vehicle,
  .1489 tower crane, 3/13 (.2308) excavator, 2/3 track on ballast, 1/2 track on a bridge. The second civilian
  vehicle is the mean of 0, .0712 and .4340, .168. The XML has them to four places.

**Track**

- **A second structure for each set's plain piece:** `RailTrack1` to `RailTrack4` and `BridgeTrack1` to
  `BridgeTrack3`, without slots. The pieces of a set get a line to it. So a piece of plain track can start a
  line too, and nothing leads back to itself.
- **The line** runs from the front end of the set's rails, with `Direction="0"` and `Yaw="0"`. Without a `Yaw`
  the first piece would face anywhere. The figures were read from the blocks of the prefabs, with *z* along the
  rails, forward being −z, from the middle of the piece's box:

  | Set | Box, width × length | Rails, z | `Footprint` of the track, z | `Offset` z of the first |
  | --- | --- | --- | --- | --- |
  | Ballast 1 | 17.5 × 27.5 | −11.96 to 8.04 | the rails, 20 m | −21.96 |
  | Ballast 2 | 20 × 32.5 | −14.71 to 15.29 | the rails, 30 m | −29.71 |
  | Ballast 3 | 17.5 × 30 | −12.66 to 11.84 | the rails, 24.5 m | −24.91 |
  | Ballast 4 | 7.5 × 40 | −20 to 20 | none, its box | −40 |
  | Bridge 1 | 7.5 × 60 | −30 to 30 | none | −60 |
  | Bridge 2 | 7.5 × 60 | −30 to 30 | none | −60 |
  | Bridge 3 | 7.5 × 40 | −20 to 20 | none | −40 |

  A narrowed footprint keeps the box's full width, and its lowest y stays 0. The pivot moves to its middle,
  which is what the offsets count on.
- **Rail Bridge 1A and 1B** get `<Pivot x="0.30" … />` and `<Pivot x="-0.19" … />`, so that their track lies
  over that of 1C.
- **The rule for the trial** (task 1). A kind passes at a step when no piece of it is over a limit of the check
  that it is not over alone. The rails of ballast 1 to 3 are a loose grid, and the largest of their piece, so
  `moved` and `turned` are theirs: they may move 0.25 m and turn 2° more than alone, in both pieces of the pair.
  On 1B, 3A and 3B the largest grid is the car, which is held to the same. The other four kinds have no loose
  grid and are judged by lost blocks and the static limits.
  - It passes at all steps up to 1 m: it joins as in the table.
  - It fails at one of them: its track keeps its full box and the offset goes to the sum of the two half
    lengths. The trial then runs again for that kind.
  - What only 2 m does is noted. Task 6 reads it again if the limits of the track end above 1 m.

**Pipes**

- Each of the three `Pipes` starts a line to its right (`Direction="90" Yaw="0"`) of `PipeRun`: second
  structures `PipeRun02` and `PipeRun03` at 1 each, `NothingWeight` 0.5. That is one gap in five. The first
  piece of a line is never a gap. `Count="2-5"`, so 3 to 6 with the one that starts it.
- `Offset` x is 26.25 from Pipe #01, whose box reaches 13.75 m to each side, and 25 from the others with 12.5 m.

**The slots of the themes**

- Large pieces come first in a theme, as an earlier slot has the first choice of the ground. The exact rings:

| Theme | Anchor | Slots, in this order |
| --- | --- | --- |
| `Trains` | `Trains` | None. The track is a slot of the pieces: `Count="1-4"`, chance 2/3 or 1/2 |
| `Pipeline` | `Pipes` | `PipesB` at 40 to 120 m. `RareVehicle` |
| `PowerLine` | `Pylons`, `Count="3-5"`, line with `Gap="60-90"` | `Aircraft` at 20 to 60 m, with an atmosphere. `RareVehicle` |
| `Highway` | `Highways` | None. The vehicles are slots of the segments |
| `Hangar` | `Hangars` | `Aircraft` at .4340, pinned to the ground at z −33, in front of the open door, with an atmosphere |
| `ServiceStation` | `ServiceStations` | `MaybeShed` |
| `Industrial` | `Industrial` | `Warehouses` at 50 % and 15 to 40 m. `Industrial`, `Count="5"`, 10 to 60 m, `Spacing="5"`. `PassingPowerLine`. `Dumpsters` at 5 to 15 m. `RareVehicle` |
| `Warehouse` | `Warehouses` | `Industrial`, `Count="2"`, 10 to 50 m, `Spacing="5"`. `PassingPowerLine` |
| `Office` | `Offices` | `TowerCranes` at .1489, 10 to 40 m. `MoreOffices`, `Count="4"`, 10 to 50 m, `Spacing="5"`. `Excavators` at .2308, 5 to 20 m. `Dumpsters`, 5 to 15 m. `RareVehicle` |
| `Silo` | `Silos` | `WindTowers`, 10 to 25 m. `FarmThings`, 10 to 50 m. `MaybeShed`. `YardFence`. `RareVehicle` |
| `WaterTower` | `WaterTowers` | `FarmThings`, `Count="2"`, 10 to 50 m. `MaybeShed`. `YardFence` with `Count="3"` |
| `WindTower` | `WindTowers` | `MaybeShed`. `YardFence` |
| `Watchtower` | `Watchtowers` | `Outhouses`, 8 to 15 m. `MaybeShed` |
| `Billboard` | `Billboards` | `RareVehicle` |
| `Aircraft` | `Aircraft` | None |
| `CivilianVehicles`, `Weight="3"` | `CivilianVehicles` | `RoadVehicles` at .168, 5 to 15 m |
| `MilitaryVehicles` | `MilitaryVehicles` | None |

- **Slot profiles** in the manifest hold what several themes share. The slot itself names the pool.
  - `MaybeShed`: chance .2073, 10 to 20 m. Pool `Sheds`.
  - `RareVehicle`: chance .0712, 5 to 15 m. Pool `RoadVehicles`.
  - `YardFence`: `Count="4"`, line at 10 to 25 m with `FaceParent="true" Direction="90"`. Pool `Fences`.
  - `PassingPowerLine`: `Count="2-3"`, line at 20 to 60 m with `FaceParent="true" Yaw="90" Gap="40-60"`, so that
    it passes the site and doesn't run into it. Pool `Pylons`.
- **`Defaults Spacing="2"`,** so that a vehicle doesn't touch the next wall. Pieces of one line and fixed pins
  are not held to it.
- **Conditions.** `Atmosphere` `Required` on `Silo`, `WaterTower`, `WindTower` and `Aircraft`, and on the two
  aircraft slots elsewhere.
- Rings and counts may change in task 7 when the check finds too little room. The chances may not.

**What becomes of `convert.py`**

- It stays for reference with `corrections.py`, as the design says. The two tests that hold `Content` to its
  output go, and so do the three that try its own functions. All tests that check what stands in `Content` stay,
  and read it from the files alone. The tasks name those that the themes change.
- `compare_measures.py` takes the facing of a piece from the XML, no longer from `corrections.py`. It would be
  wrong after the first `Yaw` that is changed by hand.

**The check**

- **Room for lines and rings is judged by the step `themes` alone.** In the steps `pieces` and `clusters` only a
  piece in a pinned slot is over a limit when it is dropped. Else every piece of a track set would be, as few of
  the 200 places take two pieces in a row.
- **An accepted line for a piece counts wherever it stands.** The lines of whole clusters take the same form as
  those of single structures, so the 100 or so accepted lines hold for them too.
- **The design's shares are limits of the check:** more than 20 % of the jobs without a site, or more than 20 %
  of the rolled pieces of a slot without room. What misses one needs a line in `accepted.txt` with a bound. For
  track that bound is 50. So a later change that makes it worse is noticed.
- **Five jobs at each of the 200 places,** not one. A vehicle at 7 % would be rolled 14 times in 200.

## Files

**SY** (`…` is `mods/ScrapyardTests/Data/Scripts/ScrapyardTests/Tests/Content`)

| File | What for |
| --- | --- |
| `…/LineJoins.cs` (new) | Steps and holes of the lines of a plan. Pure |
| `…/CheckLines.cs` | The texts and limits of the new lines |
| `…/ThemeJobs.cs` (new) | One placement job for a given theme, without a spawn |
| `…/ThemeTally.cs` (new) | Counts what was rolled, stood and dropped. Pure |
| `…/ContentThemesCheck.cs` (new) | Step `themes` |
| `…/ClusterCover.cs` (new) | Which clusters show every piece. Pure |
| `…/ContentClustersCheck.cs` (new) | Step `clusters` |
| `…/SpawnGroup.cs` (new) | Spawning, watching and removing a group, moved out of `ContentPiecesCheck` |
| `…/TourLayout.cs`, `…/ContentTourCase.cs` (new) | Step `tour` |
| `…/ContentRequest.cs`, `…/CheckWorld.cs`, `../GameTestList.cs` | The new steps, `Only` with themes |
| `tools/Check-Content.ps1`, `tools/RunChecks.ps1`, `tools/Test-RunChecks.ps1` | The new steps and limits |

Tests go into `projects/ScrapyardUnitTests/ContentChecks`, one file for each pure class.

**SY-Content**

| File | What for |
| --- | --- |
| `Content/Scrapyard/Themes/Railway.xml` | `Trains` |
| `Content/Scrapyard/Themes/Lines.xml` | `Pipeline`, `PowerLine` |
| `Content/Scrapyard/Themes/Roads.xml` | `Highway`, `ServiceStation`, `Billboard` |
| `Content/Scrapyard/Themes/Works.xml` | `Industrial`, `Warehouse`, `Office`, `Hangar` |
| `Content/Scrapyard/Themes/Farm.xml` | `Silo`, `WaterTower`, `WindTower`, `Watchtower` |
| `Content/Scrapyard/Themes/Wrecks.xml` | `Aircraft`, `CivilianVehicles`, `MilitaryVehicles` |
| `Content/Scrapyard/Stories.xml` | The datapads |
| `Content/Scrapyard/Structures/Trains.xml`, `Roads.xml`, `Buildings.xml` | Track, pipes, `MoreOffices` |
| `Content/Scrapyard/Manifest.xml`, `Loot.xml` | Files, slot profiles, spacing. Datapads in lockers |
| `tools/content.py` (new) | Reads `Content`: pools, structures, odds |
| `tools/compare_themes.py` (new) | Holds `Themes.txt` against the odds in the XML |
| `tools/compare_measures.py`, `tools/accepted.txt` | See above |
| `tools/tests/test_content.py` (renamed from `test_convert.py`), `test_themes.py` (new) | Tests |
| `docs/themes.md` (new) | What the check found, and the list for Hendrik |

---

### Task 0: commit the plan

- [ ] Commit the approved plan in SY-Content: `docs: plan the conversion of the themes`.
- [ ] Change the handoff's next step in SY: `docs: name the themes as the next step`.

### Task 1: measure lines, and try the joins (SY)

**Interfaces, produces**

- `LineJoins.Of(ClusterPlan plan) -> List<LineJoins>`, one for each line. It has `string Ref`, `int Parent` (−1
  for an anchor's own line), `int Pieces`, `List<double> Steps, Holes`. The joins are those between consecutive
  placed pieces of the line, and first the one between the parent and the first piece if the line has an
  `Offset`.
  - A step is the height of the later pivot over the earlier, along the mean of their two ups, so the planet's
    curve doesn't count.
  - A hole is `MapRect.Gap` of the two footprints.
- `CheckLines.Line(string mod, string head, LineJoins line)` gives `<head>, line RailTrack1 of piece 0: 3
  pieces, steps 0.12 -0.31 m, holes 0.0 20.0 m`. It has no limit. `Pieces.txt` gets one after the pieces of a
  spawn that has lines.

- [ ] **Step 1:** Unit tests `LineJoinsTests`, on plans made with `PlanContent`: a line of three on level ground
  has steps 0 and holes 0; a piece 0.5 m higher gives `0.5` and then `-0.5`; a gap in the middle gives one join
  with the hole as long as the piece that is missing; a line with an `Offset` starts with the join to its
  parent; one with a `Distance` does not; an anchor's line has parent −1; two lines give two entries. In
  `CheckLinesTests`: the text above. Expect failures, write both, expect passes.
- [ ] **Step 2:** Run the content check on `mods\ScrapyardExample`. Expect the findings it had before, and no
  line about a line: its structures have none.
- [ ] **Step 3:** Write the trial as a content mod of its own in `Work\SY-Phase12-Part2-Work\TrackTrial`, with
  an `Id` of `TrackTrial` and copies of the seven plain prefabs and Rail Ballast 1B, 3A and 3B, the faction and
  the schema. For each kind:
  - the track alone,
  - a start with its full box and a line to the track, which has the `Footprint` and `Offset` of the table. They
    have the same `GroundOffset`, or one of them stands 0.5, 1 or 2 m less deep: the track for a step up, the
    start for a step down.
  - No piece is ever set deeper. The rails of ballast 1 to 3 lie 4.5 to 4.6 m over the bottom and the pieces
    stand 3.7 to 3.8 m deep, so at 1 m deeper the rails are in the ground, and the engine refuses that.
  - `MaxHeightVariation` is 1 for all, so that the ground adds little.
  - for ballast 1 and 3 also 1B, 3A and 3B as the start, alone and with the track 0 to 1 m up. They carry a
    train car over the part where the track's ballast overlaps, only 0.14 to 0.18 m above it.

  Ids are like `Ballast1 up 0.5`. Everywhere else the start is the plain piece, as the rails lie alike in all
  pieces of a set.
- [ ] **Step 4:** Run `Check-Content.ps1 -Mod <TrackTrial> -Steps load,pieces` twice. The step that counts is
  the one measured, not the one in the id. Each pair must have been measured with both pieces standing: a
  dropped track is no result. A pair that finds no place gets a `MaxHeightVariation` of 1.5.
- [ ] **Step 5:** Judge each kind by the rule under *Track* and run what failed again box against box. Write the
  table of steps, rail movement and lost blocks into `docs/themes.md`, with the decision for each kind. If one
  fell back, correct the design's *Joining track* and this plan's table. Commit these in SY-Content: `docs:
  record how the track joins`.
- [ ] **Step 6:** Run SY's full suite, expect it to pass. Commit in SY `feat(tools): measure the joins of a
  line`, with the notes.

### Task 2: look for a site for every theme (SY)

**Interfaces**

- Consumes: `CheckWorld`, `CheckPlaces`, `CheckLines`.
- Produces: step `themes`, case `content-themes`, file `Themes.txt`.
- `CheckWorld.Themes`, the mod's themes in the order of the registry. `-Only` takes ids of structures and
  themes. `CheckWorld.Open` fails with `the mod 'X' has no structure or theme 'Y'` for an id that is neither. A
  step passes with an empty file when `Only` leaves it nothing.
- `ThemeJobs(CheckWorld world)` with `PlacementJob Start(ThemeDef theme, int seed, int place, Reservations
  reservations, Action<ClusterPlan> planned)`. It gives the job a registry with this theme only and the same
  structures and pools, the default `DirectorSettings` and site checks as the director has them, and a `Spawn`
  that hands over the plan and starts nothing. The player stands still at the place.
- `CheckLines.Dropped` ends with ` OVER: dropped` for a pinned slot only.
- `ThemeTally(ThemeDef theme)` with `void Rolled(RolledCluster rolled)`, `void Planned(ClusterPlan plan)`, `void
  NoSite()`, and a list of `SlotTally { string Name; int Rolled, Clusters, Stood, Dropped; }`. A slot's name is
  `slot <n> <ref>`, with its number in the theme or in its structure. The slots of a theme's structures are
  counted under the theme, those with the same number and ref together. The pool of a slot that has its entries
  written in it is called `entries`. An anchor that is a line counts too, as `anchor <ref>` and without its
  first piece, which the site was chosen for. Else a power line of one pylon would pass.
- `Themes.txt`:

```
Theme Silo: sites at 903 of 1000, 11 candidates on average
Theme Silo, piece slot 3 Sheds: rolled 0.207 a cluster, 187 at the sites, 171 stood
Theme Hangar: sites at 512 of 1000, 41 candidates on average OVER: sites missed 49 %
Theme Hangar, piece slot 1 Aircraft: rolled 0.434 a cluster, 222 at the sites, 160 stood OVER: no room 28 %
```

- Accepted: `Theme Hangar: sites missed up to 55 | …`, `Theme Hangar > slot 1 Aircraft: no room up to 35 | …`.

- [ ] **Step 1:** Unit tests. `ThemeTallyTests`: two slots with one pool stay apart; the track of four
  structures counts as one slot; a gap in a line counts as nothing; a line not started counts every piece as
  dropped; an anchor line of 4 with 2 dropped counts 3 rolled and 2 dropped, and an anchor that is no line has
  no entry; 5 rolled pieces of which 3 are dropped give no `OVER`, 20 of which 5 are dropped give `no room 25
  %`, and 20 of which 4 are dropped give none. `ContentRequestTests`: the new steps are known, `themes` and
  `clusters` run by default, `tour` does not. `CheckLinesTests`: a dropped truck of a hangar is over, a dropped
  track is told and is not. `Test-RunChecks.ps1`: `no room 28 %` is accepted by `up to 35` and not by `up to
  25`, a line for one slot does not cover another. Expect failures, write it, expect passes.
- [ ] **Step 2:** Write the case. For every theme it rolls 20,000 clusters with `ClusterRoll.Roll` for the
  figure `rolled … a cluster`, then runs 1000 jobs, five at each of the 200 places, each with a seed of its own
  from the theme's id. At most 40 ms of work in one update. A theme whose conditions don't hold on the test
  world's planet gets the line `Theme X: not on this planet`.
- [ ] **Step 3:** Add the step to `Check-Content.ps1`, with `sites missed` and `no room` as limits with a
  figure, and the unit `%`. Raise the default `-TimeoutSeconds` to 3600.
- [ ] **Step 4:** Run it on `mods\ScrapyardExample` with `-Steps load,themes`. Expect the Farm's `slot 3
  FencePanels` at 3.36 a cluster within 0.05: 0.8 × (1 + 4 × 0.8), as its pool gives nothing one time in five.
  SY's notes under *Finding a site* have 90 % of sites over these two themes and the add-on's Paddock, which was
  the worst, so both should have more. The limits it passes are the example's own business and are only noted.
- [ ] **Step 5:** Run it with `-Only Fram`. Expect `RESULT: failed` with that id.
- [ ] **Step 6:** Run the full suite. Commit `feat(tools): look for a site for every theme`, with the notes.

### Task 3: spawn every theme (SY)

**Interfaces**

- Consumes: `ThemeJobs`, `LineJoins`, `CheckLines.Line`, `PieceWatch`.
- Produces: step `clusters`, case `content-clusters`, file `Clusters.txt`.
- `SpawnGroup(IList<ClusterPlan> plans, long founder, HashSet<long> before)` with `IEnumerable<string> Run()`,
  `IList<PieceStanding> Stands`, `int Strangers`. It is moved from `ContentPiecesCheck.Group`, which uses it
  from then on.
- `ClusterCover(ContentRegistry registry, IList<ThemeDef> themes, PlanetInfo planet)` with `bool Next(out
  ThemeDef theme, out int seed)`, `void Stood(ClusterPlan plan)`, `IList<StructureDef> Never`.
  - It gives three clusters of each theme, with the seeds 0, 1 and 2.
  - Then, for each structure that some theme can give and that has not stood, the next seed whose roll has it,
    from 3 on. The theme is the first that can give it. It stops after 20,000 seeds or 10 tries for one
    structure.
  - `Never` are the mod's structures that did not stand in any plan, whether no theme gives them or they found
    no room.
- A line in `Clusters.txt` has the form of `Pieces.txt` with the cluster in it: `(NPC-SY) Silo #01, theme Silo
  seed 2, place 17, slope 3.1°, piece 0 (NPC-SY) Silo #01: moved …`. A piece in a **pinned slot of a structure**
  is written under that structure with its number, as in `Pieces.txt`. Every other piece is written under its
  own id as `piece 0`. So the accepted lines of `Pieces.txt` fit.
- A line for each line, as in task 1. A dropped piece has a line too, as in `Pieces.txt`.
- `<structure>: never stood OVER: never stood`, with `never stood` as a limit without a figure.
- With `-Only`, the themes named are spawned, three clusters each and what covers their own structures. Without
  a theme among the ids the file is empty.

- [ ] **Step 1:** Unit tests `ClusterCoverTests`, with content from `PlanContent`: three clusters of each theme
  come first; a structure with a weight of 0.02 is asked for by a seed that rolls it; one that never stands ends
  in `Never` after 10 tries; one no theme gives is in `Never` at once; a second structure of the same prefab
  counts by itself. `CheckLinesTests`: a truck pinned in a hangar has the hangar's id and its number, a shed
  beside it its own id and 0. Expect failures, write it, expect passes.
- [ ] **Step 2:** Move `SpawnGroup`. Run `-Steps load,pieces` on the example before and after. Expect the same
  pieces at the same places.
- [ ] **Step 3:** Write the case. Up to 16 clusters stand at once, far apart: the jobs of a group share their
  `Reservations`. A job gives its own back when it ends without a spawn, so the case reserves the circle of each
  plan again under an id of its own. A job starts at a place worked out from its theme and seed and takes the
  next one when it finds no site.
- [ ] **Step 4:** Run it on the example. Expect every structure that a theme gives to stand, and lines for the
  fences of the Farm.
- [ ] **Step 5:** Break it once in a copy: set the weight of an entry to 0. Expect `never stood` for it.
- [ ] **Step 6:** Run the full suite. Commit `refactor(tools): share the spawning of a group` and `feat(tools):
  spawn every theme of a mod`, with the notes.

### Task 4: read the content for itself (SY-Content)

**Interfaces, produces**

- `content.Content(folder=CONTENT)` with `files`, `manifest`, `pools`, `themes`, `slot_profiles`, `structures`
  (id → element, an id being `Id` or else `Prefab`), `prefabs` (prefab → its elements), `weight(entry)`,
  `shares(ref) -> Counter` and `meant` left in the tests.
- `content.rolled(theme) -> dict[str, float]`, pieces a cluster for every slot and every anchor line, under the
  names of `Themes.txt`. It is worked out from chances, mean counts and weights, with the profile's values where
  a slot has none. The planet has an atmosphere. The first piece of a line and an anchor are never nothing.
- `content.anchors_that_give_nothing() -> list[str]`, the themes whose anchor is no line and reaches a pool with
  a `NothingWeight`.
- `compare_themes.py <Themes.txt>` prints every slot whose `rolled` differs from the XML's by more than 0.02,
  and every slot that one side lacks. Ends with 1 if there is any.

- [ ] **Step 1:** Rename `test_convert.py` to `test_content.py` and move its reading of the XML to `content.py`.
  Drop `test_the_files_are_what_the_script_writes`, `test_tells_of_files_it_does_not_write`,
  `test_corrections_by_hand`, `test_the_floor_sets_how_rough_the_ground_may_be` and
  `test_two_hyphens_in_a_comment`. `test_text`, `test_every_file_is_listed`, `test_notes_on_single_pieces` and
  `test_only_these_stand_at_another_depth` go over the files in `Content` instead of those `convert.build` would
  write. `test_each_prefab_is_one_structure` becomes: each prefab has exactly one structure under its own id.
  `pieces` holds those only, so that `test_rougher_ground` and the others keep their meaning when second
  structures come. `test_every_reference_is_there` looks the names up in `structures`, which has all of them.
  `test_facing` no longer compares with `corrections.py`; the tests of the single kinds hold the facings.
- [ ] **Step 2:** `compare_measures.py` measures each structure in `Content` with the `Yaw`, `Up`, `Forward`,
  `Pivot` and `Footprint` it has there. `prefab_measure.measure` gets `footprint=None`, a pair of corners from
  the default pivot: the box and pivot the engine reports are then those of the new box (`PieceMeasurer`). Test:
  with the last `Measures.txt`, 0 differences. With a `Footprint` of z −11.96 to 8.04 the pivot of Rail Ballast
  1D lies 1.96 m further forward and its box is 20 m long. It takes `Clusters.txt` as well as `Pieces.txt` for
  the number of parts, where a piece that is not in the file is no finding. Test: a line of `Clusters.txt` with
  one part more than the script counts is told.
- [ ] **Step 3:** Tests in `test_themes.py` on small XML written in the test: `Count="2"` at `Chance="0.5"` on a
  pool with one entry at 1 and a `NothingWeight` of 1 rolls 0.5; a line with `Count="3"` on that pool rolls 1 +
  2 × 0.5; the same as an anchor rolls 2 × 0.5; a slot takes `Chance` from its profile; an anchor on
  `FarmThings` is named by `anchors_that_give_nothing`. Expect failures, write it, expect passes.
- [ ] **Step 4:** Run all tests, expect passes. Commit `refactor: read the content from its files alone`, then
  `test: work out what a theme rolls`. The readme's section on the script changes in the first.

### Task 5: write the themes (SY-Content)

All but the lines of the track and the pipes. `Trains` and `Pipeline` come in task 6.

**Interfaces**

- Consumes: `content.py`, steps `themes` and `clusters`.
- Produces: 15 themes with the ids, slots and values under *The slots of the themes*.

- [ ] **Step 1:** Tests in `test_themes.py` against the old lists, which they read:

```python
def test_what_the_themes_roll(self):
    for theme, slots in {
        "Silo": {"WindTowers": 1, "FarmThings": self.chance("Farm"), "Sheds": self.chance("ShedSecondary"),
                 "Fences": 4, "RoadVehicles": self.chance("VehicleCivRare")},
        "WaterTower": {"FarmThings": 2 * self.chance("Farm"), "Sheds": self.chance("ShedSecondary"), "Fences": 3},
        "Office": {"MoreOffices": 4 * self.chance("Office"), "TowerCranes": self.chance("TowerCrane"),
                   "Excavators": self.chance("Excavator"), "Dumpsters": 1, "RoadVehicles": self.chance("VehicleCivRare")},
        "Industrial": {"Warehouses": .5, "Industrial": 5, "Pylons": 2.5, "Dumpsters": 1,
                       "RoadVehicles": self.chance("VehicleCivRare")},
        "CivilianVehicles": {"RoadVehicles": (self.chance("VehicleCivRare") + self.chance("VehicleCivSecondary")) / 3},
        ...  # the other ten, from the table
    }.items():
        self.assertRolls(slots, theme)  # the same slots, each within 0.0005
```

  and: the 15 ids; the weights, 3 for the civilian vehicles and none elsewhere; `Atmosphere` on exactly the four
  themes and two slots; no theme named by `anchors_that_give_nothing`; every slot profile is used; no pool is
  left that nothing refers to but those of task 6. The aircraft in front of a hangar clears it: half the longest
  hangar and half the longest aircraft are less than 33 m less the spacing. `test_what_holds_for_the_whole_mod`
  gets the spacing, and `test_odds_without_nothing` the second pool with a `NothingWeight`. Expect failures.
- [ ] **Step 2:** Write the five files, the slot profiles, `Spacing` and `MoreOffices`. A comment at each theme
  says what the old mod did, what is different now, and which feature it shows. Expect passes.
- [ ] **Step 3:** Take the lines of the pools now in use out of `accepted.txt`. Run the content check with
  `-Steps load,themes` and then `compare_themes.py`. Expect no difference.
- [ ] **Step 4:** Run `-Steps load,themes,clusters`. Note what is over a limit. Only a fault of the XML is
  corrected here, the rest waits for task 7.
- [ ] **Step 5:** Commit `feat: compose the themes`.

### Task 6: track and pipes in lines (SY-Content)

**Interfaces**

- Consumes: the decision of task 1 for each kind.
- Produces: `RailTrack1` to `4`, `BridgeTrack1` to `3`, `PipeRun02`, `PipeRun03`, the pool `PipeRun`, slot
  profiles `Track1` to `Track4` and `Span1` to `Span3` with chance, `Count="1-4"` and the line, themes `Trains`
  and `Pipeline`.

- [ ] **Step 1:** Tests: each piece of the seven sets has one slot, to the track of its own set, and the benches
  have none. The set's rails end where those of the track begin, within 0.01 m, read from the blocks of the
  prefabs. The track of a set shares its `GroundOffset`. No track or pipe of a run has a slot. The pipes of a
  line meet: right edge to left edge within 0.01 m. 1A, 1B and 1C have the middle of their static grid at x 0
  within 0.01 m. `Trains` rolls 4/11 benches, and a set's piece 2.5 × 2/3 of track on ballast and 2.5 × 1/2 on a
  bridge. `Pipeline` rolls 1 + 2.5 × .8 pipes of a run for a mean `Count` of 3.5. `test_who_has_slots`,
  `test_a_vehicle_has_its_place_free` and what else reads the slots of a piece look at pinned slots only, and
  `test_odds_without_nothing` gets `PipeRun`. Expect failures.
- [ ] **Step 2:** Write them. Expect passes. No line "no themes yet" is left in `accepted.txt`.
- [ ] **Step 3: limits of the track.** Its structures start with `MaxHeightVariation="0.5"`, as a step between
  two pieces is at most the larger of their two limits. Run `-Steps load,themes,clusters -Only Trains,Pipeline`.
  For every kind that stands in fewer than half of the cases, raise it by 0.5 m, to 4 m at most, until half do.
  A comment gives the figure and why. A slope of 3° is 1 m over 20 m, so limits of 1.5 m and more are likely,
  and 4 m for the bridges. If a ballast kind ends above 1 m, its result at 2 m in task 1 counts too: if that
  pushed the rails, the limit stays at 1 m, else at 2 m at most, as nothing higher was tried. The kind then goes
  on the list. A kind that needed more than 0.5 m goes on the list for Hendrik.
- [ ] **Step 4:** Read the steps and holes in `Clusters.txt`. Between two pieces of track with a hole of 0 no
  step is larger than their limit, or the plan's rule is wrong. Across a hole the ground may differ by more, and
  between the set and its first track the set's own limit counts too.
- [ ] **Step 5:** Run `compare_measures.py`, with `Clusters.txt` too, and `compare_themes.py`. Expect no
  difference. A track structure that stands at none of the 200 places by itself is `nowhere` in `Places.txt`.
  That is accepted if it stood in `Clusters.txt`.
- [ ] **Step 6:** Commit `feat: join the track and the pipes in lines`, with `docs/themes.md`.

### Task 7: correct what the check finds (SY-Content)

- [ ] **Step 1:** Run the whole check with all steps, in the background. Compare `Pieces.txt` with that of 24
  December in `check/2026-12-24-pool-weight`: the pieces without a new slot do the same as before, within what
  two runs differ by.
- [ ] **Step 2: themes over a limit.** In this order, and only as far as needed: a wider ring, more room between
  large pieces, another order of the slots, `MaxHeightVariation` where the floor of a piece allows it by the
  rule of part 1 (its floor less 0.5 m, 4 m at most). What is still over goes on the list with its figure, and
  into `accepted.txt` with a bound 5 points above the larger of two runs. The hangars and warehouses are
  expected there.
- [ ] **Step 3: pieces over a limit.** Find out why before accepting it. A piece hit by its neighbour is a fault
  of the theme. A piece that does the same alone on such a slope gets a wider bound.
- [ ] **Step 4:** Each of the 206 prefabs stood: no `never stood` is left. One that finds no room in ten tries
  is looked into, not accepted.
- [ ] **Step 5:** Repeat until the check ends with `RESULT: passed` and `compare_measures.py` finds no part too
  many in `Pieces.txt` and `Clusters.txt`, twice in a row. Then run SY's full suite once more, with `-FarPlanet`
  and with `-DamagedTable`, as the testing mod has changed.
- [ ] **Step 6:** Commit `fix: give the themes the room they need`.

### Task 8: finish the example (SY-Content)

- [ ] **Step 1:** Tests: the lockers rule names the datapad set with a chance of .15. No other rule does. Each
  text and title together have at most 900 bytes. The readme's table names every element and attribute of the
  schema that `Content` uses, and every one it doesn't is in the list of those not used. Read both from
  `Scrapyard.xsd`. Expect failures.
- [ ] **Step 2:** `Stories.xml`: six short datapads, in the manner of the example mod's, each about a place this
  mod has. A signal label and colour for `Trains`, `Aircraft`, `MilitaryVehicles`, `Industrial` and `PowerLine`,
  none elsewhere, so that both cases show.
- [ ] **Step 3:** The readme: what the mod holds, that places now spawn, the table of features and where to find
  each, those a single mod can't show with a link to SY's example add-on, and those not used with the reason.
- [ ] **Step 4:** Run the tests and `-Steps load`. Expect passes. Commit `feat: add stories and signals` and
  `docs: list the features the mod shows`.
- [ ] **Step 5: a fresh reader.** An agent without this conversation gets a copy of `Content` without the
  prefabs, and SY's `docs/Content-XML.md`. It writes for each of the 17 themes what comes, how often, where and
  why. What it gets wrong or can't tell is a fault of the comments. Correct them, and repeat with another reader
  until one gets all of them right.

### Task 9: the tour, and close part 2

**Interfaces, produces**

- `Check-Content.ps1 -Steps tour` (SY): the case `content-tour` stands every theme three times, saves the world
  and leaves it. The script copies it to `<Output>\Tour`, with the core and the mod in its list. `tour` never
  runs by default.
- `TourLayout(IList<ThemeDef> themes, Func<ThemeDef, int, Vector2D, ClusterPlan> plan)`, pure: a row for each
  theme, three clusters in it. The first spot tried is 500 m from the last one, then further out in a spiral up
  to 2 km. No two circles of clusters overlap, and 20 m stay free between them. A cluster takes the first spot
  where everything rolled stands, else the one that dropped least.
- Seeds count up from 0. A cluster is taken when its anchor or one of its slots has not been shown for its theme
  yet. After 500 seeds any is.
- `Tour.txt`: for each cluster its theme, number, position, pieces, and what found no room.
- The place is the one of the 200 with the least mean slope at the first spots.

- [ ] **Step 1:** Unit tests `TourLayoutTests`: 17 themes give 51 clusters, none overlap, a spot that is refused
  moves only that cluster, a theme without any spot is named as missing, the first three clusters show a slot of
  7 %. Write it, expect passes.
- [ ] **Step 2:** Run it on the mod. Load the saved world on the dev server with the core: no error in the log,
  as many grids as before the save.
- [ ] **Step 3:** Run SY's full suite, commit `feat(tools): save a world with every theme`, with the notes.
- [ ] **Step 4:** Copy the world into Hendrik's local saves as `SY12 Themes` and touch no other save. As in the
  early look: offline and Creative, their character in the air at the first theme, a marker at each cluster. The
  director is off in its `ScrapyardSettings.xml`, so nothing else comes. Write a sheet of one page: how to
  start, the themes with what belongs to each, and what to look for (does it read as one place, too far apart or
  too tight, track, pipes and fences that join badly, tops of the ballast that flicker where two pieces of track
  overlap).
- [ ] **Step 5:** Hendrik flies past, some 15 minutes, and notes what looks wrong. Correct it and run the check
  again.
- [ ] **Step 6:** Complete `docs/themes.md`: figures of the last run, the joins, the list for Hendrik with theme
  or piece, figure, reason and what would help, and what the run says for part 3 (how often no site was found).
- [ ] **Step 7:** Opus reviews the part as a whole, then Fable. Work in the findings.
- [ ] **Step 8:** Commit the closing documents: this plan's status, `docs/themes.md` in SY-Content, roadmap,
  notes and handoff in SY. Report to Hendrik.

## Done when

- the check passes twice in a row, with every line in `accepted.txt` explained,
- every slot is rolled as often as the design's table says,
- a rolled piece finds room in at least 80 % of the cases and track in half of them, every theme finds a site
  for at least 80 % of its jobs, or it is on the list for Hendrik with its figure,
- each of the 206 prefabs stood in a theme,
- a fresh reader explained every theme from the XML,
- Hendrik has made the tour, and what they noted is corrected or on the list,
- SY's full suite passes.

## Left out

The engine questions are part 3. Nothing is uploaded. Whether signals show and datapads drop in play was tested
with the engine and is not tested again here.
