# Conversion part 1: the pieces

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or
> superpowers:executing-plans to implement this plan task by task. Steps use checkbox
> (`- [ ]`) syntax for tracking.

**23 December 2026 · Approved by Hendrik,** with an early look at the pieces. Reviewed by Opus (twice)
and Fable, findings worked in.

**Goal:** All 206 prefabs of the old Scrapyard stand as structures of a content mod, written by a script
and checked piece by piece on the dev server.

**Architecture:** A Python script reads the old mod, measures every prefab and writes the XML with
comments. A new content check in SY loads any content mod on the dev server, prints the engine's own
measures and spawns every structure. Corrections go into a table the script reads, until the check has
nothing left to say.

**Tech stack:** Python 3.11 without packages, C# 6 mod scripts, PowerShell 5.1, the Torch dev server.

**Spec:** [the design](../2026-12-23-conversion-design.md), part 1 and *How it is checked*.

*SY* is `D:\Modding\SpaceEngineers\SY`, *SY-Content* is this repository, *old* is `Reference
Addons\SYCoreOld` in SY.

## Global constraints

- No prefab is edited. The copies are byte for byte the same.
- `Reference Addons` is read only.
- Chances and weights are what the old lists mean. A repeated name counts each time.
- LF line endings. No comment inside a text element of the XML.
- C# 6 and the script whitelist for everything under `mods`.
- Never two Torch servers at once. Only `SY-Torch-DevServer` is used.
- Conventional Commits, no attribution lines, code and documents apart, no push.
- SY commits use the scope `tools`. SY's full suite passes after tasks 1, 2 and 3.
- Reviews follow *Reviews* in SY's `CLAUDE.md`, each before the next task starts. Then Hendrik gets a short
  report with the commits and test results. Part 1 as a whole is reviewed at its end.

## Review focus

1. **A prefab with parts on rotors or wheels.** Its box and pivot must match the engine's. Task 4 holds
   the script to the 17 old prefabs that SY has recorded, four of them with several grids.
2. **A content mod with an error.** The check must end as failed and show the engine's message, not wait
   for a timeout. Task 2.
3. **A piece the game can't place anywhere.** The check must name the reason and go on. Task 3.
4. **A vehicle that only just fits.** 10.000 m of truck in 10 m of floor must count as fitting, 10.1 m
   must not. Task 6.
5. **An accepted warning that has changed its text.** It must count as new. Task 2.
6. **A parked vehicle that finds no room.** The plan succeeds without it, so the check must say it was
   dropped. Task 3.

## Decided here

- **Height.** With *S* the centre of the prefab's bounding box in the saved frame, *M* the centre of the
  marker block there, and *b* the lowest point of the piece below *M* along the marker's up, the bottom
  lay at `Position.Y + (M.y − S.y) + b` over the spawn point. That point was on the ground: the
  old mod asked for 0 to 1 m over it, but its `Random.Next(0, 1)` always gives 0. Read in
  `MyPrefabManager.CreateGridsFromPrefab` and `SpawnPrefabInternalSetProperties`. A trial over all prefabs gave the depths named in the design.
- **32 pieces come apart** once the helper blocks are gone, 22 of them buildings and track, 10 of them
  loose. The old mod did the same. The check reports parts, and `compare_measures.py` holds them to the
  number the script counts. The design's limit now says so.
- **If the script can't match the engine** on a few prefabs with wheels, it takes their frames from the
  engine's `Measures.txt` and a comment in `corrections.py` names them. The port is there to save work,
  not to become a task of its own.
- **Lines, second structures and narrowed footprints** belong to part 2, where the joins are tried. Part
  1 only gives the pieces of one line their common height. Pylons get none, as wide gaps part them.
  - Found in task 5, for part 2: the trains on Rail Bridge 1A and 1B hang over one side, so the middle of
    the piece is 0.30 m and 0.19 m beside that of the track. They need a `Pivot` there.
- **Facing.** `Yaw` stands a piece on its main grid's own up. In 54 prefabs, among them ballast 1 to 3,
  the highways and the pipes, the marker's up is another one, and a `Yaw` would lay them on their side.
  Those get `Up` and `Forward` where they need a correction. The script refuses a `Yaw` there.
- **`NothingWeight`** is written for one pool, the farm things. Elsewhere the chance goes on the slot in
  part 2, as the same pool is used with different chances.

