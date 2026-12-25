"""Works out from a prefab file how the engine will stand the piece, without the game.

This follows the engine's own rules (SY, Engine/Prefabs: PieceMeasurer, OrientationPick, GridLinks).
The content check has the engine measure every piece too, and compare_measures.py holds the two
against each other.

A piece frame has its origin in the middle of the piece's bottom; +y is up and -z is forward. All
lengths are in metres. A rotation is held as three rows: where right, up and backward point. A
point is a row vector, as in the game.
"""
import collections
import glob
import math
import os
import struct
import xml.etree.ElementTree as ET

XSI_TYPE = "{http://www.w3.org/2001/XMLSchema-instance}type"
BUILDER = "MyObjectBuilder_"
DIRECTIONS = {
    "Forward": (0, 0, -1), "Backward": (0, 0, 1), "Left": (-1, 0, 0),
    "Right": (1, 0, 0), "Up": (0, 1, 0), "Down": (0, -1, 0),
}
UPRIGHT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
LARGE_CELL, SMALL_CELL = 2.5, .5

# Blocks that only the old mod's spawner needed. The content's processing rules remove the same ones.
HELPER_TYPE = "RemoteControl"
HELPER_NAME = "DeleteThisBlock"

# What the game's files say of a block. critical and final are shares of its integrity: a block works
# above critical, once it is built further than final.
BlockDef = collections.namedtuple("BlockDef", "large size control critical final computer")

# low and high are the corners of a block's cells on its grid.
Block = collections.namedtuple("Block", "type subtype name low high cells forward up size id top main working control computer")


class Grid:
    def __init__(self, large, static, rotation, position):
        self.large, self.static, self.rotation, self.position = large, static, rotation, position
        self.blocks = []
        self.unknown = 0

    @property
    def cell(self):
        return LARGE_CELL if self.large else SMALL_CELL

    def kept(self):
        """The blocks left once the helpers are gone."""
        return [block for block in self.blocks if not is_helper(block)]


class Prefab:
    def __init__(self, path, grids):
        self.path, self.grids = path, grids

    @property
    def unknown(self):
        """How many blocks the game has no definition for."""
        return sum(grid.unknown for grid in self.grids)

    @property
    def has_static(self):
        return any(grid.static and grid.kept() for grid in self.grids)


# --- Vectors --------------------------------------------------------------------------------

