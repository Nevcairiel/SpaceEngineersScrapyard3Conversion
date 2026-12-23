"""Writes the pieces of the old Scrapyard mod as content for the Scrapyard engine, into Content/.

    python tools/convert.py --sy <SY's folder> --game-data <the game's Content\\Data folder>

The two folders can also stand in SCRAPYARD_REPO and SCRAPYARD_GAME_DATA. The same files come out each
time. What is decided by hand for a piece stands in corrections.py.

This was for the one-time conversion and is kept for reference. The XML is the source from now on and is
edited by hand: running this again overwrites what was changed there.
"""
import os
import re
import textwrap
import xml.etree.ElementTree as ET
from xml.sax.saxutils import quoteattr

import corrections
import old_mod
import prefab_measure
import spots

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content")
NPC = "(NPC-SY) "
WIDTH = 100

# The engine sets every static piece this deep at least, so a GroundOffset counts only below it.
LEAST_DEPTH = -.5

# The ground under a piece may not differ by more than this, in metres, however high its floor is.
MOST_VARIATION = 4


# The buildings with vehicles: how high the floor lies over the bottom, how high the room over it has to be, and how
# wide and long a place there at least.
ROOM = {"Hangar": (2.5, 7.5, 5, 10), "Highway": (10, 5, 5, 10), "Service Station": (2.5, 2.5, 5, 5)}


class Pool:
    """A pool to write. names are the spawn groups it holds itself, and nested maps the other pools in it to theirs."""
    def __init__(self, name, comment, names, nested=None, nothing=False, one_depth=False):
        self.name, self.comment, self.names, self.nested = name, comment, names, nested or {}
        self.nothing, self.one_depth = nothing, one_depth


class Old:
    """The old mod, with all that is worked out from it."""
    def __init__(self, sy, game_data):
        self.folder = old_mod.old_folder(sy)
        self.files = old_mod.prefab_files(self.folder)
        self.groups = old_mod.read_groups(self.folder)
        self.spawners = old_mod.read_spawners(self.folder)
        blocks = prefab_measure.read_blocks(game_data)
        self.prefabs = {name: prefab_measure.load(path, blocks) for name, path in self.files.items()}
        heights = {prefab: y for group in self.groups.values() for prefab, y in group.prefabs}
        self.bottoms = {name: prefab_measure.old_bottom(prefab, heights[name]) for name, prefab in self.prefabs.items() if prefab.has_static}
        self.filled = {name for name, path in self.files.items() if _holds_items(path)}
        self.parked = self.names("HangarInternalVehicle")
        decks = [spot for name in self.names("Highway") for spot in self.spots(name)]
        self.deck = [name for name in self.parked if all(self.fits(name, spot) for spot in decks)]
        self.station = [name for name in self.parked if any(self.fits(name, spot) for station in self.names("Service Station") for spot in self.spots(station))]

    def names(self, spawner):
        return [name for name in self.spawners[spawner] if name not in old_mod.DUMMIES]

    def spots(self, name):
        """The free places for a vehicle in or on a building."""
        short = name[len(NPC):]
        room = next(room for kind, room in ROOM.items() if short.startswith(kind))
        if short in corrections.SPOTS:
            return [spots.Spot(x, room[0], z, width, length, room[1]) for x, z, width, length in corrections.SPOTS[short][0]]
        spot = spots.find(self.prefabs[name], *room)
        if spot is None:
            raise ValueError(name + ": no place for a vehicle")
        return [spot]

    def fits(self, vehicle, spot):
        return spots.fits(spot, prefab_measure.measure(self.prefabs[vehicle], **turned(vehicle[len(NPC):])), False)


def _holds_items(path):
    """Whether a cargo container was saved with something in it."""
    return any(block.get(prefab_measure.XSI_TYPE, "").endswith("CargoContainer") and block.find(".//MyObjectBuilder_InventoryItem") is not None
               for block in ET.parse(path).getroot().iter("MyObjectBuilder_CubeBlock"))


# --- What there is to write -----------------------------------------------------------------

