"""Variant: Skylight courtyard house, 30 x 22 ft, with Pavan's marked-up changes of 2026-12-03.
The larger 37 x 24 ft version is in ../skylight_court. Markup: 02_concept/sketch_ground_floor/markup_2026-12-03.png
Edit here, then run:  python 03_design/build.py
Walls are centre lines. Outer walls are 9" and stand inside the outline.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from engine.model import Design, Room, Roof, Wall, Opening, Flight, Fitting, PLOT_NS

W, D = 30, 22
SB = dict(E=22, N=5, S=5, W=8)                  # brief's setbacks, except west 8 ft instead of 10
E9, B4 = 0.75, 0.375
o = E9 / 2
TALL = 20.0                                     # double-height walls of the court (upper floor not designed yet)

DESIGN = Design(
    key="skylight_court_compact",
    title="Skylight courtyard house, compact 30 x 22",
    summary=("The family's sketch with the marked-up changes: folding shutters around the court, a green pocket instead of a wall, "
             "a floating metal stair, a terracotta jaali feature wall and a sliding glass front to the south garden."),
    width=W, depth=D,
    rooms=[
        Room("Prayer", 25, 15, 30, 22, kind="live"),
        Room("Prayer lobby", 22.5, 15, 25, 22, kind="circ"),
        Room("Green pocket", 21, 15, 22.5, 22, kind="sky", note="plants, folding door behind"),
        Room("Foyer", 21, 10.5, 30, 15, kind="circ"),
        Room("Kitchen", 21, 0, 30, 10.5, kind="live", label=(25.4, 5.6)),
        Room("Family", 10.5, 0, 21, 10.5, kind="live", label=(15.75, 5.2)),
        Room("Skylight courtyard", 14, 10.5, 21, 22, kind="sky", label=(17.5, 14.4)),
        Room("Stair", 10.5, 10.5, 14, 22, kind="circ", label=(12.4, 19.8)),
        Room("Parents' bedroom", 0, 10.5, 10.5, 22, kind="sleep", label=(3.6, 12.8)),
        Room("Lobby", 5.25, 7, 10.5, 10.5, kind="circ"),
        Room("Common bath", 5.25, 0, 10.5, 7, kind="serv"),
        Room("Wardrobe", 0, 6.5, 5.25, 10.5, kind="store"),
        Room("Parents' bath", 0, 0, 5.25, 6.5, kind="serv"),
    ],
    plan_walls=[
        Wall("South outer", o, o, W - o, o),
        Wall("North outer, bedroom", o, D - o, 10.5, D - o),
        Wall("Court feature wall", 10.5, D - o, 21, D - o, h=TALL),
        Wall("North outer, prayer", 21, D - o, W - o, D - o),
        Wall("West outer", o, o, o, D - o), Wall("East outer", W - o, o, W - o, D - o),
        Wall("Bath wing / family", 10.5, o, 10.5, 10.5),
        Wall("Bedroom / stair", 10.5, 10.5, 10.5, D - o, h=TALL),
        Wall("Bedroom / baths", o, 10.5, 10.5, 10.5),
        Wall("Family / court", 14, 10.5, 21, 10.5),
        Wall("Court / entry", 21, 10.5, 21, D - o),
        Wall("Kitchen / foyer", 24.5, 10.5, W - o, 10.5),
        Wall("Prayer / foyer", 25, 15, W - o, 15, t=B4),
        Wall("Bath wing divider", 5.25, o, 5.25, 10.5, t=B4),
        Wall("Common bath / lobby", 5.25, 7, 10.5, 7, t=B4),
        Wall("Wardrobe / parents' bath", o, 6.5, 5.25, 6.5, t=B4),
    ],
    openings=[
        Opening("Main door", "double", W - o, 12.9, "y", 3.5, swing=-1),
        Opening("Lobby opening", "open", 10.5, 8.7, "y", 2.75),
        Opening("Bedroom door", "door", 8.3, 10.5, "x", 3, swing=1),
        Opening("Common bath door", "door", 8, 7, "x", 2.5, swing=-1),
        Opening("Wardrobe door", "open", 2.9, 10.5, "x", 2.5),
        Opening("Parents' bath door", "door", 2.9, 6.5, "x", 2.5, swing=-1),
        Opening("Folding shutters, family to court", "folding", 17.3, 10.5, "x", 6.6, head=8),
        Opening("Folding shutters, court to foyer and green pocket", "folding", 21, 16, "y", 10.2, head=8),
        Opening("Sliding glass to south garden", "sliding", 15.95, o, "x", 9.75, head=8),
        Opening("Kitchen south window", "window", 25.3, o, "x", 3, sill=3.5),
        Opening("Kitchen east window 6 ft", "window", W - o, 5, "y", 6, sill=3.5),
        Opening("Prayer window", "window", W - o, 18.5, "y", 2.5, sill=3),
        Opening("Bedroom west window", "window", o, 18, "y", 5, sill=2.5),
        Opening("Bedroom north window", "window", 5, D - o, "x", 4, sill=2.5),
        Opening("Wardrobe vent", "louvre", o, 8.5, "y", 2, sill=5),
        Opening("Parents' bath vent", "louvre", 2.9, o, "x", 2, sill=5),
        Opening("Common bath vent", "louvre", 8, o, "x", 2, sill=5),
        Opening("Terracotta jaali", "jaali", 15.75, D - o, "x", 9, sill=3, head=18),
    ],
    # 9 + 9 risers of 7" = 10'6"; 8 treads of 10.5" in each flight; 3 ft wide
    flights=[
        Flight(10.875, 11.25, 13.875, 18.25, "N", 8, z0=0, floating=True),
        Flight(13.875, 18.25, 20.875, 21.25, "E", 8, z0=5.25, floating=True),
    ],
    landings=[("Stair landing", 10.875, 18.25, 13.875, 21.25, 5.25)],
    fittings=[
        Fitting("East platform", 27.25, 0.75, 29.25, 10.125),
        Fitting("South platform", 23.5, 0.75, 27.25, 2.75),
        Fitting("Breakfast counter / dining for 6", 21, 0.75, 23.5, 7.25),
        Fitting("Stove", 27.35, 3.25, 29.15, 5.75, h=2.9),
        Fitting("Sink", 23.75, 0.95, 25.75, 2.55, h=2.85),
        Fitting("Fridge", 24.75, 7.65, 27.2, 10.1, h=5.8),
        Fitting("Plants", 21.4, 15.2, 22.5, 21.25, h=1.5),
        Fitting("Double bed 5' x 6'6\"", 0.75, 15.5, 7.25, 20.5, h=1.5),
    ],
    voids=[("double height above", 10.875, 0.75, 21, 7)],
    roofs=[   # provisional until the upper floor is designed
        Roof("Provisional roof, west", 0, 0, 10.5, 22, 10.5, 10.5, kind="slab", overhang=0),
        Roof("Provisional roof, family", 10.5, 0, 21, 10.5, 10.5, 10.5, kind="slab", overhang=0),
        Roof("Skylight", 10.5, 10.5, 21, 22, 20.5, 20.5, kind="sky", overhang=0),
        Roof("Provisional roof, east", 21, 0, 30, 22, 10.5, 10.5, kind="slab", overhang=0),
    ],
    grid_x=[0, 5.25, 10.5, 14, 21, 30], grid_y=[0, 6.5, 10.5, 15, 22],
    setbacks=SB, site_offset=(SB["W"], PLOT_NS - SB["N"] - D),
    cars=[(50, 6), (50, 16)],
    cuts=[("A", "y", 8.7), ("B", "x", 17.5)],
    checked="2026-12-03",
    based_on=[("sketch_ground_floor", "the family's sketch and the marked-up changes"), ("site_and_options", "long side east-west, house on the north side")],
    notes=[
        "Marked-up changes included: folding shutters, floating metal stair, green pocket with no wall, dining counter for 6 against the south wall, "
        "sliding glass to the garden, 6 ft kitchen window with stove, sink and fridge, jaali feature wall, double height over the family room.",
        "The void stops 3'6\" short of the court line: that strip is left for an upper walkway, as in the markup. The 3D model still shows a flat roof there.",
        "The green pocket is only beside the prayer lobby. In the foyer it would block the way to the family room, so there it is just the folding shutter.",
        "Removing walls needs steel posts and beams at the court corners and over the 9'9\" sliding door. A structural engineer must size them (cyclone zone).",
        "The stair arrives over the entry side, so the court wall there stops at ceiling height. Its upper part belongs to the upper floor design.",
        "The jaali lets in rain in a cyclone: it needs shutters or glass behind it. The sliding glass needs cyclone-rated glass and a deep chajja.",
        "Stove, sink and fridge form a compact triangle of about 12 ft in total. Stools on the kitchen side of the dining counter narrow the cooking aisle (3'9\").",
        "The stove is next to a 6 ft window: use a flame guard or a side panel so the sea breeze does not blow the flame.",
        "The floor is 1'6\" above the garden: steps, a ramp and a deck are not drawn yet.",
    ],
)
