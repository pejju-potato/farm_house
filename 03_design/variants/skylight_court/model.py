"""Variant: Skylight courtyard house, from the family's sketch of 2026-12-03. Ground floor only for now.
How the sketch was measured: 02_concept/sketch_ground_floor/
Edit here, then run:  python 03_design/build.py   (also rewrites the Revit script)
Walls are centre lines. Outer walls are 9" and stand inside the 37 x 24 ft outline.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from engine.model import Design, Room, Roof, Wall, Opening, Flight, Fitting, PLOT_NS

W, D = 37, 24                                   # L2: 37 ft east-west, 24 ft north-south
SB = dict(E=18, N=3.25, S=5, W=5)               # setbacks of layout L2 (not confirmed yet)
E9, B4 = 0.75, 0.375                            # 9" load-bearing wall, 4.5" partition
o = E9 / 2                                      # centre line of an outer wall

DESIGN = Design(
    key="skylight_court",
    title="Skylight courtyard house (family sketch)",
    summary=("Ground floor from the family's sketch: entry, prayer and kitchen on the road side, "
             "family room and skylit courtyard in the middle, parents' bedroom and baths at the west."),
    width=W, depth=D,
    rooms=[
        # road side (east)
        Room("Prayer", 31, 17.5, 37, 24, kind="live", note="north-east corner, curtain on the west side"),
        Room("Prayer lobby", 28, 17.5, 31, 24, kind="circ"),
        Room("Ledge", 26, 17.5, 28, 24, kind="store", note="box in the sketch: storage or seat, to confirm"),
        Room("Foyer", 26, 12.5, 37, 17.5, kind="circ"),
        Room("Kitchen", 26, 0, 37, 12.5, kind="live", label=(31.4, 7.2)),
        # middle
        Room("Family", 15, 0, 26, 12.5, kind="live"),
        Room("Skylight courtyard", 15, 12.5, 26, 24, kind="sky", label=(20.5, 16.2)),
        Room("Stair", 11, 12.5, 15, 24, kind="circ", label=(13.1, 21.5)),
        Room("Passage", 11, 0, 15, 12.5, kind="circ"),
        # private side (west)
        Room("Parents' bedroom", 0, 12.5, 11, 24, kind="sleep", label=(4, 14.6)),
        Room("Lobby", 5.5, 8.5, 11, 12.5, kind="circ"),
        Room("Common bath", 5.5, 0, 11, 8.5, kind="serv", note="space 7, use assumed"),
        Room("Wardrobe", 0, 7, 5.5, 12.5, kind="store", note="space 8, use assumed"),
        Room("Parents' bath", 0, 0, 5.5, 7, kind="serv", note="space 9, use assumed"),
    ],
    plan_walls=[
        Wall("South outer", o, o, W - o, o), Wall("North outer", o, D - o, W - o, D - o),
        Wall("West outer", o, o, o, D - o), Wall("East outer", W - o, o, W - o, D - o),
        Wall("Bedroom wing", 11, o, 11, D - o),
        Wall("Bedroom / baths", o, 12.5, 11, 12.5),
        Wall("Family / court", 15, 12.5, 26, 12.5),
        Wall("Court / entry", 26, 12.5, 26, D - o),
        Wall("Kitchen / foyer", 29.5, 12.5, W - o, 12.5),
        Wall("Prayer / foyer", 31, 17.5, W - o, 17.5, t=B4),
        Wall("Ledge / foyer", 26, 17.5, 28, 17.5, t=B4),
        Wall("Bath wing divider", 5.5, o, 5.5, 12.5, t=B4),
        Wall("Common bath / lobby", 5.5, 8.5, 11, 8.5, t=B4),
        Wall("Wardrobe / parents' bath", o, 7, 5.5, 7, t=B4),
    ],
    openings=[
        Opening("Main door", "double", W - o, 15, "y", 4, swing=-1),
        Opening("Lobby opening", "open", 11, 10.5, "y", 3),
        Opening("Bedroom door", "door", 8.6, 12.5, "x", 3, swing=1),
        Opening("Common bath door", "door", 8.6, 8.5, "x", 2.5, swing=-1),
        Opening("Wardrobe door", "open", 3, 12.5, "x", 2.5),
        Opening("Parents' bath door", "door", 3, 7, "x", 2.5, swing=-1),
        Opening("Family to court", "open", 20.5, 12.5, "x", 8),
        Opening("Garden door", "door", 13, o, "x", 3, swing=1),
        Opening("Family window", "window", 20.5, o, "x", 6, sill=1.5),
        Opening("Kitchen south window", "window", 32, o, "x", 5, sill=3.5),
        Opening("Kitchen east window", "window", W - o, 6, "y", 4, sill=3.5),
        Opening("Prayer window", "window", W - o, 20.75, "y", 2.5, sill=3),
        Opening("Foyer louvre to court", "louvre", 26, 15, "y", 3, sill=3),
        Opening("Bedroom west window", "window", o, 19, "y", 5, sill=2.5),
        Opening("Bedroom north window", "window", 5.5, D - o, "x", 4, sill=2.5),
        Opening("Wardrobe vent", "louvre", o, 9.75, "y", 2, sill=5),
        Opening("Parents' bath vent", "louvre", 3, o, "x", 2, sill=5),
        Opening("Common bath vent", "louvre", 8.25, o, "x", 2, sill=5),
        Opening("Court north louvre", "louvre", 24, D - o, "x", 3, sill=3),
    ],
    # L-stair: 9 + 9 risers of 7" = 10'6"; 8 treads of 10.5" in each flight, landing in the corner
    flights=[
        Flight(11.375, 12.75, 14.875, 19.75, "N", 8, z0=0),
        Flight(14.875, 19.75, 21.875, 23.25, "E", 8, z0=5.25),
    ],
    fittings=[
        Fitting("Kitchen counter, east", 34.25, 0.75, 36.25, 12.125),
        Fitting("Kitchen counter, south", 28.25, 0.75, 34.25, 2.75),
        Fitting("Breakfast counter", 26, 2.75, 28.25, 8.25),
        Fitting("Double bed 5' x 6'6\"", 0.75, 16.5, 7.25, 21.5, h=1.5),
        Fitting("Ledge", 26.375, 17.6875, 28, 23.25, h=1.5),
        Fitting("Stair landing", 11.375, 19.75, 14.875, 23.25, h=5.25),
    ],
    roofs=[   # provisional flat roofs until the upper floor is designed
        Roof("Provisional roof, west", 0, 0, 15, 24, 10.5, 10.5, kind="slab", overhang=0),
        Roof("Provisional roof, family", 15, 0, 26, 12.5, 10.5, 10.5, kind="slab", overhang=0),
        Roof("Skylight", 15, 12.5, 26, 24, 12.0, 12.0, kind="sky", overhang=0),
        Roof("Provisional roof, east", 26, 0, 37, 24, 10.5, 10.5, kind="slab", overhang=0),
    ],
    grid_x=[0, 5.5, 11, 15, 26, 37], grid_y=[0, 7, 12.5, 17.5, 24],
    setbacks=SB, site_offset=(SB["W"], PLOT_NS - SB["N"] - D),
    cars=[(51, 7), (51, 17)],      # both south of the main door, so the entrance stays clear
    cuts=[("A", "y", 10.5), ("B", "x", 20.5)],
    checked="2026-12-03",
    based_on=[("sketch_ground_floor", "the family's sketch, measured"), ("site_and_options", "site layout L2, house on the north side")],
    notes=[
        "Parents' daily route (foyer, kitchen, family, passage, bedroom, bath) is all on one level.",
        "The lines between family and passage in the sketch could be steps. They are drawn flat here to keep that route level.",
        "Spaces 7, 8 and 9 are not named in the photo: common bath, wardrobe and parents' bath are assumptions.",
        "The bedroom was widened from about 9'10\" in the sketch to 11 ft (grid) so a double bed fits.",
        "The floor is 1'6\" above the garden: the main door needs steps and a ramp in front (not drawn yet). Cars park south of the door.",
        "The skylight needs vents at the top and shading, or the court will overheat. It is not designed yet.",
        "Windows on the south, east and west need a 2'6\" to 3' chajja (not drawn yet). The north side has only a 3'3\" gap.",
    ],
)