def structure_files(old):
    """file -> (its comment, the names of the structures that stand alone, its pools)."""
    def group(number):
        return old.groups[NPC + number]

    def pool(name, spawner, comment, **more):
        return Pool(name, comment, old.names(spawner), **more)

    def rail(name, number):
        return Pool(name, "%s %s." % ("Track on ballast, set" if "Ballast" in number else "Track on a bridge, set", number[-1]),
                    [prefab for prefab, _ in group("Train Rail " + number).prefabs], one_depth=True)

    parked, deck = old.parked, old.deck
    close = old.names("CloseVehicleSecondary")
    civil = old.names("VehicleCivCore")
    flatliners = [name for name in old.names("VehicleMilCore") if name in close]
    sets = {"RailBallast%d" % n: ["(NPC-SY) Train Rail Ballast %d" % n] for n in range(1, 5)}
    sets.update({"RailBridge%d" % n: ["(NPC-SY) Train Rail Bridge %d" % n] for n in range(1, 4)})
    sets["RailBenches"] = ["(NPC-SY) Train Rail Benches"] * old.spawners["Trains"].count("(NPC-SY) Train Rail Benches")

    return {
        "Buildings.xml": (
            "The large buildings. Each kind is a pool, and the themes use most of them as the anchor of a place.",
            [], [
                pool("Hangars", "Hangar", "Wide halls with a vehicle in each. Pinned sets a piece down at an Offset from the middle of its parent's bottom: x is to the "
                                          "right, y up and z to the back. The floor is 2.5 m over the bottom. Each vehicle stands in the middle of the largest "
                                          "rectangle of level floor with nothing within 7.5 m over it. The old mod dropped them at one offset from the Remote Control "
                                          "in all seven."),
                pool("Industrial", "Industrial", "Halls, towers, tanks and workshops of a works."),
                pool("Warehouses", "Warehouse", "As wide as the hangars."),
                pool("Offices", "Office", "Half of the old list stood for no office. That chance belongs to the slot that uses the pool."),
                pool("ServiceStations", "Service Station", "Each has a vehicle under its canopy and a dumpster outside. In the old mod the vehicle stood 6 m "
                                                               "outside the wall and the dumpster in the building."),
                pool("Watchtowers", "WatchTower", "Watchtowers, and three lonely houses the old mod counted among them."),
            ]),
        "Farm.xml": (
            "What stands on a farm: silos, water towers and wind towers as anchors, and the things around them. The head of Vehicles.xml "
            "says how Yaw, Up and Forward turn a piece.",
            [], [
                pool("Silos", "Silo", None),
                pool("WaterTowers", "WaterTower", None),
                pool("WindTowers", "WindTower", None),
                pool("FarmThings", "Farm",
                     "Machines and gear of a farm. NothingWeight is the weight of no piece at all: of 22 parts here 10 are nothing, "
                     "so 55 % of the picks give something. The other pools leave that chance to the slots, as several themes share them "
                     "with different ones. This pool holds static and loose pieces, so each entry names its own profile.", nothing=True),
                pool("Fences", "Fence", "Panels for a line.", one_depth=True),
            ]),
        "Sheds.xml": (
            "Sheds and outhouses, which stand beside something larger.",
            [], [
                pool("Sheds", "ShedCore", "Beside other buildings a shed is meant to stand in 21 % of the cases only. That chance belongs to the slot."),
                pool("Outhouses", "Outhouse", None),
            ]),
        "Trains.xml": (
            "Trains on their track. Each set of track is a pool: pieces with parts of a train on them, and the last one of each set "
            "is plain track. The rails run along the forward of every piece, so a line of track goes straight ahead. The sets don't join "
            "each other, as their rails lie at different places. The head of Vehicles.xml says how Yaw, Up and Forward turn a piece.",
            [], [
                rail("RailBallast1", "Ballast 1"), rail("RailBallast2", "Ballast 2"), rail("RailBallast3", "Ballast 3"), rail("RailBallast4", "Ballast 4"),
                rail("RailBridge1", "Bridge 1"), rail("RailBridge2", "Bridge 2"), rail("RailBridge3", "Bridge 3"),
                Pool("RailBenches", "A station with benches at the track.", [prefab for prefab, _ in group("Train Rail Benches").prefabs]),
                Pool("Trains", "Any of them, as the anchor of a place. An entry can name another pool: the set is picked first, then a "
                               "piece of it. The old list names the benches four times and each set once, so they come in 4 of 11 cases.",
                     [], nested=sets),
            ]),
        "Roads.xml": (
            "What runs along a road or across the country: highway, pipeline and power line.",
            [], [
                pool("Highways", "Highway", "Broken bits of a raised road. Their ends don't match, so they stand alone. Two vehicles stand on each deck, "
                                             "10 m over the bottom. " + corrections.SPOTS["Highway #01"][1] + " "
                                             "The old mod dropped two there from some metres up."),
                pool("Pipes", "Pipeline", "Pieces of a pipeline that runs across their forward. The left end of Pipe #01 lies on the ground, "
                                          "so it can only be the first piece of a line to its right.", one_depth=True),
                pool("PipesB", "PipelineB", "Bits of pipe that lie apart from the pipeline."),
                pool("Pylons", "Powerline", "High Tension #02 has fallen over, which is rare."),
                pool("Billboards", "Billboard", None),
            ]),
        "Machines.xml": (
            "Machines of a building site, and dumpsters.",
            [], [
                pool("TowerCranes", "TowerCrane", None),
                pool("Excavators", "Excavator", None),
                pool("Dumpsters", "Dumpster", None),
            ]),
        "Vehicles.xml": (
            "Wrecked vehicles. None is static: they are set down whole and settle on the ground. The old mod had long lists of vehicles that "
            "repeated each other. Here a larger pool holds a smaller one instead.\n\n"
            "Which way a piece faces: left alone, the engine takes it from the cockpit or Remote Control in the prefab, as the old mod did. "
            "Where that looks another way than the vehicle drives, the piece says it itself. Yaw counts in degrees, clockwise from above, from the main grid's own forward, on "
            "the grid's own up, so Yaw 0 is not the same as none: it stands the piece as its grid was built. Where the grid was built on its "
            "side, Up and Forward name the two directions on the grid's axes instead.",
            old.station + flatliners, [
                Pool("DeckVehicles", "Those that fit any place on the deck of a highway: 5 by 10 m, and 5 m high. The Skudas are rarer.", deck),
                Pool("ParkedVehicles", "Those the old mod put inside hangars, on highways and at service stations.",
                     [name for name in parked if name not in deck], nested={"DeckVehicles": deck}),
                Pool("RoadVehicles", "What stands beside a road or a building: those above, and some more. A pool in a pool must weigh what "
                                     "its entries weigh together, or they come less often than those that stand here.",
                     [name for name in close if name not in parked], nested={"ParkedVehicles": parked}),
                Pool("CivilianVehicles", "All civilian vehicles, in the same way: those above, and bikes, buses and other odd ones.",
                     [name for name in civil if name not in close], nested={"RoadVehicles": [name for name in civil if name in close]}),
                pool("MilitaryVehicles", "VehicleMilCore", "The Flatliners are in here too. A structure in two pools is written once, above, "
                                                           "and the pools refer to it."),
            ]),
        "Aircraft.xml": (
            "Crashed aircraft. The old mod dropped them from some metres up. The engine sets them down whole. "
            "The head of Vehicles.xml says how Yaw turns a piece.",
            [], [pool("Aircraft", "VehiclePlaneCore", None)]),
    }


