# Scrapyard content

The content of the Scrapyard mod for Space Engineers, converted from its
old version for Modular Encounters Systems to the
[Scrapyard engine](https://github.com/Nevcairiel/SpaceEngineersScrapyard3).

- `Content/` is the mod, exactly as it is uploaded. It has no scripts and
  needs the engine's core mod.
- `tools/` has the script that wrote the pieces, and its tests.
- `docs/` has the [design](docs/2026-12-23-conversion-design.md), the plans and
  [what the check found](docs/pieces.md) about the pieces.

## What the mod holds

All 206 prefabs of the old mod as structures, sorted into pools, with the
old loot and the faction `SCRAP`. There are no themes yet, so **nothing spawns
by itself**. They come next.

It shares prefab ids with the engine's example mod, `ScrapyardExample`. Don't
load the two together.

## The script

`tools/convert.py` read the old mod once and wrote everything under `Content/`.
From now on **the XML is the source** and is edited by hand. The script stays for
reference. Running it again overwrites what was changed by hand.

    python tools/convert.py --sy <the engine's folder> --game-data <the game's Content\Data folder> --old-mod <the old mod's folder>

It needs Python 3.11 or later, no packages, and the old mod, which
is in neither repository. What was decided by hand for a piece is in
`tools/corrections.py`. The tests take the folders from the environment, here for
PowerShell:

    $env:SCRAPYARD_REPO = "<the engine's folder>"
    $env:SCRAPYARD_GAME_DATA = "<the game's Content\Data folder>"
    $env:SCRAPYARD_OLD_MOD = "<the old mod's folder>"
    python -m unittest discover -s tools/tests -t tools

## Checking the mod

After a change, run the content check of the engine's repository. It loads the
mod on a dev server, spawns every structure and compares what it finds with
`tools/accepted.txt`:

    powershell -File tools/Check-Content.ps1 -Mod <this folder>\Content -Accepted <this folder>\tools\accepted.txt -Output <a folder>
