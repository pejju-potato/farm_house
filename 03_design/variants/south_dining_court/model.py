"""Variant: South dining court house, from the family's axis-numbered sketch of 2026-12-04. Ground floor only.
How the sketch was measured: 02_concept/sketch_ground_floor_axes/
Edit here, then run:  python 03_design/build.py   (also rewrites the Revit scripts)
Sketch axes: 1-25 run north to south, 1-35 east to west. Plan: x = 35 - sketch, y = 25 - sketch.
Walls are centre lines. Outer walls are 9" and stand inside the outline.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from engine.model import Design, Room, Roof, Wall, Opening, Flight, Fitting, PLOT_NS

W, D = 38, 24                                   # 34 ft main block + 4 ft kitchen bay towards the road
SB = dict(E=17, N=5, S=5, W=5)                  # brief N and S; W 5 as in layouts L1 / L2; E is what is left
E9, B4 = 0.75, 0.375
o = E9 / 2
UP = 10.0                                       # floor to floor, so a 12'6" straight stair fits

DESIGN = Design(
    key="south_dining_court",
    title="South dining court house (axis sketch)",
    summary=("Kitchen bay and foyer on the road side, a skylit court in the middle, dining along the south garden, "
             "a double-height stair hall and family room on the north, parents' suite at the west."),
    width=W, depth=D,
    outline=[(0, 0), (34, 0), (34, 6), (38, 6), (38, 15), (34, 15), (34, 24), (2, 24), (2, 15), (5, 15), (5, 10), (0, 10)],
    rooms=[
        # road side
        Room("Foyer", 28, 15, 34, 24, kind="circ", label=(31, 21.6)),
        Room("Kitchen", 30, 6, 38, 15, kind="live", label=(33, 10.6)),
        Room("Pantry / store", 30, 0, 34, 6, kind="store"),
        Room("Hall", 25.5, 6, 30, 15, kind="circ", label=(27.75, 12.6)),
        # middle and south
        Room("Court", 15.5, 6, 25.5, 15, kind="sky", label=(20.5, 11.2)),
        Room("Dining", 15.5, 0, 30, 6, kind="live", label=(17.7, 3.4)),
        Room("Powder room", 11, 0, 15.5, 6, kind="serv"),
        # north
        Room("Stair hall (double height)", 15.5, 15, 28, 24, kind="circ", label=(21.75, 18.2)),
        Room("Family", 2, 15, 15.5, 24, kind="live", label=(8.6, 18.4)),
        # parents' suite (west)
        Room("Parents' bedroom", 5, 6, 15.5, 15, kind="sleep", label=(9, 7.4)),
        Room("Wardrobe", 0, 6, 5, 10, kind="store"),
        Room("Toilet", 0, 0, 11, 6, kind="serv", label=(5.5, 4.4)),
    ],
    plan_walls=[
        Wall("South outer", o, o, 34 - o, o),
        Wall("East outer, pantry", 34 - o, o, 34 - o, 6 + o),
        Wall("Kitchen / pantry", 30, 6 + o, 38 - o, 6 + o),
        Wall("East outer, kitchen bay", 38 - o, 6 + o, 38 - o, 15 - o),
        Wall("Kitchen / foyer", 30, 15 - o, 38 - o, 15 - o),
        Wall("East outer, foyer", 34 - o, 15 - o, 34 - o, D - o),
        Wall("North outer", 2 + o, D - o, 34 - o, D - o),
        Wall("West outer, family", 2 + o, 15 + o, 2 + o, D - o),
        Wall("Family south outer", 2 + o, 15 + o, 5 + o, 15 + o),
        Wall("West outer, bedroom", 5 + o, 6, 5 + o, 15 + o),
        Wall("Wardrobe north outer", o, 10 + o, 5 + o, 10 + o),
        Wall("West outer, toilet", o, o, o, 10 + o),
        Wall("Toilet and powder / bedroom", o, 6, 15.5, 6),
        Wall("Bedroom / family", 5 + o, 15, 15.5, 15),
        Wall("Bedroom / court", 15.5, 6, 15.5, 15),
        Wall("Powder / dining", 15.5, o, 15.5, 6, t=B4),
        Wall("Toilet / powder", 11, o, 11, 6, t=B4),
        Wall("Dining / pantry", 30, o, 30, 6 + o, t=B4),
    ],
    openings=[
        Opening("Main door", "door", 34 - o, 18.5, "y", 3.5, swing=-1),
        Opening("Bedroom door", "door", 13.75, 15, "x", 2.75, swing=-1),
        Opening("Toilet door", "door", 8.75, 6, "x", 2.75, swing=-1),
        Opening("Wardrobe opening", "open", 5 + o, 7.4, "y", 2),
        Opening("Powder room door", "door", 15.5, 3, "y", 2.5, swing=-1),
        Opening("Pantry door", "door", 31.75, 6 + o, "x", 2.5, swing=-1),
        Opening("Folding shutters, bedroom to court", "folding", 15.5, 10.5, "y", 4.5, head=8),
        Opening("Folding doors, family to west garden", "folding", 2 + o, 19.25, "y", 7.5, head=8),
        Opening("Kitchen window", "window", 38 - o, 10.5, "y", 4, sill=3.5),
        Opening("Dining bay window, east", "window", 27.5, o, "x", 4, sill=1.5),
        Opening("Dining bay window, west", "window", 18, o, "x", 4, sill=1.5),
        Opening("Bedroom west window", "window", 5 + o, 12.75, "y", 3, sill=2.5),
        Opening("Family north window", "window", 8.5, D - o, "x", 4, sill=2.5),
        Opening("Stair hall louvre", "louvre", 25, D - o, "x", 3, sill=6),
        Opening("Toilet west vent", "louvre", o, 3, "y", 2.5, sill=5),
        Opening("Toilet south vent", "louvre", 6.5, o, "x", 2, sill=5),
        Opening("Powder room vent", "louvre", 13.25, o, "x", 1.5, sill=5),
        Opening("Wardrobe vent", "louvre", o, 8, "y", 2, sill=5),
        Opening("Pantry vent", "louvre", 32, o, "x", 2, sill=5),
    ],
    # one straight flight along the north wall, climbing west: 16 risers of 7.5" = 10 ft, 15 treads of 10" = 12'6"
    flights=[Flight(15.5, 20.375, 28, 23.625, "W", 15, z0=0, riser=7.5 / 12, floating=True)],
    fittings=[
        Fitting("Shoe rack", 30.5, 15.375, 33.5, 16.4, h=3),
        Fitting("East platform", 35.625, 6.75, 37.625, 14.25),
        Fitting("Hob", 35.75, 8.25, 37.5, 10.25, h=2.9),
        Fitting("Sink", 35.75, 10.75, 37.5, 12.75, h=2.85),
        Fitting("North counter", 31.25, 12.25, 34, 14.25),
        Fitting("South counter", 34, 6.75, 35.625, 8.75),
        Fitting("Fridge", 28.6, 6.75, 31, 9.2, h=5.8),
        Fitting("Dining table for 6", 21, 2.75, 27, 5.75, h=2.5),
        Fitting("Buffet", 19.6, 0.75, 20.8, 5.25, h=2.75),
        Fitting("Planter", 15.875, 6, 19, 7.25, h=2.5),
        Fitting("Double bed 5' x 6'6\"", 5.75, 8.5, 12.25, 13.5, h=1.5),
        Fitting("Shower", 0.75, 0.75, 3.5, 5.625, h=0.2),
        Fitting("WC", 3.9, 0.75, 5.6, 2.9, h=1.4),
        Fitting("Basin", 7.25, 0.75, 9.25, 2.25, h=2.8),
        Fitting("Powder WC", 11.375, 0.75, 13.1, 2.9, h=1.4),
        Fitting("Powder basin", 13.4, 4.1, 15.125, 5.625, h=2.8),
    ],
    voids=[("double height over the stair hall", 15.5, 15, 28, 24), ("double height over family", 2, 15, 11, 24)],
    roofs=[   # provisional flat roofs until the upper floor is designed
        Roof("Provisional roof, west", 0, 0, 15.5, 15, 10, 10, kind="slab", overhang=0),
        Roof("Provisional roof, north", 2, 15, 34, 24, 10, 10, kind="slab", overhang=0),
        Roof("Skylight over the court", 15.5, 6, 25.5, 15, 10.5, 10.5, kind="sky", overhang=0),
        Roof("Provisional roof, south", 15.5, 0, 25.5, 6, 10, 10, kind="slab", overhang=0),
        Roof("Provisional roof, east", 25.5, 0, 38, 15, 10, 10, kind="slab", overhang=0),
    ],
    upper_z=UP,
    grid_x=[0, 2, 5, 11, 15.5, 25.5, 30, 34, 38], grid_y=[0, 6, 10, 15, 24],
    setbacks=SB, site_offset=(SB["W"], PLOT_NS - SB["N"] - D),
    cars=[(48, 9), (48, 30)],
    cuts=[("A", "y", 10.5), ("B", "x", 20.5)],
    checked="2026-12-04",
    based_on=[("sketch_ground_floor_axes", "the family's axis-numbered sketch, measured"), ("site_and_options", "long side east-west, house on the north side")],
    notes=[
        "Parents' route (foyer, hall, kitchen, dining, bedroom, toilet) is all on one level. The toilet is 10'1\" x 4'10\" clear, long enough for a separate shower zone and grab bars.",
        "The parents' bedroom is small: 9'4\" x 8'3\" clear (77 sq ft), as the sketch gives it about 9 ft north-south. A double bed leaves under 3 ft on two sides.",
        "Floor to floor is 10 ft here (16 risers of 7.5\"), so the straight stair fits the 12'6\" the sketch gives it.",
        "The powder room door faces the dining room. In the sketch it seemed to open near the bedroom; guests should not pass the bedroom.",
        "The dining strip is only 5'3\" deep, so the table for 6 sits on the court edge: three chairs face the garden, three sit in the court. The planter moved west to make room.",
        "The court is open to the hall, the dining and the stair hall, with a skylight above. It needs top vents, or it will trap heat.",
        "The front strip is 17 ft to the kitchen bay and 21 ft to the foyer. Park beside the bay, not in front of it.",
        "Shown flat in 3D: the double height over the stair hall and the family room. The upper floor is not designed yet.",
        "Windows on the south, east and west need a 2'6\" to 3' chajja (not drawn yet). The floor is 1'6\" above the garden: steps and a ramp are not drawn.",
    ],
)
