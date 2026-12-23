"""Finds free floor in and on a building, where a vehicle can be pinned.

It goes by whole large cells: every cell that a block's box reaches into counts as full.
"""
import collections
import math

import prefab_measure

# x, y and z are the middle of the spot at floor height, in the frame of the building. clear is the free height over it.
Spot = collections.namedtuple("Spot", "x y z width length clear")

# The blocks a floor is made of. The half blocks in the hangars fill the upper half of their cell.
LEVEL = ("LargeBlockArmorBlock", "LargeHalfArmorBlock")

CELL = prefab_measure.LARGE_CELL
TOUCH = .05  # a block that reaches no further than this into a cell leaves it free
PLAY = .001


def find(prefab, floor, clear, width, length, count=1):
    """Up to count places of at least this width and length, on level floor at a height, the largest first.

    Every cell of a place has an armour block with a level top right below floor and nothing within
    clear above it, so ramps don't count. A place long enough for several is shared out from front to
    back. Of two as large, the one nearest the middle of the building is taken.
    """
    measure = prefab_measure.measure(prefab)
    low = measure.low
    below, above = set(), set()
    for (start, end), block in zip(boxes(prefab, measure), blocks(prefab)):
        cells = {(x, z) for x in _cells(start[0] - low[0], end[0] - low[0]) for z in _cells(start[2] - low[2], end[2] - low[2])}
        if block.subtype in LEVEL and abs(end[1] - floor) < TOUCH:
            below |= cells
        if start[1] < floor + clear - TOUCH and end[1] > floor + TOUCH:
            above |= cells
    free = below - above

    found = []
    while len(found) < count:
        x0, x1, z0, z1 = _largest(free, low, width, length) or (0, 0, 0, 0)
        if x0 == x1:
            break
        free -= {(x, z) for x in range(x0, x1) for z in range(z0, z1)}
        parts = min(count - len(found), int((z1 - z0) * CELL / length + PLAY))
        long = (z1 - z0) * CELL / parts
        found += [Spot(low[0] + (x0 + x1) * CELL / 2, floor, low[2] + z0 * CELL + (part + .5) * long, (x1 - x0) * CELL, long, clear)
                  for part in range(parts)]
    return found


def _largest(free, low, width, length):
    """The ends of the largest rectangle of these cells, (x0, x1, z0, z1), or None."""
    best = None
    for x0, z0 in sorted(free):
        x1, end = x0, None
        while (x1, z0) in free:
            z1 = z0
            while (x1, z1) in free and z1 != end:
                z1 += 1
            x1, end = x1 + 1, z1
            if (x1 - x0) * CELL >= width - PLAY and (end - z0) * CELL >= length - PLAY:
                away = math.hypot(low[0] + (x0 + x1) * CELL / 2, low[2] + (z0 + end) * CELL / 2)
                rank = ((x1 - x0) * (end - z0), -round(away, 3))
                if best is None or rank > best[0]:
                    best = rank, (x0, x1, z0, end)
    return best and best[1]


def fits(spot, measure, turned):
    """Whether a piece with its pivot on the middle of the spot stays within it. turned is by a quarter."""
    along, across = (0, 2) if turned else (2, 0)

    def reach(axis):
        return 2 * max(-measure.low[axis], measure.high[axis])

    return reach(across) <= spot.width + PLAY and reach(along) <= spot.length + PLAY and measure.high[1] <= spot.clear + PLAY


def blocks(prefab):
    """Every block of the building but the helpers, in the order of boxes()."""
    return [block for grid in prefab.grids for block in grid.kept()]


def boxes(prefab, measure):
    """The corners of every block's box in the frame of the building, without the helper blocks."""
    for grid, placed in zip(prefab.grids, measure.grids):
        for block in grid.kept():
            yield prefab_measure.box_of([prefab_measure.add(prefab_measure.turn(corner, placed.rotation), placed.position)
                                         for corner in prefab_measure.corners(block.low, block.high)])


def _cells(start, end):
    return range(math.floor((start + TOUCH) / CELL), math.ceil((end - TOUCH) / CELL))