# --- One piece ------------------------------------------------------------------------------

def facing(prefab, value):
    """The attributes and child elements that turn a piece as corrections.FACING says."""
    if isinstance(value, tuple):
        return {}, [_vector("Up", value[0]), _vector("Forward", value[1])]
    # A Yaw stands the piece on its main grid's own up. Where the marker block has another, it would lie on its side.
    found = prefab_measure.new_control(prefab)
    if found:
        up = prefab_measure.rotation_of(prefab, found)[1]
        if prefab_measure.dot(up, prefab.grids[prefab_measure.main_grid(prefab)].rotation[1]) < .999:
            raise ValueError("%s: its up is not that of its main grid, so it takes Up and Forward in place of a Yaw" % prefab.path)
    return {"Yaw": _number(value)}, []


def turned(short):
    """How corrections.py turns a piece, as prefab_measure.measure() takes it."""
    value = corrections.FACING.get(short, (None,))[0]
    if isinstance(value, tuple):
        return {"up": value[0], "forward": value[1]}
    return {} if value is None else {"yaw": value}


def depth(old, name, one_depth):
    """The GroundOffset of a static piece, or None where it needs none, and why it is not the old one.

    one_depth has the names of all the pieces that share a depth, if this is one of them.
    """
    short, prefab = name[len(NPC):], old.prefabs[name]
    if short in corrections.GROUND_OFFSET:
        return corrections.GROUND_OFFSET[short]
    offset, reason = round(min(old.bottoms[other] for other in one_depth or [name]), 2), None

    # Small grids stand on the floor of a large one: as low as they are over the bottom, so deep may it go.
    measure = prefab_measure.measure(prefab, **turned(short))
    small = [grid.low[1] for grid in measure.grids if grid.blocks and not grid.large]
    if small and min(small) < -offset:
        deepest = -int(min(small) * 10) / 10
        reason = "Set %s m deep in place of the old %s m, or the small grids in it, %.2f m over its bottom, would end up in the ground." % (
            _number(-deepest), _number(-offset), min(small))
        offset = deepest
    return (offset if offset < LEAST_DEPTH else None), reason