## Files

**SY**

| File | What for |
| --- | --- |
| `tools/DevServer.ps1` (new) | Starting, waiting for and stopping the dev server, moved out of `Run-Tests.ps1` |
| `tools/Check-Content.ps1` (new) | Runs the content check on a mod |
| `tools/RunChecks.ps1`, `tools/Test-RunChecks.ps1` | The pure checks of its results, with tests |
| `…/Tests/PieceWatch.cs` (new) | Follows spawned pieces, moved out of `ClustersStandTest` |
| `…/Tests/PrefabMeasuresText.cs` (new) | The text of the measures, moved out of `PrefabMeasuresTest` |
| `…/Tests/Content/ContentRequest.cs` (new) | What to check, read from the request file. Pure |
| `…/Tests/Content/CheckPlaces.cs` (new) | The 200 places. Pure |
| `…/Tests/Content/ContentLoadsCheck.cs`, `ContentMeasuresCheck.cs`, `ContentPlacesCheck.cs`, `ContentPiecesCheck.cs` (new) | The four cases |

`…` is `mods/ScrapyardTests/Data/Scripts/ScrapyardTests`.

**SY-Content**

| File | What for |
| --- | --- |
| `tools/old_mod.py` | Reads spawn groups and spawners |
| `tools/prefab_measure.py` | Frames, boxes, pivots, old depths and loose parts |
| `tools/spots.py` | Finds the free spots in buildings |
| `tools/corrections.py` | The table of corrections, each with its reason |
| `tools/convert.py` | Writes the mod |
| `tools/compare_measures.py` | Holds the script's measures against the engine's |
| `tools/accepted.txt` | Warnings and limits that are explained |
| `tools/tests/` | `unittest` cases |
| `Content/` | The mod, written by the script |

---

### Task 0: commit the plan

- [ ] Commit the approved plan with the correction of the design in SY-Content: `docs: plan the
  conversion of the pieces`.
- [ ] Add a short entry with links to both to SY's roadmap and handoff, commit `docs: start phase 12`.

### Task 1: share what the content check needs (SY)

A pure move. No case changes what it does.

**Interfaces, produces:**

- `tools/DevServer.ps1`, dot-sourced: `Write-Step`, `Exit-RunFailed`, `Read-FileFrom`, `Get-RunLog`,
  `Start-Server`, `End-Server`, `Write-Logs`, `Stop-Server`, `Wait-Server` with the signatures they have
  in `Run-Tests.ps1`, and `Copy-TestWorld([string[]] $mods)`, `Set-ServerWorld([string] $world)`. `$mods`
  empty leaves the world's mods as they are. Both `Sandbox.sbc` and `Sandbox_config.sbc` list them.
- `Test-IsLink` and `Remove-Link` move there from `Link-Mods.ps1`, which dot-sources them. **A link is
  only ever removed with `Remove-Link`.** Deleting it recursively could empty the folder it points to.
- `Initialize-Server([string] $serverPath, [string] $modErrors)`, there too, sets the variables these
  functions read, refuses when a server runs from that folder, deletes the old result, notes,
  damaged-table, content request, stop and flush files, and records the lengths of the logs.
- `tools/RunChecks.ps1`: `Set-WorldMods([string] $text, [string[]] $mods)` returns the text with exactly
  these `ModItem` entries in its one `<Mods>` element and throws when there isn't one.
- `PieceWatch(IList<ClusterPlan> plans, HashSet<long> before)` with `void Look(int tick)` and
  `IList<PieceStanding> Now()`. `PieceStanding` has `int Plan, Index; PlannedPiece Piece; int Expected,
  Found, BlocksAtAdd, BlocksNow, GridsNow, Parts, InGroup, AddTick; bool Static; double Moved, Turned,
  Speed, OffParent, OthersMoved, ParentMovedAtAdd, HeightAfter10, HeightAfter60, TurnedAfter10,
  TurnedAfter60; MatrixD? World`, and `PieceWatch.Strangers` counts grids that belong to no piece.
  `OthersMoved` is new: how far any other grid or split part of the piece is from where it was first
  seen.
- `PrefabMeasuresText.Describe(ContentRegistry registry, params string[] mods)`.

