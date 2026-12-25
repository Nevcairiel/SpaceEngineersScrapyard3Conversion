"""Reads what stands in a mod's files: its pools, structures and themes, and what they come to.

This follows the engine's own rules as far as the tests need them. It does not validate: SY's content
check does that. Content is meant to be loaded, and to hold what this mod uses of the format.
"""
import collections
import os
import re
import xml.etree.ElementTree as ET

import old_mod

CONTENT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content")
NPC = "(NPC-SY) "
PLACEMENTS = ("Scatter", "Pinned", "Line")


def read(*path, folder=CONTENT):
    with open(os.path.join(folder, *path), "rb") as file:
        return file.read()


def key(element):
    """The id of a structure, or of an entry that is one."""
    return element.get("Id") or element.get("Prefab")


def vector(element):
    return tuple(float(element.get(axis) or 0) for axis in "xyz")


def stands(element):
    """What a structure sets of the way it stands, as prefab_measure.measure() takes it."""
    found = {tag.lower(): vector(element.find(tag)) for tag in ("Up", "Forward", "Pivot") if element.find(tag) is not None}
    if element.get("Yaw"):
        found["yaw"] = float(element.get("Yaw"))
    footprint = element.find("Footprint")
    if footprint is not None:
        found["footprint"] = vector(footprint.find("Min")), vector(footprint.find("Max"))
    return found


def yaws(placement):
    """The yaws a placement sets, of which each piece draws one. Without a Yaw it is the one a pinned piece has then."""
    return [float(yaw) for yaw in (placement.get("Yaw") or "0").split()]


