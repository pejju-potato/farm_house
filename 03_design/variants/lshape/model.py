"""Variant: L-shape variant
Edit rooms/roofs here, then run:  python 03_design/build.py
To start a new variant, copy this folder, rename it, and change key/title.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from engine.model import Design, Room, Roof

DESIGN = Design(
    key="lshape",
    title="L-shape variant (for comparison)",
    summary=("Same rooms wrapped in an L around a large south-east garden court, "
             "open to the sea breeze and morning sun. Uses the 1 ft spare: 28 x 33."),
    width=28, depth=33,
    rooms=[
        Room("WC + outdoor wash", 0, 0, 7, 5, kind="serv"),
        Room("Farm & garden store", 0, 5, 7, 13, kind="store"),
        Room("Dog-leg stair", 0, 13, 7, 23, h=23.5, kind="stair"),
        Room("Wardrobe", 0, 23, 7, 26, kind="serv"),
        Room("Parents' bath", 0, 26, 7, 33, kind="serv"),
        Room("Sunken living", 7, 0, 17, 12, z=-1.5, h=19.0, kind="live"),
        Room("Kitchen + dining", 7, 12, 17, 21, kind="live"),
        Room("Parents' bedroom", 7, 21, 17, 33, kind="sleep"),
        Room("Verandah (arugu)", 17, 21, 21, 33, kind="veran"),
        Room("Foyer", 21, 21, 28, 33, kind="circ"),
        Room("Garden court", 17, 0, 28, 21, h=0, kind="open", note="open to south and east"),
        Room("Play / meeting deck", 7, 0, 17, 5, z=7.5, h=9.0, kind="play"),
        Room("Upper bath", 0, 0, 7, 7, z=10.5, h=9.0, kind="serv"),
        Room("Upper passage", 0, 7, 7, 13, z=10.5, h=9.0, kind="circ"),
        Room("Convertible room", 7, 12, 17, 21, z=10.5, h=9.0, kind="sleep"),
        Room("Roof terrace", 7, 21, 17, 33, z=10.5, h=0, kind="terr"),
        Room("Kids' bunk loft", 17, 21, 28, 33, z=10.5, h=8.0, kind="play"),
    ],
    roofs=[
        Roof("Main tile roof (slopes to garden court)", 7, 0, 17, 21, 22.0, 19.5, axis="x"),
        Roof("Loft tile roof", 17, 21, 28, 33, 18.5, 21.0, axis="y"),
        Roof("West band roof (solar)", 0, 0, 7, 13, 19.5, 19.5, kind="slab", overhang=1.5),
        Roof("Stair tower + vent", 0, 13, 7, 23, 24.0, 24.0, kind="vent", overhang=1.0),
        Roof("Bath roof (green)", 0, 23, 7, 33, 10.5, 10.5, kind="slab", overhang=1.0),
    ],
    checked="2026-11-29",
    based_on=[("site_and_options", "Option A courtyard, opened into an L for more breeze")],
    notes=[
        "Big garden court (11 x 21) catches S/SE breeze and winter sun, more garden feel.",
        "Less privacy from the road; the court needs a jaali wall and planting on the east.",
        "Kitchen moves to the centre (not south-east), parents' bedroom narrows to 10 ft.",
    ],
)