- [ ] **Step 1:** Add to `Test-RunChecks.ps1`: `Set-WorldMods` puts `ScrapyardTests` and `Scrapyard` into
  a text with three mods and into one with `<Mods />`, keeps everything outside the element, and throws
  for a text without the element. Run it, expect a failure for the missing function.
- [ ] **Step 2:** Write `Set-WorldMods`, run it again, expect a pass.
- [ ] **Step 3:** Move the PowerShell functions, then the two C# parts. `ClustersStandTest` keeps its
  limits, its text and the comparison with the recorded plans.
- [ ] **Step 4:** Keep `ClusterStands.Actual.txt` of a run from before the move. Run `powershell -File
  tools/Run-Tests.ps1 -TimeoutSeconds 590`. Expect `RESULT: passed` with the same number of unit tests
  and 51 cases. The new file has the same pieces, grids, parts and blocks. Moved and turned may differ as
  they do between two runs. Then one run with `-FarPlanet` and one with `-DamagedTable`, as they use the
  moved functions in ways of their own. Expect both to pass.
- [ ] **Step 5:** Commit twice: `refactor(tools): share the dev server functions`, `refactor(tools): move
  the piece watch out of its case`.

### Task 2: content check, loading and measures (SY)

**Interfaces**

- Consumes: task 1.
- Produces: `powershell -File tools/Check-Content.ps1 -Mod <folder> [-Accepted <file>] [-Only <structure
  id>,…] [-Steps load,measure,places,pieces] [-Output <folder>] [-TimeoutSeconds 1800]`. `-Mod` is the
  folder with `Scrapyard/Manifest.xml`. `-Output` defaults to `check` beside that folder. Exit codes and
  the `RESULT:` line are those of `Run-Tests.ps1`.
- Files in `-Output`: `Messages.txt`, `Measures.txt`, `Places.txt`, `Pieces.txt`.
- `ContentRequest.Parse(string text)` gives `string Mod; HashSet<string> Only, Steps` from lines
  `key=value`, and throws for an unknown key or step. The request is `ScrapyardTestContent.txt` in the
  testing mod's storage. While it is there, `GameTestSession` runs `GameTestList.Content(request)`.
- `Get-Unaccepted([string[]] $lines, [string[]] $accepted)` in `RunChecks.ps1` returns `@{ New; Unused
  }`. An accepted warning is `<whole text> | <reason>`. An accepted limit is `<structure>[ > <piece id>]:
  <limit>[ up to <bound>] | <reason>`, as the figures differ from run to run. Without a piece id it
  covers the structure's own piece only. A limit with a figure needs a bound, one without has none. A
  line without a reason throws. The reason starts after the last ` | `. An id with a comma, a colon, `=`,
  `|` or `>` stops the script with a message. No old id has one.
- The cases pass when they ran through. The script judges the warnings and the `OVER` lines.

- [ ] **Step 1:** Unit tests `ContentRequestTests`: all keys, an unknown key, an unknown step, no `Mod`.
  In `Test-RunChecks.ps1`: an accepted warning is not new, one with a changed number is, `moved 1.32 m`
  is accepted by `moved up to 1.5` and `moved 1.62 m` is not, `dropped` is accepted without a bound, a
  line for the hangar does not accept its truck, an accepted line nothing matches is unused, a line
  without a reason throws. Run both, expect failures.
- [ ] **Step 2:** Write the two functions, run again, expect passes.
- [ ] **Step 3:** Write the first two cases. `content-loads` writes every message of the registry and
  fails on an error, on no content of the mod, and on a mod that did not load. `content-measured` writes
  `PrefabMeasuresText.Describe` for the mod.
- [ ] **Step 4:** Write the script. `-Steps` and `-Only` are strings it splits at the comma. It calls
  `Initialize-Server` with the pattern `MOD_(CRITICAL_)?ERROR: ` and deletes the four files in the
  storage and in `-Output` first. It checks that the test host is built, runs `Link-Mods.ps1`, deletes
  `*.sbcB5` under SY's `mods` and under `-Mod`, links the mod's folder into the server's `Mods` under
  `ContentCheck-<manifest Id>`, puts `ScrapyardTests` and that mod into a fresh copy of the test world,
  writes the request, starts the server, waits for `DONE`, copies the files, and removes link and request
  in a `finally`. The link goes with `Remove-Link`. One that a killed run left is replaced, a real folder
  in its place stops the script. Before the server starts it checks every file the manifest lists against
  the XSD with .NET's `XmlSchemaSet`. It fails on `Scrapyard: error:` lines, on mod errors of any mod in
  the world, on a failed case, and on new warnings and limits. Unused accepted lines are printed only.
