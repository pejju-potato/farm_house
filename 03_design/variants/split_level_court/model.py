"""Variant: Split-level court house, from Pavan's DXF of 2026-12-04 (misc/farmhouse.dxf). Ground floor.
How the DXF was read: 02_concept/split_level_dxf/
Plan coordinates = DXF feet minus (5, 13): the house's south-west corner is 0, 0.
Levels: z is measured from the main floor, which is 1'6" above the garden (DXF level 1'6").
  garden 0'0" = -1.5 | foyer, kitchen, dining 1'6" = 0 | lounge 2'6" = 1 | raised court 3'0" = 1.5 | family, bedroom suite 4'6" = 3
  upper floor: east part 11' = 9.5, west part 14' = 12.5. Every riser is 6".
Walls are centre lines. Outer walls are 9" and stand inside the outline.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from engine.model import Design, Room, Roof, Wall, Opening, Flight, Fitting

W, D = 39, 25
E9, B4 = 0.75, 0.375
o = E9 / 2
R = 0.5                     # every riser 6"
UP_E, UP_W = 9.5, 12.5      # upper floor east (11' level) and west (14' level), from the main floor
SUITE = 3.0                 # family and parents' suite at 4'6"
SILL = lambda s: SUITE + s  # sill heights in the raised rooms

DESIGN = Design(
    key="split_level_court",
    title="Split-level court house (DXF)",
    summary=("Pavan's DXF: entry steps to a 1'6\" foyer and kitchen, a 2'6\" lounge, a 3'0\" raised court with floor seating at the dining table, "
             "and the family room and parents' suite at 4'6\". The stair climbs from the family room to the 11' upper level."),
    width=W, depth=D, ffl_abs=1.5,
    outline=[(3, 25), (35, 25), (35, 15), (39, 15), (39, 5), (35, 5), (35, 0), (30, 0), (30, 5), (10, 5), (10, 0), (0, 0),
             (0, 10), (5, 10), (5, 15), (3, 15)],
    rooms=[
        Room("Foyer", 25, 15, 35, 25, h=UP_E, kind="circ", label=(30.5, 19.6)),
        Room("Kitchen", 30, 5, 39, 15, h=UP_E, kind="live", label=(33.6, 10.6)),
        Room("Store", 30, 0, 35, 5, h=UP_E, kind="store"),
        Room("Dining", 23, 5, 30, 15, h=UP_E, kind="live", label=(28.4, 13.4)),
        Room("Raised court", 15, 5, 23, 15, z=1.5, h=UP_W - 1.5, kind="sky", label=(19, 13.4)),
        Room("Lounge", 18, 18, 25, 25, z=1, h=UP_W - 1, kind="live", label=(21, 20.4)),
        Room("Stair", 15, 15, 25, 18, z=SUITE, h=UP_W - SUITE, kind="circ", label=(17.5, 16.6)),
        Room("Steps and planter", 15, 18, 18, 25, z=1, h=UP_W - 1, kind="circ", label=(16.5, 23.8)),
        Room("Family", 3, 15, 15, 25, z=SUITE, h=UP_W - SUITE, kind="live", label=(9, 19.2)),
        Room("Parents' bedroom", 5, 5, 15, 15, z=SUITE, h=UP_W - SUITE, kind="sleep", label=(13.1, 9.2)),
        Room("Toilet", 0, 0, 5, 10, z=SUITE, h=UP_W - SUITE, kind="serv", label=(2.5, 8.6)),
        Room("Wardrobe", 5, 0, 10, 5, z=SUITE, h=UP_W - SUITE, kind="store", label=(7.5, 3.4)),
    ],
    plan_walls=[
        Wall("North outer, west", 3 + o, D - o, 25, D - o, h=UP_W),
        Wall("North outer, east", 25, D - o, 35 - o, D - o, h=UP_E),
        Wall("East outer, foyer", 35 - o, 15 - o, 35 - o, D - o, h=UP_E),
        Wall("Kitchen north wall", 30, 15 - o, 39 - o, 15 - o, h=UP_E),
        Wall("East outer, kitchen bay", 39 - o, 5 + o, 39 - o, 15 - o, h=UP_E),
        Wall("Kitchen south wall", 30, 5 + o, 39 - o, 5 + o, h=UP_E),
        Wall("Store east", 35 - o, o, 35 - o, 5 + o, h=UP_E),
        Wall("Store south", 30 + o, o, 35 - o, o, h=UP_E),
        Wall("Store west", 30 + o, o, 30 + o, 5 + o, h=UP_E),
        Wall("South outer, dining", 25, 5 + o, 30, 5 + o, h=UP_E),
        Wall("South outer, court and bedroom", 10 - o, 5 + o, 25, 5 + o, h=UP_W),
        Wall("Wardrobe east", 10 - o, o, 10 - o, 5 + o, h=UP_W),
        Wall("Toilet and wardrobe south", o, o, 10 - o, o, h=UP_W),
        Wall("Toilet west", o, o, o, 10 - o, h=UP_W),
        Wall("Toilet north", o, 10 - o, 5 + o, 10 - o, h=UP_W),
        Wall("Bedroom west", 5 + o, 10 - o, 5 + o, 15 + o, h=UP_W),
        Wall("Family south outer", 3 + o, 15 + o, 5 + o, 15 + o, h=UP_W),
        Wall("Family west", 3 + o, 15 + o, 3 + o, D - o, h=UP_W),
        Wall("Toilet / wardrobe and bedroom", 5, o, 5, 10 - o, t=B4, h=UP_W),
        Wall("Wardrobe / bedroom", 5, 5, 10 - o, 5, t=B4, h=UP_W),
        Wall("Family / bedroom", 5 + o, 15, 15, 15, h=UP_W),
        Wall("Bedroom / court", 15, 5 + o, 15, 15, h=UP_W),
    ],
    openings=[
        Opening("Main door", "door", 35 - o, 17.47, "y", 3.6, swing=-1),
        Opening("Store door", "door", 31.25, 5 + o, "x", 2.5, swing=-1),
        Opening("Bedroom door", "door", 13.07, 15, "x", 2.85, sill=SUITE, head=SILL(7), swing=-1),
        Opening("Wardrobe door", "door", 8.25, 5, "x", 2.25, sill=SUITE, head=SILL(7), swing=-1),
        Opening("Toilet door", "door", 5, 3.75, "y", 2.25, sill=SUITE, head=SILL(7), swing=-1),
        # windows: not in the DXF, proposed here
        Opening("Family north window", "window", 9, D - o, "x", 5, sill=SILL(2.5), head=SILL(7)),
        Opening("Wooden folding doors, family to west", "shutter", 3 + o, 20, "y", 8.2, sill=SUITE, head=SILL(7.5)),
        Opening("Bedroom south window", "window", 12.5, 5 + o, "x", 3.5, sill=SILL(2.5), head=SILL(7)),
        Opening("Bedroom west window", "window", 5 + o, 12.5, "y", 3, sill=SILL(2.5), head=SILL(7)),
        Opening("Toilet vent", "louvre", o, 5, "y", 2, sill=SILL(5), head=SILL(7)),
        Opening("Wardrobe vent", "louvre", 7.5, o, "x", 2, sill=SILL(5), head=SILL(7)),
        Opening("Full-length glass, court and dining", "glass", 20.15, 5 + o, "x", 8.5, sill=0, head=9),
        Opening("Full-length glass, dining", "glass", 27.5, 5 + o, "x", 3.8, sill=0, head=9),
        Opening("Wooden folding shutters, bedroom to court", "shutter", 15, 10, "y", 7.5, sill=SUITE, head=SILL(7)),
        Opening("Kitchen east window 6 ft", "window", 39 - o, 10, "y", 6, sill=3.5, head=7),
        Opening("Store vent", "louvre", 32.5, o, "x", 2, sill=5, head=7),
        Opening("Lounge north window", "window", 21.5, D - o, "x", 4, sill=1 + 2.5, head=1 + 7),
        Opening("Foyer north window", "window", 30, D - o, "x", 4, sill=3.5, head=7),
    ],
    flights=[
        Flight(15, 15.375, 25, 18, "E", 12, z0=SUITE, riser=R, floating=True),       # main stair: 4'6" -> 11', floating steel or wood
        Flight(24, 18, 25, 24.625, "W", 1, z0=0, riser=R, steps=True),                 # foyer 1'6" -> lounge 2'6"
        Flight(15, 18, 18, 22.5, "W", 3, z0=1, riser=R, steps=True),                   # lounge 2'6" -> family 4'6"
        Flight(23, 12.125, 25, 15, "W", 2, z0=0, riser=R, steps=True),                 # dining 1'6" -> raised court 3'0"
        Flight(35, 15, 39, 25, "W", 2, z0=-1.5, riser=R, steps=True),                  # garden 0'0" -> foyer 1'6"
    ],
    platforms=[
        ("Family +4'6\"", 3, 15, 15, 25, SUITE), ("Bedroom +4'6\"", 5, 5, 15, 15, SUITE),
        ("Toilet +4'6\"", 0, 0, 5, 10, SUITE), ("Wardrobe +4'6\"", 5, 0, 10, 5, SUITE),
        ("Lounge +2'6\"", 18, 18, 24, 25, 1), ("Raised court +3'0\"", 15, 5, 23, 15, 1.5),
    ],
    fittings=[
        Fitting("Planters, court", 15.4, 5.6, 19.8, 14.6, h=1.5, z0=1.5),
        Fitting("Floor cushions", 21.2, 6.2, 22.8, 11.5, h=0.3, z0=1.5),
        Fitting("Dining table, 2'6\" high", 23, 5.75, 27, 12.1, h=2.5),
        Fitting("Chairs", 27.4, 6.2, 29, 11.5, h=1.5),
        Fitting("East platform", 37, 7, 38.625, 14.25),
        Fitting("South platform", 32.5, 5.75, 38.625, 7),
        Fitting("Store shelves", 30.75, 1, 33.5, 2.5, h=6),
        Fitting("Foyer console", 30, 16, 33, 18, h=2.75),
        Fitting("Planters, foyer", 25, 22.5, 34.625, 24.625, h=2),
        Fitting("Planter, lounge", 15, 22.5, 18, 24.625, h=2, z0=1),
        Fitting("Double bed 5' x 6'6\"", 5.4, 7.4, 11.4, 12.6, h=1.5, z0=SUITE),
        Fitting("Sofa", 4.5, 22.4, 12.4, 24.6, h=2.6, z0=SUITE),
    ],
    voids=[("double height", 15, 5, 25, 25)],
    roofs=[   # upper floor slabs on the two sides; the middle (court, lounge, stair) stays open
        Roof("Upper floor slab, west +14'", 0, 0, 15, 25, UP_W, UP_W, kind="slab", overhang=0),
        Roof("Upper floor slab, east +11'", 25, 0, 39, 22.5, UP_E, UP_E, kind="slab", overhang=0),
        Roof("Skylight over the foyer green pocket", 25, 22.5, 35, 25, UP_E, UP_E, kind="sky", overhang=0),
    ],
    upper_z=UP_E, levels=[("Upper floor west +14'", UP_W)],
    slabs=[   # Pavan 2026-12-04: slabs only over the family and bedroom side (14') and the kitchen and foyer side (11')
        ("Upper floor slab, west +14'", UP_W, [(0, 0), (10, 0), (10, 5), (15, 5), (15, 25), (3, 25), (3, 15), (5, 15), (5, 10), (0, 10)]),
        ("Upper floor slab, east +11'", UP_E, [(25, 5), (30, 5), (30, 0), (35, 0), (35, 5), (39, 5), (39, 15), (35, 15), (35, 22.5), (25, 22.5)]),
    ],
    grid_x=[0, 3, 5, 10, 15, 18, 23, 25, 30, 35, 39], grid_y=[0, 5, 10, 15, 18, 22.5, 25],
    setbacks=dict(E=16, N=4.875, S=13, W=5), site_offset=(5, 13),
    cars=[(16, 4.5), (34, 4.5)],
    cuts=[("A", "y", 10), ("B", "x", 20)],
    checked="2026-12-04",
    based_on=[("split_level_dxf", "Pavan's DXF and his answers on the levels"), ("sketch_ground_floor_axes", "refines the axis-numbered sketch")],
    notes=[
        "Levels (above the garden): foyer, kitchen, dining 1'6\"; lounge 2'6\"; raised court 3'0\"; family room and parents' suite 4'6\". Every riser is 6\".",
        "The parents reach their bedroom by 2 + 4 = 6 steps (foyer to lounge to family). Their bedroom, toilet and wardrobe are on one level after that.",
        "Raised court: floor seating on the platform at the dining table; the table is 2'6\" from the dining floor, so 1 ft above the platform. Plain chairs on the other side.",
        "Upper floor: 11' level over the foyer and kitchen, 14' level over the family room and bedroom (9'6\" floor to floor each). The stair from 4'6\" reaches 11' in 13 risers.",
        "Windows are not in the DXF. Pavan's plan comments (2026-12-04) set: full-length glass on the south of the court and dining, "
        "a 7 ft traditional wooden folding shutter between the bedroom and the court, wooden folding doors along the whole family-room west wall, "
        "a skylight over the foyer's green pocket, and a floating steel or wood stair. The other windows are proposals.",
        "The family room's folding doors open 4'6\" above the west garden: they need a deck with a railing, or steps down. Not drawn yet.",
        "No slab over the middle (raised court, lounge, stair): it stays open between the two slabs. How it is roofed is for the upper floor design.",
        "Full-length south glass gets low sun in winter and needs a deep chajja or pergola for summer.",
        "The DXF plot is 43 ft deep; the brief says 42'10½\", so the north gap is 4'10½\" here.",
    ],
)
