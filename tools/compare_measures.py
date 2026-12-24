"""Holds what the script works out from the prefab files against what the engine measured in the game.

    python tools/compare_measures.py <Measures.txt> [<Pieces.txt>] --sy ... --game-data ... --old-mod ...

Both files come from SY's tools/Check-Content.ps1. Ends with 1 if anything differs. Pieces that come apart
in another number of parts than the script counts are told as well, except for those in KNOWN_PARTS.
"""
import re
import sys

import convert
import old_mod
import prefab_measure

NUMBER = re.compile(r"-?\d+\.\d+")
CLOSE = .0021  # 2 mm, and a little for figures that were rounded twice
PIECE = re.compile(r"^[^:]*?, place \d+, slope [^:]*?, piece \d+ ([^:]+): .*, parts (\d+)")

# Pieces that come into another number of parts than the script counts, with the number and why. The script goes by the
# cells the blocks fill, the game by the faces they can be mounted on.
_UNMOUNTED = "blocks in it touch by their cells but aren't mounted to each other"
_PANEL = "a part of it is a lone panel that a marker block held, which the game takes away"
KNOWN_PARTS = {
    "Danger's Own #02": (1, _PANEL),
    "Flatliner #01": (1, _PANEL),
    "Shed Long #01": (3, _UNMOUNTED),
    "Shed Long #04": (3, _UNMOUNTED),
    "Shed Long #06": (6, _UNMOUNTED),
    "Shed Long #07": (6, _UNMOUNTED),
    "Shed Long #08": (6, _UNMOUNTED),
    "Shed Long #09": (6, _UNMOUNTED),
    "Shed Small #03": (3, _UNMOUNTED),
    "Shed Small #04": (3, _UNMOUNTED),
    "Tower Crane #01": (3, _UNMOUNTED),
}


def script_text(old, name):
    """The piece as the engine's Measures.txt has it."""
    return prefab_measure.measure(old.prefabs[name], **convert.turned(name[len(convert.NPC):])).text("Scrapyard/" + name)


def differences(old, measures):
    """A line for everything in Measures.txt that is not what the script has."""
    engine = {}
    for line in measures.splitlines():
        if line.startswith("Structure "):
            name = line.split("/", 1)[1]
            engine[name] = []
        elif line.strip():
            engine[name].append(line.rstrip())
    found = [name + ": not a piece of the script" for name in engine if name not in old.prefabs]
    for name in old.prefabs:
        if name not in engine:
            found.append(name + ": not measured by the engine")
            continue
        script = script_text(old, name).splitlines()[1:]
        if len(script) != len(engine[name]):
            found.append("%s: the engine has %d lines, the script %d" % (name, len(engine[name]), len(script)))
            continue
        for theirs, ours in zip(engine[name], script):
            figures = zip(NUMBER.findall(theirs), NUMBER.findall(ours))
            if NUMBER.sub("#", theirs) != NUMBER.sub("#", ours) or any(abs(float(a) - float(b)) > CLOSE for a, b in figures):
                found.append("%s: the engine has '%s', the script '%s'" % (name, theirs.strip(), ours.strip()))
    return found


def parts(old, pieces):
    """A line for every piece in Pieces.txt that came into another number of parts than the script counts."""
    came = {}
    for line in pieces.splitlines():
        match = PIECE.match(line)
        if match:
            came.setdefault(match.group(1), set()).add(int(match.group(2)))
    found = [name + ": never spawned" for name in old.prefabs if name not in came]
    for name, counts in came.items():
        if name not in old.prefabs:
            continue
        known = KNOWN_PARTS.get(name[len(convert.NPC):])
        want = known[0] if known else prefab_measure.parts(old.prefabs[name])
        says = "%d are known" if known else "the script counts %d"
        found += [("%s: came into %d parts, " + says) % (name, count, want) for count in sorted(counts) if count != want]
    return found


def other_block(old):
    """The pieces the engine turns by another block than the old mod did, unless corrections.py turns them."""
    return sorted(name for name, prefab in old.prefabs.items()
                  if prefab_measure.old_control(prefab)[1] is not prefab_measure.new_control(prefab)[1])


def _read(path):
    with open(path, encoding="utf-8-sig") as file:
        return file.read()


def main():
    files = [argument for argument in sys.argv[1:] if argument.lower().endswith(".txt")]
    if not files:
        raise SystemExit(__doc__)
    _, game_data, folder = old_mod.folders()
    old = convert.Old(folder, game_data)
    found = differences(old, _read(files[0])) + (parts(old, _read(files[1])) if len(files) > 1 else [])
    print("\n".join(found + ["%d pieces, %d differences" % (len(old.prefabs), len(found))]))
    print("turned by another block than in the old mod: " + ", ".join(name[len(convert.NPC):] for name in other_block(old)))
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