- [ ] **Step 5:** Run it with `-Mod mods\ScrapyardExample -Steps load,measure`. Expect `RESULT: passed`,
  only messages that the missing add-on explains, and every structure in `Measures.txt` equal to its
  lines in `mods/ScrapyardTests/Expected/PrefabMeasures.txt`.
- [ ] **Step 6:** Break a copy of the example in the scratchpad: a slot that names a missing structure.
  Expect `RESULT: failed` with that message, well before the timeout. Then add a pool entry that is
  written twice. Expect a new warning, and a pass once it is accepted.
- [ ] **Step 7:** Check that the example folder still has all its files after a run and after one that
  was killed. Run the full suite, as `GameTestSession` changed.
- [ ] **Step 8:** Commit `feat(tools): check a content mod on the dev server`.

### Task 3: content check, places and pieces (SY)

**Interfaces, produces**

- `CheckPlaces.At(int i, int of)` gives a unit direction and a heading in degrees: `y = 1 − 2(i +
  0.5)/of`, the longitude and the heading `i · 137.50776°`.
- `Places.txt`, one line for each structure: `<id>: stands at 143 of 200; Slope 31, Variation 22,
  SmallGrid 4`. The names are those of `StandingFailure`.
- `Pieces.txt`, one line for each spawned piece: `<structure>, place 17, slope 3.1°, piece 0 <id>: moved
  0.03 m, turned 0.4°, blocks 87 then 87, parts 1`, with ` OVER: <limits>` at the end where a limit is
  passed, one or more parted by `; `: `moved 1.32 m`, `turned 16.0°`, `others moved 2.7 m`, `blocks lost
  3`, `grids missing 1`, `dropped`, `no place`, `nowhere`. Over is: fewer blocks than it came with, a
  missing grid, moved more than 1 m, turned more than 15°, a static grid moved more than 0.01 m or 0.1°,
  `OthersMoved` over 2.5 m, as a harvester's own grids move up to 2.2 m. A piece of several grids may
  move 2 m. A piece pinned to a loose one is measured from its place on it and has no limit on turning.
  Blocks are also held against `Structure.Piece.Blocks`.
- A piece the plan dropped gets a line too: `<structure>, piece <id>: dropped, <reason> OVER: dropped`.
- `parts` is 1 and one more for each part that split off. The number expected is not known in SY.
  SY-Content compares it.

- [ ] **Step 1:** Unit tests `CheckPlacesTests`: 200 directions of length 1, none within 5° of another,
  the same twice. Expect a failure, write it, expect a pass.
- [ ] **Step 2:** `content-places`: for every structure `PieceStand.At` at each of the 200 places, at
  most 40 ms of work in one update. A structure that stands at none gets `OVER: nowhere`.
- [ ] **Step 3:** `content-pieces`: jobs from `ClusterRoll.RollStructure`, spawned with
  `ScrapyardSession.Spawns` and watched for 900 updates.
  - A structure without pinned slots gets one job. One with them gets a job for every pair of a pinned
    slot and a structure that slot can give, through nested pools too. The other slots of that job get
    their first structure. The anchor piece's `Slots` are replaced and `RadiusBound.Of(rolled)` is set
    again. A seed would draw one vehicle only, and the same one in all hangars.
  - A job is planned at the 200 places in turn until one takes it with nothing dropped. It starts at a
    place worked out from its own name (structure, slot and candidate, a fixed hash modulo 200), so it
    stands on the same ground whatever else runs. If another job of its group has that place, it takes
    the next. The line in `Pieces.txt` names it. If none does, the first that took it is used. If there
    is none, a line gives the last rejection and `OVER: no place`, and the case goes on.
  - 16 jobs run at once, each at a place of its own, under one `PieceWatch`. All grids are removed
    between the groups. The log gets the time each group took.
  - A structure without a static grid gets a second job at the steepest of the 200 places that takes it.
- [ ] **Step 4:** Run it on `mods\ScrapyardExample`. Expect a line for every structure. Compare the
  dumpster, the truck and the harvester with `ClusterStands.Actual.txt`: moved within the same range. The
  harvester's known figure is 0.8 to 1.4 m.