def piece(old, name, one_depth):
    """The attributes and children of a structure, without its profile, and the notes on it."""
    short, prefab = name[len(NPC):], old.prefabs[name]
    attributes, children, notes = {"Prefab": name}, [], []
    if short in corrections.FACING:
        value, reason = corrections.FACING[short]
        more, children = facing(prefab, value)
        attributes.update(more)
        notes.append(reason)
    if prefab.has_static:
        offset, reason = depth(old, name, one_depth)
        if offset is not None:
            attributes["GroundOffset"] = _number(offset)
        if reason:
            notes.append(reason)
    if short in corrections.NOTES:
        notes.append(corrections.NOTES[short])
    if short in corrections.FLOOR:
        height, what = corrections.FLOOR[short]
        attributes["MaxHeightVariation"] = _number(min(height - .5, MOST_VARIATION))
        notes.append("%s %s m over the bottom, so the ground under it may differ by more than the 2 m of the profile." % (what, _number(height)))
    if short in corrections.LIMITS:
        limits, reason = corrections.LIMITS[short]
        attributes.update({limit: _number(value) for limit, value in limits.items()})
        notes.append(reason)
    if sum(block.type == "RemoteControl" for grid in prefab.grids for block in grid.blocks) > 1:
        notes.append("It has more than one Remote Control. They all go.")
    if name in old.filled:
        notes.append("Its cargo containers held a few items in the old mod. Here they start empty.")
    return attributes, children + slots(old, name), notes


def slots(old, name):
    """The slots of a building with room for vehicles, as lines."""
    short = name[len(NPC):]
    if not short.startswith(tuple(ROOM)):
        return []
    lines, station = [], short.startswith("Service Station")
    for spot in old.spots(name):
        comment = "Free: %s by %s m, %s m high." % (_number(spot.width), _number(spot.length), _number(spot.clear))
        refs = ["ParkedVehicles"]
        if short.startswith("Highway"):
            refs = ["DeckVehicles"]
        elif station:
            refs = [vehicle for vehicle in old.station if old.fits(vehicle, spot)]
            comment += " " + corrections.SPOTS[short][1] if short in corrections.SPOTS else ""
            comment += " Only %s small enough%s." % (("this vehicle is", "") if len(refs) == 1 else ("these vehicles are", ", so the slot lists them itself"))
        lines += _slot(comment, refs, {}, (spot.x, spot.y, spot.z))
    if station:
        lines += _slot("OnGround sets it on the terrain, on the side away from the lane, so it needs no height.",
                       ["Dumpsters"], {"OnGround": "true", "Yaw": "90"}, (14, None, 0))
    return lines


