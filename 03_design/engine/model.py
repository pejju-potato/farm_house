"""
Farm house design model: the single source of truth.

Everything is in feet. Plan axes: x runs west -> east from the house's west wall,
y runs south -> north from the house's south wall. z is height above the finished
ground-floor level (FFL 0), which itself sits on a plinth PLINTH ft above the garden.

Design variants live in ../variants/<name>/model.py and use these classes.
Run ../build.py to regenerate every drawing.
"""
from dataclasses import dataclass, field

PLINTH = 1.5          # raised plinth / thinnai height above garden level
SLAB = 0.5            # floor / roof slab thickness used in drawings
WALL = 0.75           # wall thickness used in drawings (9" CSEB / rat-trap)

# room kinds -> drawing style; "enclosed" kinds get full-height walls
KINDS = {
    "live":  dict(name="Living / kitchen", enclosed=True),
    "sleep": dict(name="Bedroom", enclosed=True),
    "serv":  dict(name="Bath / WC", enclosed=True),
    "store": dict(name="Store", enclosed=True),
    "stair": dict(name="Stair", enclosed=True),
    "circ":  dict(name="Passage / foyer", enclosed=True),
    "veran": dict(name="Verandah / gallery (open side)", enclosed=False),
    "play":  dict(name="Play / meeting level", enclosed=False),
    "open":  dict(name="Open to sky", enclosed=False),
    "terr":  dict(name="Terrace", enclosed=False),
    "sky":   dict(name="Courtyard under a skylight", enclosed=False),   # roofed, so it counts as built-up
}


@dataclass
class Room:
    name: str
    x0: float
    y0: float
    x1: float
    y1: float
    z: float = 0.0       # floor level
    h: float = 10.0      # clear height (to ceiling / roof underside)
    kind: str = "live"
    note: str = ""
    label: tuple = None  # where to write the name in a measured plan, if not the middle

    @property
    def w(self): return self.x1 - self.x0
    @property
    def d(self): return self.y1 - self.y0
    @property
    def area(self): return self.w * self.d
    @property
    def upper(self): return self.z >= 5


@dataclass
class Roof:
    """A flat or single-slope roof plane. z goes linearly from z_a at the
    'a' edge (x0 for axis 'x', y0 for axis 'y') to z_b at the far edge."""
    name: str
    x0: float
    y0: float
    x1: float
    y1: float
    z_a: float
    z_b: float
    axis: str = "y"
    kind: str = "tile"   # tile | slab | vent | sky (skylight)
    overhang: float = 2.5

    def z_at(self, x, y):
        if self.axis == "x":
            t = (x - self.x0) / (self.x1 - self.x0)
        else:
            t = (y - self.y0) / (self.y1 - self.y0)
        return self.z_a + (self.z_b - self.z_a) * t


@dataclass
class Wall:
    """Centre line of a wall; runs west-east or south-north."""
    name: str
    x0: float
    y0: float
    x1: float
    y1: float
    t: float = 0.75
    h: float = 10.0      # top, from ground floor level
    z0: float = 0.0      # base, from ground floor level (raised rooms)


@dataclass
class Opening:
    """Door, window or gap: centre point on a wall that runs along `axis`."""
    name: str
    kind: str            # door | double | window | louvre | open | folding | sliding | jaali | glass (fixed, full length) | shutter (wooden folding)
    x: float
    y: float
    axis: str            # 'x' west-east wall, 'y' south-north wall
    w: float
    sill: float = 0.0
    head: float = 7.0
    swing: int = 1       # +1 opens to north / east, -1 to south / west


@dataclass
class Flight:
    """One straight stair flight, going up towards dir (N E S W). z0 = level at its foot."""
    x0: float
    y0: float
    x1: float
    y1: float
    dir: str
    treads: int
    z0: float = 0.0
    riser: float = 7 / 12
    floating: bool = False   # open metal stair, nothing under the treads
    steps: bool = False      # a few solid steps between floor levels (not the main stair)


@dataclass
class Fitting:
    name: str
    x0: float
    y0: float
    x1: float
    y1: float
    h: float = 2.75
    z0: float = 0.0