- [ ] **Step 5:** Break it once: `MostTurned` at 0.1° must mark the wheelbarrow. Undo it.
- [ ] **Step 6:** Run the full suite, expect it to pass. Commit `feat(tools): spawn every structure of a
  mod`, then `docs(tools): describe the content check` with a section in SY's notes under *Running the
  tests*.

### Task 4: read the old mod and measure its prefabs (SY-Content)

**Interfaces, produces**

- `old_mod.read_groups(old) -> dict[str, Group]`, `Group(name, frequency, prefabs)`, `prefabs` a list of
  `(prefab id, y)`. Only `SpawnGroups/Planetary`. A name that comes twice must be the same twice.
- `old_mod.read_spawners(old) -> dict[str, list[str]]`, repeats kept, commented-out lines left out.
- `old_mod.weights(names, groups) -> dict[str, float]`: `frequency × times written`, over the most common
  value among these names, the larger on a tie. `names` are the entries a pool holds itself. A pool
  nested in it weighs the sum of its pieces on the same scale. `old_mod.nothing(spawner, groups) ->
  float` is the same for the dummies.
- `prefab_measure.load(path, sizes) -> Prefab`, `measure(prefab, yaw=None, up=None, forward=None,
  pivot=None) -> Measure`, with `up` and `forward` in the main grid's axes and `yaw` instead of both, by
  the rules of SY's design, §4.2: main grid first, working cockpits, Remote Controls, then the grid's
  axes, wheels as cylinders for the pivot. `Measure.text(id)` has the form of `PrefabMeasures.txt`.
- `prefab_measure.old_bottom(prefab, y) -> float`, the height over the spawn point as above, and
  `prefab_measure.parts(prefab) -> int`: 1, and for every grid one more for each island of touching cells
  beyond its first once the helpers are gone.

The folders come from `--sy` and `--game-data`, or `SCRAPYARD_REPO` and `SCRAPYARD_GAME_DATA`. The old
mod and the engine's measures are found in SY.

- [ ] **Step 1:** Write the tests. They read the real files.

```python
def test_counts(self):
    self.assertEqual(191, len(self.groups))            # Water Tower #02 is written twice
    self.assertEqual(35, len(self.spawners))
    self.assertEqual(206, len(self.real_prefabs))      # without core and dummy
    self.assertEqual(131, sum(p.has_static for p in self.real_prefabs))

def test_what_the_lists_mean(self):
    for spawner, share in {"VehicleCivRare": .07, "VehicleCivSecondary": .43, "ShedSecondary": .21,
                           "TowerCrane": .15, "Excavator": .23, "Farm": .55, "Office": .50, "Pipeline": .375}.items():
        self.assertAlmostEqual(share, chance(spawner), delta=.005)

def test_old_bottom(self):
    for name, bottom in {"Silo #03": -6.62, "Warehouse #01": -2.41, "Industrial Tower #01": .71, "Hangar #01": -1.25,
                         "Rail Ballast 3B": -3.73, "Rail Bridge 3A": -9.29, "Tower Crane #03": -.34}.items():
        self.assertAlmostEqual(bottom, self.bottom(name), delta=.005)

def test_same_as_the_engine(self):
    # the 17 old prefabs in SY's PrefabMeasures.txt, every number within 0.002
    ...

def test_parts(self):
    self.assertEqual(32, sum(parts(p) > 1 for p in self.real_prefabs))
    self.assertEqual(3, parts(self.prefab("Shed Long #05")))
    self.assertEqual(1, parts(self.prefab("Hangar #01")))
```

  The comparison skips `Outpost`, gives both fences their `Yaw` of 90 and Hangar #01 its `Pivot` of z
  −1.25, as the example mod does.
- [ ] **Step 2:** Run `python -m unittest discover -s tools/tests -t tools`, expect failures for missing
  modules.
- [ ] **Step 3:** Write the two modules, run again, expect passes. If a number differs from the engine's,
  the script is wrong, not the file.
- [ ] **Step 4:** Commit `feat: read and measure the pieces of the old mod`.

### Task 5: write the mod (SY-Content)

**Interfaces**

- Consumes: task 4.
- Produces: `python tools/convert.py` writes `Content/` anew and prints what it wrote. It only deletes
  files it writes itself. A second run changes nothing.
