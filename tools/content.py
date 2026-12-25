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
        # Every element that names a prefab: a structure, or an entry that is one.
        self.defined = [element for root in self.roots for element in root.iter() if element.get("Prefab")]
        self.structures = {key(element): element for element in self.defined}
        self.prefabs = collections.defaultdict(list)
        for element in self.defined:
            self.prefabs[element.get("Prefab")].append(element)

    def _named(self, tag):
        return {element.get("Id"): element for root in self.roots for element in root.iter(tag)}

    def prefab_files(self):
        """Prefab id -> its file under Data."""
        return old_mod.prefab_files_in(os.path.join(self.folder, "Data", "Prefabs"))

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


def comments(text):
    """The comments of a file, each on one line."""
    return [" ".join(comment.split()) for comment in re.findall("<!--(.*?)-->", text.decode("utf-8"), re.S)]