def _slot(comment, refs, pinned, at):
    offset = "<Offset%s />" % "".join(" %s=\"%s\"" % (axis, _number(value)) for axis, value in zip("xyz", at) if value is not None)
    # The element indents its children by 6 at most.
    lines = _comment(comment, 0, WIDTH - 6)
    lines.append("<Slot Ref=%s>" % quoteattr(refs[0]) if len(refs) == 1 else "<Slot>")
    if len(refs) > 1:
        lines += ["  <Entry Ref=%s />" % quoteattr(ref) for ref in refs]
    return lines + ["  <Pinned%s>%s</Pinned>" % ("".join(" %s=\"%s\"" % pair for pair in pinned.items()), offset), "</Slot>"]


def profile(old, name):
    return "Building" if old.prefabs[name].has_static else "Loose"


# --- Writing --------------------------------------------------------------------------------

def _number(value):
    text = ("%.2f" % value).rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def _vector(tag, vector):
    return "<%s x=\"%s\" y=\"%s\" z=\"%s\" />" % ((tag,) + tuple(_number(value) for value in vector))


def _comment(text, indent, width=WIDTH):
    """The lines of a comment. An empty line parts two paragraphs."""
    if "--" in text:
        raise ValueError("a comment can't hold two hyphens: " + text)
    pad = "  " * indent
    if len(pad) + len(text) + 9 <= width and "\n" not in text:
        return [pad + "<!-- " + text + " -->"]
    lines = []
    for paragraph in text.split("\n\n"):
        lines += [""] + textwrap.wrap(paragraph, width, initial_indent=pad + "  ", subsequent_indent=pad + "  ",
                                      break_long_words=False, break_on_hyphens=False)
    return [pad + "<!--"] + lines[1:] + [pad + "-->"]


def _element(tag, attributes, children, indent):
    pad = "  " * indent
    head = pad + "<" + tag + "".join(" %s=%s" % (key, quoteattr(value)) for key, value in attributes.items())
    if not children:
        return [head + " />"]
    return [head + ">"] + [pad + "  " + child for child in children] + [pad + "</" + tag + ">"]


def _xml(root, body):
    return ("\n".join(["<?xml version=\"1.0\" encoding=\"utf-8\"?>"] + root + body) + "\n").encode("utf-8")


def _root(tag, attributes=""):
    # The schema helps an editor. The game doesn't read it.
    return "<%s%s xmlns:xsi=\"http://www.w3.org/2001/XMLSchema-instance\"" % (tag, attributes)


def _entries(old, pool):
    """The entries of a pool: (attributes, children, notes), the nested pools first."""
    prefab_of = {name: name for name in old.prefabs}
    prefab_of.update({name: group.prefabs[0][0] for name, group in old.groups.items() if len(group.prefabs) == 1})
    everything = pool.names + [name for names in pool.nested.values() for name in names]
    if all(name in old.groups for name in everything):
        # All on one scale, that of the entries the pool holds itself, or of its pools if it holds none.
        values = old_mod.weights(everything, old.groups)
        factor = old_mod.scale(everything, old.groups) / old_mod.scale(pool.names, old.groups) if pool.names else 1
        values = {name: value * factor for name, value in values.items()}
    else:
        # The prefabs of one group, which share its frequency evenly.
        values = {name: 1 for name in everything}

    entries = []
    for ref, names in pool.nested.items():
        entries.append(({"Ref": ref, "Weight": sum(values[name] for name in set(names))}, [], []))
    if pool.nested and not pool.names:
        # Pools only: the most common of them weighs 1.
        weights = [entry[0]["Weight"] for entry in entries]
        one = max(set(weights), key=weights.count)
        for entry in entries:
            entry[0]["Weight"] /= one

    # A list can name the same piece again.
    own = [prefab_of[name] for name in dict.fromkeys(pool.names)]
    for name in dict.fromkeys(pool.names):
        prefab = prefab_of[name]
        if prefab in old.structures:
            attributes, children, notes = {"Ref": prefab}, [], []
        else:
            attributes, children, notes = piece(old, prefab, own if pool.one_depth else None)
        entries.append((dict([next(iter(attributes.items())), ("Weight", values[name])] + list(attributes.items())[1:]), children, notes))
    for attributes, _, _ in entries:
        if attributes["Weight"] == 1:
            del attributes["Weight"]
        else:
            attributes["Weight"] = _number(attributes["Weight"])
    return entries, own