- `corrections.py`: dicts `GROUND_OFFSET`, `FACING` (a yaw, or up and forward), `LIMITS`, `FLOOR`,
  `SPOTS` from ids to `(value, reason)`. The reason becomes the XML comment.

**What it writes**

| File | Structures and pools |
| --- | --- |
| `Data/Prefabs/<old folder>/` | The 206 prefab files, without `.sbcB5` |
| `Data/ContainerTypes.sbc`, `Data/Factions.sbc` | The old container types, the example's faction |
| `Scrapyard/Manifest.xml` | `Id="Scrapyard"`, `Defaults` with `Owner="SCRAP"`, `Loot="BasicLoot"`, `Processing="StripLegacyHelpers"` and no conditions, that rule set as in the example mod, profiles `Building` and `Loose` |
| `Scrapyard/Loot.xml` | `BasicLoot`, five rules |
| `Scrapyard/Structures/Buildings.xml` | `Hangars`, `Industrial`, `Warehouses`, `Offices`, `ServiceStations`, `Watchtowers` |
| `Scrapyard/Structures/Farm.xml` | `Silos`, `WaterTowers`, `WindTowers`, `FarmThings`, `Fences` |
| `Scrapyard/Structures/Sheds.xml` | `Sheds`, `Outhouses` |
| `Scrapyard/Structures/Trains.xml` | `RailBallast1` to `4`, `RailBridge1` to `3`, `RailBenches`, `Trains` |
| `Scrapyard/Structures/Roads.xml` | `Highways`, `Pipes`, `PipesB`, `Pylons`, `Billboards` |
| `Scrapyard/Structures/Machines.xml` | `TowerCranes`, `Excavators`, `Dumpsters` |
| `Scrapyard/Structures/Vehicles.xml` | `ParkedVehicles` (20), `RoadVehicles` (28), `CivilianVehicles` (39), `MilitaryVehicles` (14) |
| `Scrapyard/Structures/Aircraft.xml` | `Aircraft` |
| `Scrapyard/Scrapyard.xsd` | Copied from SY, named by every file |

- **Pools.** A prefab in one pool is written inline there. The seven Flatliners are in two, so they are
  structures. `RoadVehicles` holds `ParkedVehicles` as a pool at weight 37, and `CivilianVehicles` holds
  `RoadVehicles` at 46, so the odds stay those of the flat lists. `Trains` holds the benches at 4 and the
  seven sets at 1 each, 36 % for the benches. `FarmThings` has the only `NothingWeight`.
- **Profiles.** `Building`: `MaxSlope="8" MaxHeightVariation="2"` (first planned with a `GroundOffset` of
  −0.5, which does nothing: the engine sets a static piece that deep anyway). `Loose`: `MaxSlope="12"`. A prefab with a static grid gets the first, any other the second, stated on the entry
  where a pool has both.
- **`GroundOffset`** is `old_bottom`, to the centimetre, when that is below −0.5. Otherwise none is
  written. A comment names the 18 pieces where that changes the height. Shared, the deepest of each:
  ballast 1 −3.68, 2 −3.82, 3 −3.73, 4 −10.38, bridge 1 −8.94, 2 −8.90, 3 −9.29, pipes −1.22, fences
  −0.79.
- **Cap.** A static piece with small grids is set no deeper than their lowest point over its bottom,
  rounded down to 0.1 m. That changes Warehouse #01 only, from −2.41 to −2.0.
- **`Yaw`.** 90 for the three fences, as in the example mod.
- **Loot.** Locker rule 0-8, armory 0-8 with `LargeBlockWeaponRack`, cargo 0-6 with the Freight
  blocks (first planned without them, but they do hold an inventory), oxygen generators 1-8 with the type alone, cockpits 0-8. The type alone also takes in
  generators the old rule did not name. No old prefab has one, and a comment says so.
- **Comments** as the design's *The mod as an example* asks: at the top of each file what it holds, at
  each pool where its odds come from, at a piece only what is special about it. That includes the four
  prefabs with more than one Remote Control and the nine whose cargo containers held a few items.

