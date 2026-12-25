"""Holds what the script works out from the files under Content/ against what the engine measured in the game.

    python tools/compare_measures.py <Measures.txt> [<Pieces.txt>] [<Clusters.txt>] --sy ... --game-data ... --old-mod ...

The files come from SY's tools/Check-Content.ps1. Ends with 1 if anything differs. Pieces that come apart
in another number of parts than the script counts are told as well, except for those in KNOWN_PARTS. For each
block that a piece lost it can be in one part more, as what breaks off is one. Every structure has to be in one of the two files with pieces.
A structure that can lie in several ways is held against the engine in each, as it is there: as built, and as "<id>, pose 2".
"""
import re
import sys

import content
import old_mod
import prefab_measure

NUMBER = re.compile(r"-?\d+\.\d+")
CLOSE = .0021  # 2 mm, and a little for figures that were rounded twice
PIECE = re.compile(r"^[^:]*?, place \d+, slope [^:]*?, piece \d+ ([^:]+): .*, blocks (\d+) then (\d+), parts (\d+)")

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


class Pieces:
    """The structures of a mod, as built and in each pose that turns them, with the prefabs they stand for."""
    def __init__(self, mod, game_data):
        self.forms, self.id = mod.forms(), mod.manifest.get("Id")
        # Those that no draw gives. Nothing has to have spawned them.
        self.never = {name for name in mod.structures if not mod.stands_as_built(name)}
        files, blocks = mod.prefab_files(), prefab_measure.read_blocks(game_data)
        self.prefabs = {name: prefab_measure.load(files[name], blocks) for name in mod.prefabs}

    def prefab(self, name):
        return self.prefabs[self.forms[name][0].get("Prefab")]


def script_text(pieces, name):
    """The structure as the engine's Measures.txt has it."""
    element, pose = pieces.forms[name]
    return prefab_measure.measure(pieces.prefab(name), pose=pose, **content.stands(element)).text(pieces.id + "/" + name)


def differences(pieces, measures):
    """A line for everything in Measures.txt that is not what the script has."""
    engine = {}
    for line in measures.splitlines():
        if line.startswith("Structure "):
            name = line.split("/", 1)[1]
            engine[name] = []
        elif line.strip():
            engine[name].append(line.rstrip())
    found = [name + ": not a structure of the mod" for name in engine if name not in pieces.forms]
    for name in pieces.forms:
        if name not in engine:
            found.append(name + ": not measured by the engine")
            continue
        script = script_text(pieces, name).splitlines()[1:]
        if len(script) != len(engine[name]):
            found.append("%s: the engine has %d lines, the script %d" % (name, len(engine[name]), len(script)))
            continue
        for theirs, ours in zip(engine[name], script):
            figures = zip(NUMBER.findall(theirs), NUMBER.findall(ours))
            if NUMBER.sub("#", theirs) != NUMBER.sub("#", ours) or any(abs(float(a) - float(b)) > CLOSE for a, b in figures):
                found.append("%s: the engine has '%s', the script '%s'" % (name, theirs.strip(), ours.strip()))
    return found


def parts(pieces, lines):
    """A line for every piece in Pieces.txt or Clusters.txt that came into another number of parts than the
    script counts, and for every structure that is not in them."""
    came = {}
    for line in lines.splitlines():
        match = PIECE.match(line)
        if match:
            came.setdefault(match.group(1), set()).add((int(match.group(4)), int(match.group(2)) - int(match.group(3))))
    found = [name + ": never spawned" for name in pieces.forms if name not in came and name not in pieces.never]
    for name, counts in came.items():
        if name not in pieces.forms:
            continue
        known = KNOWN_PARTS.get(pieces.forms[name][0].get("Prefab")[len(content.NPC):])
        want = known[0] if known else prefab_measure.parts(pieces.prefab(name))
        says = "%d are known" if known else "the script counts %d"
        found += [("%s: came into %d parts, " + says) % (name, count, want) for count in sorted({count for count, lost in counts if not want <= count <= want + lost})]
    return found


def other_block(pieces):
    """The prefabs the engine turns by another block than the old mod did, unless their structure says how they stand."""
    return sorted(name for name, prefab in pieces.prefabs.items()
                  if prefab_measure.old_control(prefab)[1] is not prefab_measure.new_control(prefab)[1])


def _read(path):
    with open(path, encoding="utf-8-sig") as file:
        return file.read()


def main():
    files = [argument for argument in sys.argv[1:] if argument.lower().endswith(".txt")]
    if not files:
        raise SystemExit(__doc__)
    _, game_data, _ = old_mod.folders()
    pieces = Pieces(content.Content(), game_data)
    found = differences(pieces, _read(files[0])) + (parts(pieces, "\n".join(map(_read, files[1:]))) if len(files) > 1 else [])
    print("\n".join(found + ["%d structures and poses, %d differences" % (len(pieces.forms), len(found))]))
    print("turned by another block than in the old mod: " + ", ".join(name[len(content.NPC):] for name in other_block(pieces)))
    sys.exit(1 if found else 0)


if __name__ == "__main__":
    main()