def _pool(old, pool):
    entries, own = _entries(old, pool)
    comment, attributes = pool.comment or "", {"Id": pool.name}

    profiles = {profile(old, name) for name in own if name not in old.structures}
    if len(profiles) == 1:
        attributes["Profile"] = profiles.pop()
    elif profiles:
        for entry in entries:
            if "Prefab" in entry[0]:
                entry[0]["Profile"] = profile(old, entry[0]["Prefab"])
    if pool.nothing:
        attributes["NothingWeight"] = _number(old_mod.nothing(old.spawners["Farm"], old.groups))

    # What is said of every piece is said once, up here.
    for note in entries[0][2][:]:
        if all(note in notes for _, _, notes in entries):
            comment += " " + note
            for _, _, notes in entries:
                notes.remove(note)
    for ref in pool.nested if pool.names else ():
        # On its own scale that pool adds up to something else than it weighs here.
        inside = sum(float(entry[0].get("Weight", 1)) for entry in _entries(old, old.pools[ref])[0])
        weight = next(float(entry[0]["Weight"]) for entry in entries if entry[0].get("Ref") == ref)
        comment += " The weights in %s add up to %s, and a weight of 1 there is as much as %s here. That makes %s, to be worked out again " \
                   "when that pool changes." % (ref, _number(inside), _number(weight / inside), _number(weight))
    if pool.one_depth:
        deepest = round(min(old.bottoms[name] for name in own), 2)
        others = [name for name in own if round(old.bottoms[name], 2) != deepest]
        comment += " They all stand %s m deep, so that a line of them has no steps on level ground." % _number(-deepest)
        if others:
            comment += " The old mod had %s." % _listed(["%s at %s m" % (name[len(NPC):], _number(-old.bottoms[name])) for name in others])

    lines = [""] + (_comment(comment.strip(), 1) if comment else []) + ["  <Pool" + "".join(" %s=%s" % (key, quoteattr(value)) for key, value in attributes.items()) + ">"]
    for attributes, children, notes in entries:
        if notes:
            lines += _comment(" ".join(notes), 2)
        lines += _element("Entry", attributes, children, 2)
    return lines + ["  </Pool>"]


def _listed(parts):
    return parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " and " + parts[-1]


def _structures(old, comment, structures, pools):
    lines = _comment(comment, 0) + [_root("ScrapyardContent"), "                  xsi:noNamespaceSchemaLocation=\"../Scrapyard.xsd\">"]
    if structures:
        lines += [""] + _comment("In more than one pool or slot, so they stand here and those refer to them.", 1)
    for name in structures:
        attributes, children, notes = piece(old, name, None)
        if notes:
            lines += _comment(" ".join(notes), 1)
        lines += _element("Structure", dict(attributes, Profile=profile(old, name)), children, 1)
    for pool in pools:
        lines += _pool(old, pool)
    first = next(i for i, line in enumerate(lines) if line.endswith("Scrapyard.xsd\">"))
    if lines[first + 1] == "":
        del lines[first + 1]
    return _xml([], lines + ["</ScrapyardContent>"])