- [ ] **Step 1:** Tests on the written files, `test_convert.py`: every prefab equals the old file byte
  for byte; each of the 206 ids is defined once; the share of every vehicle in `CivilianVehicles` through
  its nested pools equals its share in `VehicleCivCore`; the same for the 28 in `RoadVehicles`, the
  benches 4/11; the offsets named above; no `GroundOffset` between −0.5 and 0; all pieces of a train set
  have one offset and, seen from above, boxes equal within 0.1 m in the direction of the track; every
  block selector of the loot matches at least one block in the 206 prefabs; no comment inside a text
  element; LF only in what the script writes; a second run leaves every file as it was. Run, expect
  failures.
- [ ] **Step 2:** Write `corrections.py` and `convert.py`, run them and the tests, expect passes.
- [ ] **Step 3:** Run the content check with `-Steps load,measure`. Expect no error. For each warning:
  fix it with a correction, or accept it with a reason in `tools/accepted.txt`. Some 25 pools warn that
  nothing uses them, as there are no themes yet. They are accepted, and part 2 takes those lines out
  again. The one warning about two equal controls, Scav #01, is fixed with the facing the engine takes
  now.
- [ ] **Step 4:** Write `tools/compare_measures.py <Measures.txt>`: every number within 0.002, and a list
  of the pieces whose block differs from the old marker. Expect no difference and exactly the 11 of SY's
  design §11. Of those, the pieces of a track set must lie the same way, else the piece gets a facing. By
  the script they do. Given the check's `Pieces.txt` too, it holds the parts of every piece against
  `prefab_measure.parts`.
- [ ] **Step 5:** Commit `feat: convert the pieces of the old mod` with the content, then `test: hold the
  measures against the engine's`.

### Task 6: spots in and on pieces (SY-Content)

**Interfaces**

- Consumes: tasks 4 and 5.
- Produces: `spots.find(prefab, floor, clear, width, length) -> Spot(x, y, z, width, length, clear)`, the
  largest rectangle of whole cells, at least `width` by `length`, that has a **level** armour block below
  `floor` everywhere and nothing in `clear` metres above it, seen in the piece's frame. On a tie the one
  nearest the middle.
  `spots.fits(spot, measure, turned) -> bool` with 1 mm of play.
  - This plan first took any block as floor. Then the ramps at both ends of each hangar counted, and in
    Hangar #02 and #03 half the spot lay on one.
- Slots on the 7 hangars, 2 highways and 2 service stations.

| Building | Floor | Clear | Spot | Pool |
| --- | --- | --- | --- | --- |
| Hangars | 2.5 | 7.5 | The middle of the largest place of 5 by 10 m or more | `ParkedVehicles`, all 20 fit |
| Highways | 10 | 5 | Two places of 5 by 10 m each, from `SPOTS`. The decks are dented by up to 1.4 m, which a search by cells does not see | `DeckVehicles`, 18 of the 20, without Antonio Vanderas #01 and #02. `ParkedVehicles` holds that pool and these two |
| Service station #01 | 2.5 | 2.5 | In the lane under the canopy, x −8.75 to −3.75, z −5 to 2.5 | The five that fit, as entries by `Ref` in the slot: Rust and Ready #01 to #04, Tom Cruiser #01 |
| Service station #02 | 2.5 | 2.5 | In its one free column, x −6.25 to −3.75, z 0, from `SPOTS` | Rust and Ready #03 alone. Only #02 would fit too, turned |

Each station also gets a dumpster `Pinned OnGround="true"` at x 14, z 0, `Yaw` 90, on the side away from
the lane and clear of the box, which ends at 11.25.

- [ ] **Step 1:** Tests `test_spots.py`: Hangar #01 gives x −1.25, z 1.25, 12.5 by 22.5 m; no spot
  in a hangar reaches a ramp; Highway #01 gives 5 by 22.5 m at x −2.5; a 10.000 m truck fits 10 m
  and a 10.1 m one does not; all 20 vehicles fit all 7 hangars; exactly 18 fit all four spots on the decks.
  Run, expect failures.
- [ ] **Step 2:** Write `spots.py` and the slots in `convert.py`. A comment at each says the floor, the
  free room and what the old mod did there. Run, expect passes.
- [ ] **Step 3:** Run the check on the 11 with `-Only`, which parks every vehicle in every spot. A
  vehicle that is over a limit gets a corrected spot in `SPOTS` or leaves that pool, with the reason. The
  deck and the forecourt may be lower than their cells. The measured drop then sets the height.
  - Found: every floor is as high as its cells. On the first places on the decks six vehicles went over
    the limit of 15° or further over it than elsewhere, because of the dents. On those in `SPOTS` they lean
    at most 4° more, Tom Cruiser #03 on the second place of Highway #02. What is left over a limit are KCLang
    Truck #02, Skuda #02 and #03 and Tom Cruiser #03. They do the same on open ground, as wheels are
    missing or loose, so they stay in their pools and task 7 accepts them.
