"""Variant: Hybrid courtyard house (main proposal)
Edit rooms/roofs here, then run:  python 03_design/build.py
To start a new variant, copy this folder, rename it, and change key/title.
"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from engine.model import Design, Room, Roof

DESIGN = Design(
    key="hybrid",
    title="Hybrid courtyard house (main proposal)",
    summary=("Option A's courtyard plan, with Option B's sunken living and play deck, "
             "and Option C's west buffer and stair-tower roof vent."),
    width=27, depth=32,
    rooms=[
        # west buffer band (store, stair, baths soak up afternoon sun)
        Room("WC + outdoor wash", 0, 0, 7, 5, kind="serv"),
        Room("Farm & garden store", 0, 5, 7, 13, kind="store", note="door to the side garden"),
        Room("Dog-leg stair", 0, 13, 7, 23, h=23.5, kind="stair", note="stair tower = roof vent"),
        Room("Wardrobe", 0, 23, 7, 26, kind="serv"),
        Room("Parents' bath", 0, 26, 7, 32, kind="serv"),
        # parents' wing + entry
        Room("Parents' bedroom", 7, 21, 18, 32, kind="sleep"),
        Room("Foyer", 18, 21, 27, 32, kind="circ", note="opens to thinnai and parking"),
        # heart
        Room("Verandah (arugu)", 7, 11, 14, 21, kind="veran"),
        Room("Courtyard", 14, 11, 27, 21, h=0, kind="open", note="tree + rain chain"),
        Room("Sunken living", 7, 0, 17, 11, z=-1.5, h=19.0, kind="live", note="3 steps down, double height"),
        Room("Kitchen + dining", 17, 0, 27, 11, kind="live"),
        # upper levels
        Room("Play / meeting deck", 7, 0, 17, 5, z=7.5, h=9.0, kind="play", note="5 steps down from gallery"),
        Room("Upper bath", 0, 0, 7, 7, z=10.5, h=9.0, kind="serv"),
        Room("Upper passage", 0, 7, 7, 13, z=10.5, h=9.0, kind="circ"),
        Room("Gallery / bridge", 7, 11, 17, 21, z=10.5, h=9.0, kind="veran"),
        Room("Convertible room", 17, 0, 27, 11, z=10.5, h=9.0, kind="sleep", note="family room now, bedroom later"),
        Room("Roof terrace", 7, 21, 18, 32, z=10.5, h=0, kind="terr", note="pergola + kitchen garden"),
        Room("Kids' bunk loft", 18, 21, 27, 32, z=10.5, h=8.0, kind="play"),
    ],
    roofs=[
        Roof("Main tile roof (slopes into courtyard)", 7, 0, 27, 11, 23.0, 19.5, axis="y"),
        Roof("Gallery tile roof", 7, 11, 17, 21, 21.0, 19.5, axis="x"),
        Roof("Loft tile roof", 18, 21, 27, 32, 18.5, 21.0, axis="y"),
        Roof("West band roof (solar)", 0, 0, 7, 13, 19.5, 19.5, kind="slab", overhang=1.5),
        Roof("Stair tower + vent", 0, 13, 7, 23, 24.0, 24.0, kind="vent", overhang=1.0),
        Roof("Bath roof (green)", 0, 23, 7, 32, 10.5, 10.5, kind="slab", overhang=1.0),
    ],
    checked="2026-11-29",
    based_on=[("site_and_options", "Options A + B + C combined (your v0.1 choice)")],
    notes=[
        "Parents' route (foyer, bedroom, bath, verandah, kitchen) is all on one level, 3 steps down to living.",
        "Play deck is a split level: 5 steps down from the gallery, overlooking the sunken living.",
        "Stair tower rises above neighbours' roofs; louvres facing south-west pull hot air out (stack effect).",
        "West band (WC, store, stair, baths) shields the living spaces from afternoon sun.",
    ],
)

