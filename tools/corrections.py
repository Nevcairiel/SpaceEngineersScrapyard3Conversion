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

# What else a reader should know of a piece.
NOTES = {
    "Silo #03": "It stood this deep in the old mod too, which may have been a mistake there.",
}

# MaxSlope and MaxHeightVariation, where a piece needs others than its profile has.
LIMITS = {
}