class Content:
    """The files of a mod. files has their texts by path, in place of those in the folder."""
    def __init__(self, folder=CONTENT, files=None):
        self.folder = folder
        self.files = files if files is not None else {
            os.path.relpath(os.path.join(at, name), folder).replace(os.sep, "/"): read(name, folder=at)
            for at, _, names in os.walk(os.path.join(folder, "Scrapyard")) for name in sorted(names) if name.endswith(".xml")}
        self.manifest = ET.fromstring(self.files["Scrapyard/Manifest.xml"])
        # What the engine reads: the manifest and the files it lists.
        self.roots = [self.manifest] + [ET.fromstring(self.files[file.text]) for file in self.manifest.iter("File")]
        self.pools = self._named("Pool")
        self.themes = self._named("Theme")
        self.slot_profiles = self._named("SlotProfile")
        self.structure_profiles = self._named("StructureProfile")
        # Every element that names a prefab: a structure, or an entry that is one.
        self.defined = [element for root in self.roots for element in root.iter() if element.get("Prefab")]
        self.structures = {key(element): element for element in self.defined}
        self.prefabs = collections.defaultdict(list)
        for element in self.defined:
            self.prefabs[element.get("Prefab")].append(element)

        # An entry of a pool takes the pool's profile, unless it names one itself.
        self._pool_of = {entry: pool for pool in self.pools.values() for entry in pool.findall("Entry")}

    def _named(self, tag):
        return {element.get("Id"): element for root in self.roots for element in root.iter(tag)}

    def prefab_files(self):
        """Prefab id -> its file under Data."""
        return old_mod.prefab_files_in(os.path.join(self.folder, "Data", "Prefabs"))

    # --- Poses ----------------------------------------------------------------------------------

    def poses(self, name):
        """The ways a structure can lie, as (number, (roll, pitch, yaw), weight): its own, or else its profile's. None: as built.

        The number is the place in the list as written. A pose with the Weight 0 is left out and keeps its number.
        """
        element = self.structures[name]
        written = element.findall("Pose")
        if not written:
            pool = self._pool_of.get(element)
            profile = element.get("Profile") or (pool.get("Profile") if pool is not None else None)
            written = self.structure_profiles[profile].findall("Pose") if profile else []
        poses = [(number, tuple(float(pose.get(angle) or 0) for angle in ("Roll", "Pitch", "Yaw")), float(pose.get("Weight") or 1))
                 for number, pose in enumerate(written, 1)]
        return [pose for pose in poses if pose[2]]

    def forms(self):
        """What the engine measures: name -> (element, pose). Each structure as built by its id, with None, and "<id>, pose 2" for a pose that turns it."""
        forms = {}
        for name, element in self.structures.items():
            forms[name] = element, None
            forms.update({"%s, pose %d" % (name, number): (element, angles) for number, angles, _ in self.poses(name) if turns(angles)})
        return forms

    def stands_as_built(self, name):
        """Whether a piece of the structure can stand as built: it has no pose, or one that turns nothing, or a slot that takes no poses gives it."""
        poses = self.poses(name)
        return (not poses or any(not turns(angles) for _, angles, _ in poses)
                or any(self.value(slot, "Poses") == "false" and name in self.drawn(slot)
                       for root in self.roots for tag in ("Slot", "Anchor") for slot in root.iter(tag)))

    # --- Draws ----------------------------------------------------------------------------------

    def weight(self, entry, must=False):
        """What an entry weighs in a draw. Without a Weight a pool weighs what is in it, and a structure 1.

        must is for a draw that has to give a piece. The weights of nothing are then left out.
        """
        pool = self.pools.get(entry.get("Ref"))
        if entry.get("Weight") or pool is None:
            return float(entry.get("Weight") or 1)
        return sum(self.weight(inner, must) for inner in pool.findall("Entry")) + (0 if must else self.nothing(pool))

    @staticmethod
    def nothing(pool):
        return float(pool.get("NothingWeight") or 0)

    def shares(self, name, must=False):
        """Structure -> how often a pool gives it, through the pools in it. None is nothing. A structure gives itself."""
        return self.drawn(self.pools[name], must) if name in self.pools else collections.Counter({name: 1.0})

    def drawn(self, holder, must=False):
        """The same of a pool or a slot: from its Ref, or from its own entries."""
        if holder.get("Ref"):
            return self.shares(holder.get("Ref"), must)
        shares = collections.Counter()
        # Not iter(): the slots of an entry have entries too.
        entries = [(entry, self.weight(entry, must)) for entry in holder.findall("Entry")]
        nothing = 0 if must else self.nothing(holder)
        total = sum(weight for _, weight in entries) + nothing
        if nothing:
            shares[None] += nothing / total
        for entry, weight in entries:
            if weight:
                for name, share in (self.shares(entry.get("Ref"), must) if entry.get("Ref") else {key(entry): 1}).items():
                    shares[name] += share * weight / total
        return shares

    # --- Slots ----------------------------------------------------------------------------------

    def value(self, slot, name, default=None):
        """An attribute of a slot, or of its profile where the slot has none."""
        profile = self.slot_profiles[slot.get("Profile")] if slot.get("Profile") else {}
        return slot.get(name) or profile.get(name) or default

    def placement(self, slot):
        """The element that places a slot, its own or its profile's. None is a scatter without values."""
        of = [slot] + ([self.slot_profiles[slot.get("Profile")]] if slot.get("Profile") else [])
        return next((holder.find(tag) for holder in of for tag in PLACEMENTS if holder.find(tag) is not None), None)

    def is_line(self, slot):
        placement = self.placement(slot)
        return placement is not None and placement.tag == "Line"

    def _pieces(self, slot, anchor=False):
        """Structure -> how many of them the slot gives, on average. None is nothing."""
        low, _, high = self.value(slot, "Count", "1").partition("-")
        counts = range(int(low), int(high or low) + 1)
        # An anchor and the first piece of a line are always there, if the slot has any piece at all.
        firsts = sum(1 for count in counts if count) / len(counts) if anchor or self.is_line(slot) else 0
        chance = float(self.value(slot, "Chance", 1))
        pieces = collections.Counter()
        for times, must in (firsts, True), (sum(counts) / len(counts) - firsts, False):
            if times:
                for name, share in self.drawn(slot, must).items():
                    pieces[name] += chance * times * share
        return pieces

    def rolled(self, theme):
        """Slot -> how many pieces it rolls in a cluster of the theme, on average, by the names in Themes.txt.

        The slots of its structures count with it, and those of the same name are one. An anchor counts
        only if it is a line, less the piece that starts it. Conditions are taken as met.
        """
        rolled, theme = collections.Counter(), self.themes[theme]
        anchor = theme.find("Anchor")
        pieces = self._pieces(anchor, anchor=True)
        if self.is_line(anchor):
            rolled["anchor " + _shown(anchor)] = _given(pieces) - 1
        self._under(pieces, rolled)
        self._add(theme, 1, rolled)
        return dict(rolled)

    def _add(self, owner, times, rolled):
        for number, slot in enumerate(owner.findall("Slot"), 1):
            pieces = collections.Counter({name: times * count for name, count in self._pieces(slot).items()})
            rolled["slot %d %s" % (number, _shown(slot))] += _given(pieces)
            self._under(pieces, rolled)

    def _under(self, pieces, rolled):
        for name, times in pieces.items():
            if name is not None:
                self._add(self.structures[name], times, rolled)

    def anchors_that_give_nothing(self):
        """The themes the engine refuses, as their anchor can come to nothing. A line is fine: its first piece is always one."""
        return [name for name, theme in self.themes.items()
                if not self.is_line(theme.find("Anchor")) and self.drawn(theme.find("Anchor"))[None]]


def turns(angles):
    """Whether a pose turns the piece at all."""
    return any(angle % 360 for angle in angles)


def _shown(slot):
    return slot.get("Ref") or "entries"


def _given(pieces):
    return sum(count for name, count in pieces.items() if name is not None)


def comments(text):
    """The comments of a file, each on one line."""
    return [" ".join(comment.split()) for comment in re.findall("<!--(.*?)-->", text.decode("utf-8"), re.S)]