- [ ] **Step 4:** Commit `feat: park vehicles in the buildings and on the decks`.

### Task 7: check every piece

- [ ] **Step 1:** Run the whole content check. Some 500 jobs make 31 groups. With an estimated 20 to 40
  seconds for each, that is 10 to 20 minutes, so it runs in the background. The timeout is then set from
  the logged times.
- [ ] **Step 2: places.** A structure that stands at fewer than 20 of the 200 places is rare. That mark
  and the 4 m below are chosen here, not measured. `FLOOR` gets the height of its floor over its bottom,
  read from the blocks at its door. Where small grids start lower, theirs counts. If that is more than
  2.5 m, its `MaxHeightVariation` becomes that height less 0.5 m, 4 m at most. Otherwise it goes on the
  list.
- [ ] **Step 3: pieces.** For each `OVER`: a fault of the conversion is corrected, a fault of the prefab
  goes on the list and into `tools/accepted.txt`. `compare_measures.py` compares the parts, and more than
  it counts are looked into. An engine fault gets a test and a fix in SY first.
- [ ] **Step 4:** Repeat until the check ends with `RESULT: passed`, twice in a row.
- [ ] **Step 5:** Commit `fix: correct what the piece check found`.

### Task 8: the early look, and close part 1

**Interfaces, produces**

- `Check-Content.ps1 -Steps rows` (SY): the case `content-rows` spawns every structure once, saves the world
  and leaves it standing. The script stops the server and copies the world to `<Output>\Rows`, with
  `ScrapyardCore` and the mod in its list instead of the testing mod. `rows` never runs by default.
- `Rows.txt`: for every row its kind, and for every piece its number in the row, its id and its position.

- [ ] **Step 1:** Write the case. The pieces stand in rows by the file they are defined in, in the file's
  order, 15 m of open ground between two and 30 m between rows. The place is the one of the 200 where most of
  them can stand. A piece that can't stand on its spot moves along its row, and what stands nowhere there
  gets a line in `Rows.txt`. Each building has one vehicle from its pool.
- [ ] **Step 2:** Run it on the example, then on the mod. Load the saved world on the dev server once more, with
  the core in place of the testing mod: no error in the log, and as many grids as before the save.
- [ ] **Step 3:** Run SY's full suite, commit `feat(tools): save a world with all pieces in rows`.
- [ ] **Step 4:** Link the core and the mod into the game's `Mods` folder, put the world into Hendrik's local saves
  under a name of its own, `SY12 Pieces`, and touch no other save. Write a sheet of one page: how to start, the rows, and what to look for (sunk
  too deep or floating, facing the wrong way, vehicles badly parked).
- [ ] **Step 5:** Hendrik flies past, about ten minutes, and notes only what looks wrong.
- [ ] **Step 6:** Correct it in `corrections.py`, run the script, its tests and the content check again. Hendrik sees
  the corrections on the tour of part 2, or earlier if they ask for it.
- [ ] **Step 7:** Write `docs/pieces.md`: the figures (206 stood, how many places, the largest movement),
  the corrections with their reasons, and the list for Hendrik with piece, figure, reason and what would
  help.
- [ ] **Step 8:** Bring the readme up to date: what the mod holds, how the script is run, that it stays
  for reference and the XML is the source from now on. The same goes into the head of `convert.py`.
- [ ] **Step 9:** Bring SY's roadmap and handoff up to date.
- [ ] **Step 10:** Commit content and documents apart. `check/` is git-ignored. The reviewer gets a copy
  of its files, the diffs of both repositories, the output of the checks and the logs. Then report to Hendrik.

## Done when

- the mod loads without errors, and every warning left is explained,
- the script's measures and the engine's agree for all 206 prefabs,
- every structure spawned, and none is over a limit without a line on the list,
- Hendrik has looked at the pieces, and what they noted is corrected or on the list,
- SY's full suite passes.

## Left out

Themes, lines and the tour of the themes come in part 2. The engine questions come in part 3. What the check finds
about them on the way is noted in `docs/pieces.md`.
