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
    kind: str = "tile"   # tile | slab | vent
    overhang: float = 2.5

    def z_at(self, x, y):
        if self.axis == "x":
            t = (x - self.x0) / (self.x1 - self.x0)
        else:
            t = (y - self.y0) / (self.y1 - self.y0)
        return self.z_a + (self.z_b - self.z_a) * t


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
    for r in design.rooms:
        if not KINDS[r.kind]["enclosed"]:
            continue
        for (xa, ya, xb, yb) in ((r.x0, r.y0, r.x1, r.y0), (r.x0, r.y1, r.x1, r.y1),
                                 (r.x0, r.y0, r.x0, r.y1), (r.x1, r.y0, r.x1, r.y1)):
            out.append(dict(x0=xa, y0=ya, x1=xb, y1=yb, z0=r.z, ta=wall_top(design, r, xa, ya),
                            tb=wall_top(design, r, xb, yb), upper=r.upper))
    return out