def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def minus(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def times(a, factor):
    return (a[0] * factor, a[1] * factor, a[2] * factor)


def unit(a):
    length = math.sqrt(dot(a, a))
    return times(a, 1 / length) if length > 1e-9 else None


def turn(point, rotation):
    right, up, back = rotation
    return (point[0] * right[0] + point[1] * up[0] + point[2] * back[0],
            point[0] * right[1] + point[1] * up[1] + point[2] * back[1],
            point[0] * right[2] + point[1] * up[2] + point[2] * back[2])


def then(first, second):
    """The rotation that turns by the first and then by the second."""
    return tuple(turn(row, second) for row in first)


def inverse(rotation):
    return tuple(zip(*rotation))


def facing(forward, up):
    """The rotation that looks along forward. Up gives way where the two are not square."""
    back = unit(times(forward, -1))
    right = back and unit(cross(up, back))
    return (right, cross(back, right), back) if right else UPRIGHT


def pose_turn(roll, pitch, yaw):
    """How a pose turns the blocks in the piece's frame, in degrees: by the roll, then the pitch, then the yaw.

    Roll 90 lays the piece on its right side, Pitch 90 stands it on its tail and Yaw 90 turns it to the right.
    """
    def of(degrees):
        # A quarter turn is exact, as the engine has it.
        quarter = degrees / 90 % 4
        if quarter in (0, 1, 2, 3):
            return ((0, 1), (1, 0), (0, -1), (-1, 0))[int(quarter)]
        return math.sin(math.radians(degrees)), math.cos(math.radians(degrees))

    (sin_r, cos_r), (sin_p, cos_p), (sin_y, cos_y) = of(roll), of(pitch), of(yaw)
    return then(then(((cos_r, -sin_r, 0), (sin_r, cos_r, 0), (0, 0, 1)), ((1, 0, 0), (0, cos_p, sin_p), (0, -sin_p, cos_p))),
                ((cos_y, 0, sin_y), (0, 1, 0), (-sin_y, 0, cos_y)))


def corners(low, high):
    return [(x, y, z) for x in (low[0], high[0]) for y in (low[1], high[1]) for z in (low[2], high[2])]


def box_of(points):
    x, y, z = zip(*points)
    return (min(x), min(y), min(z)), (max(x), max(y), max(z))


# --- Reading --------------------------------------------------------------------------------

def read_blocks(game_data):
    """(type, subtype) -> BlockDef, of every block in the game's files."""
    strength = {element.findtext("Id/SubtypeId"): float(element.findtext("MaxIntegrity") or 0)
                for element in ET.parse(os.path.join(game_data, "Components.sbc")).getroot().iter("Component")}
    blocks = {}
    for path in sorted(glob.glob(os.path.join(game_data, "CubeBlocks", "*.sbc"))):
        for element in ET.parse(path).getroot().iter("Definition"):
            cube_size = element.findtext("CubeSize")
            if element.find("Id") is None or cube_size is None:
                continue
            key = (_plain(element.findtext("Id/TypeId") or ""), element.findtext("Id/SubtypeId") or "")
            size = _cells(element.find("Size"), (1, 1, 1))
            if 0 in size:
                raise ValueError("%s: the size of block %s/%s could not be read" % (path, key[0], key[1]))
            components = [(part.get("Subtype"), int(part.get("Count"))) for part in element.iterfind("Components/Component")]
            critical = _critical(element.find("CriticalComponent"), components, strength)
            stages = [float(stage.get("BuildPercentUpperBound")) for stage in element.iterfind("BuildProgressModels/Model")]
            final = max(stages) * (critical or 1) if stages else 0
            blocks[key] = BlockDef(cube_size == "Large", size, element.findtext("EnableShipControl") == "true",
                                   critical, final, any(name == "Computer" for name, _ in components))
    return blocks


def _critical(element, components, strength):
    """The share of its integrity a block needs more than to work: all up to the critical components, less one of those."""
    if element is None or not components:
        return 0
    total = sum(strength[name] * count for name, count in components)
    index, passed = int(element.get("Index") or 0), 0
    for name, count in components:
        passed += strength[name] * count
        if name == element.get("Subtype"):
            if index == 0:
                return (passed - strength[name]) / total
            index -= 1
    return 0


def load(path, blocks):
    """Reads a prefab file. blocks is what read_blocks() gave."""
    grids = []
    # Not iter(): a projector holds grids of its own further down.
    for element in ET.parse(path).getroot().findall("./Prefabs/Prefab/CubeGrids/CubeGrid"):
        placed = element.find("PositionAndOrientation")
        rotation, position = UPRIGHT, (0, 0, 0)
        if placed is not None:
            rotation = facing(_vector(placed.find("Forward")), _vector(placed.find("Up")))
            position = _vector(placed.find("Position"))
        grid = Grid(element.findtext("GridSizeEnum") == "Large", element.findtext("IsStatic") == "true", rotation, position)
        for block in element.find("CubeBlocks"):
            read = _block(block, grid, blocks)
            if read is None:
                grid.unknown += 1
            else:
                grid.blocks.append(read)
        grids.append(grid)
    return Prefab(path, grids)


def _block(element, grid, blocks):
    """None for a block the game does not have in this grid's size."""
    kind, subtype = _plain(element.get(XSI_TYPE, BUILDER + "CubeBlock")), element.findtext("SubtypeName") or ""
    definition = blocks.get((kind, subtype))
    if definition is None or definition.large != grid.large:
        return None

    turned = element.find("BlockOrientation")
    forward = DIRECTIONS[turned.get("Forward", "Forward") if turned is not None else "Forward"]
    up = DIRECTIONS[turned.get("Up", "Up") if turned is not None else "Up"]

    # The block's own z runs along its forward, its y along its up and its x along the third axis.
    side = cross(forward, up)
    size = tuple(abs(side[i]) * definition.size[0] + abs(up[i]) * definition.size[1] + abs(forward[i]) * definition.size[2] for i in range(3))
    first = _cells(element.find("Min"), (0, 0, 0))
    low = tuple((cell - .5) * grid.cell for cell in first)
    high = tuple(low[i] + size[i] * grid.cell for i in range(3))
    cells = tuple(range(first[i], first[i] + size[i]) for i in range(3))

    working = works(definition, float(element.findtext("BuildPercent") or 1), float(element.findtext("IntegrityPercent") or 1))
    main = "true" in (element.findtext("IsMainCockpit"), element.findtext("IsMainRemoteControl"))
    top = int(element.findtext("TopBlockId") or 0)
    return Block(kind, subtype, element.findtext("CustomName") or None, low, high, cells, forward, up, definition.size,
                 int(element.findtext("EntityId") or 0), top, main, working, definition.control, definition.computer)


def works(definition, built, whole):
    """Whether a block built and whole to these shares works. Compared in single precision, like the game:
    four pieces have a cockpit that is built to its limit exactly, and there it does not work. The game rounds
    a little more on the way, which changes no block of the old prefabs."""
    def single(value):
        return struct.unpack("f", struct.pack("f", value))[0]

    return (built == 1 or single(built) > single(definition.final)) and single(whole) > single(definition.critical)


def _plain(type_name):
    return type_name[len(BUILDER):] if type_name.startswith(BUILDER) else type_name


def _cells(element, default):
    """Written as attributes (x="1") or, as some block sizes are, as elements (<X>1</X>)."""
    if element is None:
        return default
    return tuple(int(element.get(axis) or element.findtext(axis.upper()) or 0) for axis in "xyz")


def _vector(element):
    return tuple(float(element.get(axis) or element.findtext(axis.upper()) or 0) for axis in "xyz")


# --- Measuring ------------------------------------------------------------------------------

def is_helper(block):
    return block.type == HELPER_TYPE or block.name == HELPER_NAME


def main_grid(prefab):
    """The static grid with the most blocks, else the grid with the most, as the file has them."""
    return max(range(len(prefab.grids)), key=lambda g: (prefab.grids[g].static, len(prefab.grids[g].blocks) + prefab.grids[g].unknown, -g))


def control(prefab, grids):
    """(grid, block) of the block the game turns a prefab by among those of these grids, or None."""
    blocks = [(g, block) for g in grids for block in prefab.grids[g].blocks]
    cockpits = [found for found in blocks if found[1].type in ("Cockpit", "CryoChamber") and found[1].working]
    remotes = [found for found in blocks if found[1].type == "RemoteControl"]
    # max() takes the first of equals, as the game does. A mere seat only counts without a Remote Control.
    if cockpits:
        best = max(cockpits, key=lambda found: (found[1].main, found[1].control))
        if best[1].control or not remotes:
            return best
    if remotes:
        return max(remotes, key=lambda found: found[1].main)
    return next((found for found in blocks if found[1].type == "FlightMovementBlock"), None)


def rotation_of(prefab, found):
    """How a block stands in the file."""
    g, block = found
    return then(facing(block.forward, block.up), prefab.grids[g].rotation)


def old_control(prefab):
    """The block the old mod turned the prefab by: of all grids at once."""
    return control(prefab, range(len(prefab.grids)))


def new_control(prefab):
    """The block the engine takes: the main grid is asked first."""
    return control(prefab, [main_grid(prefab)]) or old_control(prefab)


GridMeasure = collections.namedtuple("GridMeasure", "large static parent blocks blocks_in_file ownable low high rotation position")


class Measure:
    """low and high are the corners of the box the engine plans with, blocks those of the box around the blocks.
    They are the same unless the structure has a Footprint."""
    def __init__(self, source, low, high, grids, blocks=None):
        self.source, self.low, self.high, self.grids, self.blocks = source, low, high, grids, blocks or (low, high)

    @property
    def size(self):
        return minus(self.high, self.low)

    @property
    def has_static(self):
        return any(grid.static and grid.blocks for grid in self.grids)

    def text(self, name):
        """As the engine's Measures.txt writes a structure."""
        lines = ["Structure " + name, "  oriented by: " + self.source]
        lines += ["  %s: %s to %s" % (word, _text(low), _text(high)) for word, (low, high) in (("box", (self.low, self.high)), ("measured", self.blocks))]
        lines.append("  blocks: %d, static: %s" % (sum(grid.blocks for grid in self.grids), "yes" if self.has_static else "no"))
        for g, grid in enumerate(self.grids):
            lines.append("  grid %d: %s, %s, parent %s, blocks %d of %d, %s, lowest %s" % (
                g, "large" if grid.large else "small", "static" if grid.static else "dynamic", "none" if grid.parent < 0 else grid.parent,
                grid.blocks, grid.blocks_in_file, "ownable" if grid.ownable else "not ownable", _number(grid.low[1] if grid.blocks else 0)))
            lines.append("    forward %s, up %s, at %s" % (_text(times(grid.rotation[2], -1)), _text(grid.rotation[1]), _text(grid.position)))
        return "\n".join(lines) + "\n"


def measure(prefab, yaw=None, up=None, forward=None, pivot=None, footprint=None, pose=None):
    """How the engine will stand the piece.

    yaw, or up and forward, are what the structure sets. A yaw turns the piece from the way it stands
    without one, up and forward are on the main grid's own axes. footprint is the structure's Footprint,
    two corners from the middle of the bottom of the blocks, and takes the place of their box. pivot is its
    Pivot, from the middle of the bottom of that box. pose is (roll, pitch, yaw) of one of its poses, which turns
    the piece from how it stands by the others.
    """
    main = main_grid(prefab)
    if up is not None:
        # Up stays as it is written, and forward gives way where the two are not square.
        square = cross(up, cross(forward, up))
        rotation, source = then(facing(square, up), prefab.grids[main].rotation), "Override on grid %d" % main
    else:
        found = new_control(prefab)
        if found:
            g, block = found
            rotation = rotation_of(prefab, found)
            source = "Block on grid %d, %s/%s%s" % (g, block.type, block.subtype, " '%s'" % block.name if block.name else "")
        else:
            rotation, source = prefab.grids[main].rotation, "MainGrid on grid %d" % main
        if yaw is not None:
            angle = math.radians(yaw)
            rotation = then(facing((math.sin(angle), 0, -math.cos(angle)), (0, 1, 0)), rotation)
    if pose is not None:
        # The frame turns against the blocks: they turn in it, and it stays level.
        rotation = then(inverse(pose_turn(*pose)), rotation)

    # First in the piece's own axes, still from the file's origin: the pivot comes out of the box.
    to_piece = inverse(rotation)
    boxes, bounds = [], []
    for grid in prefab.grids:
        placed, at = then(grid.rotation, to_piece), turn(grid.position, to_piece)
        points = []
        for block in grid.kept():
            own = [add(turn(corner, placed), at) for corner in corners(block.low, block.high)]
            points += own
            bounds += _wheel(block, grid, placed, at) if block.type == "Wheel" else own
        boxes.append(box_of(points) if points else None)

    blocks = low, high = box_of([corner for box in boxes if box for corner in box])
    # A wheel counts for the pivot as the round thing it is, not as its cells.
    wheel_low, wheel_high = box_of(bounds)
    origin = ((wheel_low[0] + wheel_high[0]) / 2, wheel_low[1], (wheel_low[2] + wheel_high[2]) / 2)
    if footprint is not None:
        low, high = (add(origin, corner) for corner in footprint)
        origin = ((low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2)
    if pivot is not None:
        origin = add(origin, pivot)

    parents = _parents(prefab)
    grids = []
    for g, grid in enumerate(prefab.grids):
        kept = grid.kept()
        box = boxes[g] or (origin, origin)
        grids.append(GridMeasure(grid.large, grid.static, parents[g], len(kept), len(grid.blocks) + grid.unknown, any(block.computer for block in kept),
                                 minus(box[0], origin), minus(box[1], origin), then(grid.rotation, to_piece),
                                 minus(turn(grid.position, to_piece), origin)))
    return Measure(source, minus(low, origin), minus(high, origin), grids, tuple(minus(corner, origin) for corner in blocks))


def _wheel(block, grid, placed, at):
    """Two opposite corners of the box around a wheel, taken as a cylinder about its own up."""
    axle = unit(turn(block.up, placed))
    radius, half_width = min(block.size[0], block.size[2]) * grid.cell / 2, block.size[1] * grid.cell / 2
    centre = add(turn(times(add(block.low, block.high), .5), placed), at)
    half = tuple(half_width * abs(axle[i]) + radius * math.sqrt(max(0, 1 - axle[i] * axle[i])) for i in range(3))
    return [minus(centre, half), add(centre, half)]


def _parents(prefab):
    """For each grid the one that holds it by a rotor, piston or suspension, or -1."""
    grid_of = {}
    for g, grid in enumerate(prefab.grids):
        for block in grid.kept():
            if block.id:
                grid_of.setdefault(block.id, g)
    parents = [-1] * len(prefab.grids)
    for holder, grid in enumerate(prefab.grids):
        for block in grid.kept():
            held = grid_of.get(block.top) if block.top else None
            if held is not None and held != holder and parents[held] == -1:
                parents[held] = holder
    return parents


def old_bottom(prefab, y):
    """How far the piece's lowest point lay above the old mod's spawn point.

    The game puts the centre of the box around the prefab as it was saved at the spawn point plus the
    spawn group's Position (y is its height), then turns the prefab upright about the middle of its
    marker block (MyPrefabManager). The spawn point was on the ground: the old mod asked for 0 to 1 m
    above it, but its Random.Next(0, 1) always gives 0.
    """
    whole = []
    for grid in prefab.grids:
        if grid.blocks:
            low, high = box_of([corner for block in grid.blocks for corner in (block.low, block.high)])
            whole += [add(turn(corner, grid.rotation), grid.position) for corner in corners(low, high)]
    low, high = box_of(whole)
    found = old_control(prefab)
    g, block = found
    marker = add(turn(times(add(block.low, block.high), .5), prefab.grids[g].rotation), prefab.grids[g].position)
    up = rotation_of(prefab, found)[1]
    lowest = min(dot(minus(add(turn(corner, grid.rotation), grid.position), marker), up)
                 for grid in prefab.grids for block in grid.kept() for corner in corners(block.low, block.high))
    return y + marker[1] - (low[1] + high[1]) / 2 + lowest


def parts(prefab):
    """Into how many parts the piece comes apart once the helpers are gone: 1 if it holds.

    Every grid counts one more for each island of touching cells beyond its first.
    """
    count = 1
    for grid in prefab.grids:
        blocks = grid.kept()
        cells = {(x, y, z): b for b, block in enumerate(blocks) for x in block.cells[0] for y in block.cells[1] for z in block.cells[2]}
        parent = list(range(len(blocks)))

        def root(b):
            while parent[b] != b:
                parent[b] = parent[parent[b]]
                b = parent[b]
            return b

        for (x, y, z), b in cells.items():
            for beside in ((x + 1, y, z), (x, y + 1, z), (x, y, z + 1)):
                if beside in cells:
                    parent[root(b)] = root(cells[beside])
        count += max(0, len({root(b) for b in range(len(blocks))}) - 1)
    return count


def _number(value):
    text = "%.3f" % value
    return "0.000" if text == "-0.000" else text


def _text(vector):
    return "(" + ", ".join(_number(value) for value in vector) + ")"