def _manifest(old, files):
    shared = {name for _, _, pools in files.values() for pool in pools if pool.one_depth for name in pool.names}
    higher = ["%s (%s)" % (name[len(NPC):], _number(-bottom)) for name, bottom in old.bottoms.items()
              if bottom > LEAST_DEPTH and name not in shared]
    lines = _comment("The Scrapyard mod, converted from its version for Modular Encounters Systems to the Scrapyard engine. The prefabs are "
                     "the old ones, unchanged. The game loads what is in Data, the engine this file and those it lists. The mod shares its "
                     "prefab ids with the engine's own example mod, so load only one of the two.\n\n"
                     "The weights in the pools are the odds the old lists of spawn groups meant: the frequency of a group, times how often a "
                     "list names it, on a scale where the most common value in a pool is 1. The old spawner only asked whether a list names a "
                     "group at all, so some pieces came more often than meant, and some less.", 0)
    lines += [_root("ScrapyardManifest", " SchemaVersion=\"1\" Id=\"Scrapyard\""), "                   xsi:noNamespaceSchemaLocation=\"Scrapyard.xsd\">"]
    lines += _comment("The pieces, one file for each kind of them", 1)
    lines += ["  <File>Scrapyard/Structures/%s</File>" % name for name in files]
    lines += ["  <File>Scrapyard/Loot.xml</File>", ""]
    lines += _comment("Set once for the whole mod: whose the wrecks are (Data/Factions.sbc), what is in them, and what is taken out of the "
                      "prefabs. A theme can have another Owner and other Loot, a structure other Loot and other Processing.", 1)
    lines += ["  <Defaults Owner=\"SCRAP\" Loot=\"BasicLoot\" Processing=\"StripLegacyHelpers\" />", ""]
    lines += _comment("The prefabs were built for the old spawner, which needed a Remote Control in each of them. The engine works out which way a "
                      "piece faces before it takes them out.", 1)
    lines += ["  <ProcessingRules Id=\"StripLegacyHelpers\">",
              "    <RemoveBlocks Name=\"%s\" />" % prefab_measure.HELPER_NAME,
              "    <RemoveBlocks Type=\"%s\" />" % prefab_measure.HELPER_TYPE]
    lines += _comment("Loot adds to what a container holds, so cargo containers start empty.", 2)
    lines += ["    <ClearInventories Type=\"CargoContainer\" />", "  </ProcessingRules>", ""]
    lines += _comment("What the pieces have in common. Building is for all that is static: it needs a slope of 8 degrees at most, and ground that "
                      "differs by 2 m at most under the piece.\n\n"
                      "The engine sets a static piece %s m under the lowest ground below it, so that no edge hangs in the air (the world's settings "
                      "can change that figure). A GroundOffset "
                      "sinks it by that much under the highest ground, if that is deeper. Those in the pools are what the old mod came to on level "
                      "ground, worked out from its files.\n\n"
                      "These stood less deep and come a little lower now (the old depth in metres, below 0 over the ground): %s."
                      % (_number(-LEAST_DEPTH), _listed(higher)), 1)
    lines += ["  <StructureProfile Id=\"Building\" MaxSlope=\"8\" MaxHeightVariation=\"2\" />"]
    lines += _comment("Loose is for vehicles and other things that settle by themselves", 1)
    lines += ["  <StructureProfile Id=\"Loose\" MaxSlope=\"12\" />", "</ScrapyardManifest>"]
    return _xml([], lines)


# The old loot profiles: container type, how many blocks of a piece are filled, the blocks, and a comment.
LOOT = [
    ("Locker", "0-8", [("CargoContainer", "LargeBlockLockers")], "Food, tools, money, components, first aid, gas bottles and a pistol in lockers"),
    ("Armory", "0-8", [("CargoContainer", "LargeBlockLockerRoomCorner"), ("CargoContainer", "LargeBlockWeaponRack")],
     "Weapons, ammunition and tools. The old mod misspelled the weapon rack, so it filled none. The small racks on some vehicles were in no "
     "rule and stay empty"),
    ("CargoContainer", "0-6", [("CargoContainer", "LargeBlockLargeIndustrialContainer"), ("CargoContainer", "LargeBlockSmallContainer"),
                               ("CargoContainer", "SmallBlockSmallContainer"), ("CargoContainer", "SmallBlockMediumContainer"),
                               ("CargoContainer", "SmallBlockLargeContainer"), ("CubeBlock", "Freight1"), ("CubeBlock", "Freight2"),
                               ("CubeBlock", "Freight3")],
     "Components, food and ammunition. The Freight blocks look like decoration but hold something. For ClearInventories in the manifest they "
     "are no cargo containers, so what a prefab has in them stays"),
    ("O2H2", "1-8", [("OxygenGenerator", None)],
     "Ice in at least one oxygen generator, if there is any. Without a Subtype every generator counts, also ones the old mod did not name. "
     "No prefab here has one of those"),
    ("Cockpit", "0-8", [("Cockpit", "SmallBlockCockpit"), ("Cockpit", "DBSmallBlockFighterCockpit"), ("Cockpit", "RoverCockpit"),
                        ("Cockpit", "OpenCockpitSmall")], "Food, first aid and money that a driver left behind"),
]


