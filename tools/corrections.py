"""What the conversion sets by hand, each with its reason. The reason goes into the XML as a comment
above the piece, or once at the top of its pool if all pieces there have the same.

The keys are prefab ids without the "(NPC-SY) " that all of them start with.
"""

# How deep a static piece stands, in place of the depth the old mod gave it.
GROUND_OFFSET = {
}

# Which way a piece faces: a yaw in degrees on the main grid's own axes, or up and forward there.
_FENCE = "The panels were built with the wall along their forward. A quarter turn to the right makes them look across it, " \
         "so a line to a panel's right (Direction 90) joins the walls end to end."
FACING = {
    "Fence #01": (90, _FENCE),
    "Fence #02": (90, _FENCE),
    "Fence #03": (90, _FENCE),
    "Scav #01": (0, "Its two Remote Controls look opposite ways, and nothing says which one counts. This is the way of the first, "
                     "and of the cockpit."),
}

# Vehicles whose Remote Control doesn't look where they drive. The old mod turned them by it all the same. Forward is their nose here,
# so that a theme can say how a vehicle stands to what is beside it.
_UP, _LEFT, _AHEAD, _BACK = (0, 1, 0), (-1, 0, 0), (0, 0, -1), (0, 0, 1)
_BACKWARDS = "The old mod had it facing backwards."
_SIDEWAYS = "The old mod had it facing sideways."
FACING.update({name: (0, _BACKWARDS) for name in (
    "Antonio Vanderas #01", "Antonio Vanderas #02", "Antonio Vanderas #03", "Beetle #01", "Combine Harvester 02",
    "KCLang Truck #01", "KCLang Truck #02", "KCLang Truck #03", "M8 Collie Pickup #01", "M8 Collie Pickup #03",
    "Rush Jeep #01", "Skuda #01", "Skuda #02", "Skuda #03", "Tom Cruiser #01", "Tom Cruiser #02")})
FACING.update({
    # Built the other way round than Locust Recon Buggy #01.
    "Locust Recon Buggy #02": (180, _BACKWARDS),
    # The cockpit looks back over the tail. Its gun and thrusters say where the nose is.
    "FlyBy Knight #01": (0, _SIDEWAYS),
    "WRK-64 Rusty Crane #02": (0, _SIDEWAYS),
    # These were built lying on another side, so a yaw is not enough.
    "Rust and Ready #01": ((_LEFT, _BACK), _SIDEWAYS),
    "Rust and Ready #02": ((_LEFT, _BACK), _SIDEWAYS),
    "Rust and Ready #03": ((_LEFT, _BACK), _BACKWARDS),
    # Only the cutter of a harvester. Combine Harvester 01 has the same one in front.
    "Combine Harvester 03": ((_BACK, _LEFT), _BACKWARDS),
    "Tractor and Cultivator": ((_AHEAD, _LEFT), _SIDEWAYS),
    "Flatliner #02": ((_LEFT, _AHEAD), "The old mod had it lying on its side, unlike the other six."),
})

# Track whose rails ran across its forward. All others have them along it.
_RAILS = "A quarter turn brings the rails along the forward."
FACING.update({"Rail Ballast %d%s" % (n, x): ((_AHEAD, _UP), _RAILS) for n in (2, 3) for x in "ABCD"})
FACING.update({"Rail Station Benches 0%d" % n: ((_AHEAD, _UP), _RAILS) for n in (1, 2, 3, 4)})
FACING.update({"Rail Bridge 1%s" % x: (-90, _RAILS) for x in "ABC"})

# What else a reader should know of a piece.
NOTES = {
    "Silo #03": "It stood this deep in the old mod too, which may have been a mistake there.",
}

# Where vehicles are pinned, in place of the largest free floor: x, z, width and length of each spot in the piece's frame.
_DECK = "The deck is dented, by more than a metre in places. They stand where it is mostly flat."
SPOTS = {
    "Highway #01": ([(-2.5, 2, 5, 10), (2.5, 11.25, 5, 10)], _DECK),
    "Highway #02": ([(0, -8.75, 5, 10), (-2.5, 6.25, 5, 10)], _DECK),
    "Service Station #02": ([(-5, 0, 2.5, 15)], "Freight and planters stand in the lane, which leaves one column of 2.5 m. The largest free floor "
                                              "is inside the shop."),
}

# How high the lowest thing the ground must not reach is over the bottom of a piece, for pieces that find few places with
# the 2 m of their profile. The ground under it may then differ by this less half a metre, and by 4 m at most.
FLOOR = {
    "Garage 01": (5, "The floor is"),
    "Industrial Tower #04": (5, "The floor is"),
}
FLOOR.update({"Highway #0%d" % n: (10, "The deck is") for n in (1, 2)})
FLOOR.update({"Rail Ballast %d%s" % (n, x): (4.54 if n == 2 else 4.59, "The rails are") for n in (2, 3) for x in "ABCD"})
FLOOR.update({"Rail Station Benches 0%d" % n: (4.63, "The rails are") for n in (1, 2, 3, 4)})
FLOOR.update({"Rail Bridge %d%s" % (n, x): (9.64 if n == 1 else 22.11, "The lowest part of a train is") for n in (1, 2) for x in "ABC"})
FLOOR.update({"Tower Crane #0%d" % n: (7.5, "The jib is at least") for n in range(1, 9)})

# MaxSlope and MaxHeightVariation, where a piece needs others than its profile has.
LIMITS = {
}