@dataclass
class Design:
    key: str
    title: str
    summary: str
    width: float          # E-W
    depth: float          # N-S
    rooms: list
    roofs: list
    site_offset: tuple = (10, 5)   # house SW corner from plot SW corner (W setback, S setback)
    based_on: list = field(default_factory=list)   # concept studies this idea comes from: [(folder in 02_concept, what was taken)]
    checked: str = ""   # date (YYYY-MM-DD) this variant was last checked against its concepts and 00_brief
    notes: list = field(default_factory=list)
    setbacks: dict = None       # only if this variant assumes different setbacks from 00_brief (shown as a warning)
    cars: list = None           # parked cars in the 3D model, centre points in plot feet
    cuts: list = None           # section lines [(label, 'x'|'y', position)]
    # measured plan (optional): see engine/detail.py
    plan_walls: list = field(default_factory=list)
    openings: list = field(default_factory=list)
    flights: list = field(default_factory=list)
    fittings: list = field(default_factory=list)
    outline: list = None                           # outer face as [(x, y), ...] if the house is not a plain rectangle
    ffl_abs: float = None                          # if set, plans show absolute levels (ground floor level above the garden)
    platforms: list = field(default_factory=list)  # raised floor areas [(name, x0, y0, x1, y1, z)]
    levels: list = field(default_factory=list)     # extra Revit levels [(name, z)]
    upper_walls: list = field(default_factory=list)      # first floor, parapets and shaft walls (Wall with z0 / h)
    upper_openings: list = field(default_factory=list)   # openings in upper_walls
    upper_outline: list = None                           # first floor outer face, for window directions
    gables: list = field(default_factory=list)          # jaali gable triangles [(name, axis, at, a, b, z_eave, z_ridge)]: wall line at x/y = at, from a to b
    spirals: list = field(default_factory=list)          # spiral stairs [(name, cx, cy, radius, z0, z1, risers)]
    revit_file: str = None                               # Revit file the upper script works on (name without .rvt)
    revit_remove: list = field(default_factory=list)     # Revit elements (by Comments) the upper script replaces
    slabs: list = field(default_factory=list)      # upper floor slabs [(name, z, [(x, y), ...])]: their top is at z
    upper_z: float = 10.5                          # upper floor level (floor to floor)
    voids: list = field(default_factory=list)      # double-height zones above the ground floor: [(name, x0, y0, x1, y1)]
    landings: list = field(default_factory=list)   # thin stair landings: [(name, x0, y0, x1, y1, z)]
    grid_x: list = field(default_factory=list)
    grid_y: list = field(default_factory=list)


# project facts (plot, climate, costs) live in 00_brief/project.py
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[2] / "00_brief"))
from project import (PLOT_EW, PLOT_NS, LAT, LON, SETBACKS, RATE_LOW, RATE_HIGH, EXTRAS,  # noqa: E402,F401
                     BUDGET_LAKH, TARGET_AREA_SQFT)

def roof_z(design, x, y):
    """Highest roof underside above plan point (x, y), or None."""
    zs = [f.z_at(x, y) for f in design.roofs
          if f.x0 <= x <= f.x1 and f.y0 <= y <= f.y1 and (f.kind != "slab" or f.z_a > 12)]
    return max(zs) if zs else None


def is_topmost(design, r):
    """True if no enclosed room sits above this one (so its walls rise to the roof)."""
    for o in design.rooms:
        if o is r or o.z <= r.z or not KINDS[o.kind]["enclosed"]:
            continue
        ox = min(r.x1, o.x1) - max(r.x0, o.x0)
        oy = min(r.y1, o.y1) - max(r.y0, o.y0)
        if ox > 0 and oy > 0 and ox * oy > 0.5 * r.area:
            return False
    return True


def wall_top(design, r, x, y):
    top = r.z + r.h
    if KINDS[r.kind]["enclosed"] and is_topmost(design, r):
        z = roof_z(design, x, y)
        if z is not None and z > top - 3:
            top = z
    return top


def walls(design):
    """Wall segments of enclosed rooms with sloped tops: (x0,y0,x1,y1,z0,top0,top1,upper)."""
    out = []
    if design.plan_walls:
        from .detail import pieces, EPS
        for x0, y0, x1, y1, z0, z1 in pieces(design) + (pieces(design, upper=True) if design.upper_walls else []):
            ew = (x1 - x0) >= (y1 - y0)
            m, t = ((y0 + y1) / 2, y1 - y0) if ew else ((x0 + x1) / 2, x1 - x0)
            a = dict(x0=x0, y0=m, x1=x1, y1=m) if ew else dict(x0=m, y0=y0, x1=m, y1=y1)
            out.append(dict(a, z0=z0, ta=z1, tb=z1, t=t, upper=False))
    for r in design.rooms:
        if not KINDS[r.kind]["enclosed"] or (design.plan_walls and not r.upper):
            continue
        for (xa, ya, xb, yb) in ((r.x0, r.y0, r.x1, r.y0), (r.x0, r.y1, r.x1, r.y1),
                                 (r.x0, r.y0, r.x0, r.y1), (r.x1, r.y0, r.x1, r.y1)):
            out.append(dict(x0=xa, y0=ya, x1=xb, y1=yb, z0=r.z, ta=wall_top(design, r, xa, ya),
                            tb=wall_top(design, r, xb, yb), upper=r.upper))
    return out