def _loot():
    lines = _comment("What is in the wrecks. A rule fills some of the blocks it names in a piece, as many as its Count rolls, each with what the "
                     "container type gives (Data/ContainerTypes.sbc). These are the rules of the old mod with its container types. Blocks it "
                     "named that stand in none of the prefabs are left out.", 0)
    lines += [_root("ScrapyardContent"), "                  xsi:noNamespaceSchemaLocation=\"Scrapyard.xsd\">", "  <LootRules Id=\"BasicLoot\">"]
    for name, count, blocks, comment in LOOT:
        lines += _comment(comment, 2) + ["    <Rule Container=\"%s\" Count=\"%s\">" % ("(NPC-SY)%s-LootContainer" % name, count)]
        lines += ["      <Block Type=\"%s\"%s />" % (kind, " Subtype=\"%s\"" % subtype if subtype else "") for kind, subtype in blocks]
        lines += ["    </Rule>"]
    return _xml([], lines + ["  </LootRules>", "</ScrapyardContent>"])


def _bytes(*path):
    with open(os.path.join(*path), "rb") as file:
        return file.read()


def build(sy, game_data):
    """Path in Content/ -> what goes there."""
    old = Old(sy, game_data)
    files = structure_files(old)
    old.structures = {name for _, structures, _ in files.values() for name in structures}
    old.pools = {pool.name: pool for _, _, pools in files.values() for pool in pools}
    planetary = os.path.join(old.folder, "Prefabs", "Planetary")
    example = os.path.join(sy, "mods", "ScrapyardExample")
    written = {"Data/Prefabs/" + os.path.relpath(path, planetary).replace("\\", "/"): _bytes(path) for path in old.files.values()}
    written["Data/ContainerTypes.sbc"] = _bytes(old.folder, "ContainerTypes.sbc")
    written["Data/Factions.sbc"] = _bytes(example, "Data", "Factions.sbc")
    written["Scrapyard/Scrapyard.xsd"] = _bytes(example, "Scrapyard", "Scrapyard.xsd")
    written["Scrapyard/Manifest.xml"] = _manifest(old, files)
    written["Scrapyard/Loot.xml"] = _loot()
    for name, (comment, structures, pools) in files.items():
        written["Scrapyard/Structures/" + name] = _structures(old, comment, structures, pools)
    return written


def leftovers(content, written):
    """The files among those of the script that it does not write. The game's own cache is no such file."""
    found = []
    for folder in "Data", "Scrapyard":
        for at, _, names in os.walk(os.path.join(content, folder)):
            found += [os.path.relpath(os.path.join(at, name), content).replace("\\", "/") for name in names if not name.endswith(".sbcB5")]
    return sorted(set(found) - set(written))


def main():
    written = build(*old_mod.folders())
    changed = 0
    for path, data in written.items():
        target = os.path.join(CONTENT, *path.split("/"))
        if os.path.exists(target) and _bytes(target) == data:
            continue
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as file:
            file.write(data)
        changed += 1
        if not path.startswith("Data/Prefabs/"):
            print("wrote " + path)
    print("%d files, %d of them new or changed" % (len(written), changed))
    for path in leftovers(CONTENT, written):
        print("not written by this script, and left alone: " + path)


if __name__ == "__main__":
    main()
