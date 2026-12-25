# Scrapyard content

The content of the Scrapyard mod for Space Engineers, converted from its
old version for Modular Encounters Systems to the
[Scrapyard engine](https://github.com/Nevcairiel/SpaceEngineersScrapyard3).

- `Content/` is the mod, exactly as it is uploaded. It has no scripts and
  needs the engine's core mod.
- `tools/` has the scripts that hold the mod to what was decided, their tests, and
  the one that converted the pieces.
- `docs/` has the [design](docs/2026-12-23-conversion-design.md), the plans and
  [what the check found](docs/pieces.md) about the pieces.

## What the mod holds

All 206 prefabs of the old mod as structures, sorted into pools, with the
old loot and the faction `SCRAP`. 15 themes put them together as places. The last
two, trains and pipelines, come next.

It shares prefab ids with the engine's example mod, `ScrapyardExample`. Don't
load the two together.

## The scripts

**The XML under `Content/` is the source** and is edited by hand. The tests read it
from there and hold it against the old mod: that every prefab is there, comes as
often as it was meant to, stands as deep and faces the right way. Run them after
every change:

    $env:SCRAPYARD_REPO = "<the engine's folder>"
    $env:SCRAPYARD_GAME_DATA = "<the game's Content\Data folder>"
    $env:SCRAPYARD_OLD_MOD = "<the old mod's folder>"
    python -m unittest discover -s tools/tests -t tools

This is for PowerShell. They need Python 3.11 or later, no packages, and the old
mod, which is in neither repository.

`tools/content.py` reads the files for them, and for two scripts that take what the
content check wrote. `tools/compare_measures.py` holds what the engine measured
against the prefabs, and `tools/compare_themes.py` how often it rolled a piece
against the odds in the XML. Both say how they are used.

`tools/convert.py` read the old mod once and wrote the pieces. It stays for
reference, with what was decided by hand for a piece in `tools/corrections.py`.
Don't run it again: it overwrites what was changed since.

## Checking the mod

After a change, run the content check of the engine's repository. It loads the
mod on a dev server, spawns every structure and compares what it finds with
`tools/accepted.txt`:

    powershell -File tools/Check-Content.ps1 -Mod <this folder>\Content -Accepted <this folder>\tools\accepted.txt -Output <a folder>
