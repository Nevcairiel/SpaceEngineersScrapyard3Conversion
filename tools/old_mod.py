"""Reads what the old Scrapyard spawned, and how often, from its files for Modular
Encounters Systems.

A spawner holds a list of spawn groups and picked one of them. A list that repeats a name
means it to come more often, so a name counts here each time it is written. The old mod never did
that: MES only asks whether a name is in the list.
"""
import argparse
import collections
import glob
import os
import re
import xml.etree.ElementTree as ET

# A group: how often it comes, and its prefabs with the height each is set to.
Group = collections.namedtuple("Group", "name frequency prefabs")

# Groups that spawn an empty grid, for a piece that does not come.
DUMMIES = ("(NPC-SY) Dummy Grid", "(NPC-SY) Dummy Grid x100")

# Groups the engine has no use for: the grid a cluster grew from, and the dummies.
HELPER_GROUPS = ("(NPC-SY) Cluster Core",) + DUMMIES
HELPER_FOLDERS = ("Core Prefab", "Dummy")


def folders(arguments=None):
    """SY's folder, the game's Content\\Data folder and the old mod's Data folder, from the command line or
    the environment."""
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--sy", default=os.environ.get("SCRAPYARD_REPO"))
    parser.add_argument("--game-data", default=os.environ.get("SCRAPYARD_GAME_DATA"))
    parser.add_argument("--old-mod", default=os.environ.get("SCRAPYARD_OLD_MOD"))
    known, _ = parser.parse_known_args(arguments)
    if not known.sy or not os.path.isdir(os.path.join(known.sy, "mods", "ScrapyardExample")):
        raise SystemExit("give the folder of the Scrapyard engine's repository with --sy or in SCRAPYARD_REPO")
    if not known.game_data or not os.path.isdir(os.path.join(known.game_data, "CubeBlocks")):
        raise SystemExit("give the game's Content\\Data folder with --game-data or in SCRAPYARD_GAME_DATA")
    if not known.old_mod or not os.path.isdir(os.path.join(known.old_mod, "Data", "SpawnGroups")):
        raise SystemExit("give the folder of the old Scrapyard mod with --old-mod or in SCRAPYARD_OLD_MOD")
    return known.sy, known.game_data, os.path.join(known.old_mod, "Data")


def read_groups(old):
    """name -> Group, of the groups on planets."""
    groups = {}
    for path in sorted(glob.glob(os.path.join(old, "SpawnGroups", "Planetary", "*.sbc"))):
        for element in ET.parse(path).getroot().iter("SpawnGroup"):
            name = element.findtext("Id/SubtypeId")
            group = Group(name, float(element.findtext("Frequency")),
                          [(prefab.get("SubtypeId"), float(prefab.findtext("Position/Y") or 0)) for prefab in element.iter("Prefab")])
            if groups.setdefault(name, group) != group:
                raise ValueError("the spawn group '%s' is written twice, and not the same" % name)
    return groups


def read_spawners(old):
    """Spawner -> the names in its list, a repeated one as often as it is written."""
    spawners = {}
    for element in ET.parse(os.path.join(old, "Behaviours", "Spawners.sbc")).getroot().iter("EntityComponent"):
        name = re.fullmatch(r"\(NPC-SY\)\s*(.+)-Spawner", element.findtext("Id/SubtypeId")).group(1)
        if name in spawners:
            raise ValueError("the spawner '%s' is written twice" % name)
        spawners[name] = re.findall(r"\[SpawnGroups:(.*?)\]", element.findtext("Description"))
    return spawners


def prefab_files(old):
    """Prefab id -> file, without those of the helper groups."""
    return prefab_files_in(os.path.join(old, "Prefabs", "Planetary"))


def prefab_files_in(folder):
    """The same of the folders in one."""
    files = {}
    for path in sorted(glob.glob(os.path.join(folder, "*", "*.sbc"))):
        if os.path.basename(os.path.dirname(path)) in HELPER_FOLDERS:
            continue
        element = ET.parse(path).getroot().find("./Prefabs/Prefab/Id")
        name = element.get("Subtype") or element.findtext("SubtypeId")
        if name in files:
            raise ValueError("two files hold the prefab '%s'" % name)
        files[name] = path
    return files


def scale(names, groups):
    """What weighs 1 among these names: the most common value, and the larger one on a tie."""
    counts = collections.Counter(_values(names, groups).values())
    return max(counts, key=lambda value: (counts[value], value))


def weights(names, groups):
    """name -> weight, for the entries a pool holds itself. The dummies have none: see nothing()."""
    one = scale(names, groups)
    return {name: value / one for name, value in _values(names, groups).items()}


def nothing(names, groups):
    """The weight of nothing among these names, on the scale of the others."""
    return sum(groups[name].frequency for name in names if name in DUMMIES) / scale(names, groups)


def _values(names, groups):
    times = collections.Counter(name for name in names if name not in DUMMIES)
    return {name: groups[name].frequency * count for name, count in times.items()}
