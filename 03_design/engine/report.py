"""Area schedule and rough cost."""
from .model import RATE_LOW, RATE_HIGH, EXTRAS

NOT_COUNTED = ("open", "terr")


def areas(design):
    rows = []
    for r in design.rooms:
        counted = r.kind not in NOT_COUNTED
        rows.append(dict(name=r.name, floor="upper" if r.upper else "ground", level=r.z, w=r.w, d=r.d,
                         area=r.area if counted else 0, open_area=0 if counted else r.area, kind=r.kind))
    # the stair is counted again on the upper floor (it occupies both)
    for r in design.rooms:
        if r.kind == "stair":
            rows.append(dict(name=r.name + " (upper)", floor="upper", level=10.5, w=r.w, d=r.d, area=r.area, open_area=0, kind="stair"))
    g = sum(x["area"] for x in rows if x["floor"] == "ground")
    u = sum(x["area"] for x in rows if x["floor"] == "upper")
    openA = sum(x["open_area"] for x in rows)
    return rows, dict(ground=g, upper=u, total=g + u, open=openA)


def cost(total):
    lo = total * RATE_LOW / 1e5
    hi = total * RATE_HIGH / 1e5
    ex_lo = sum(e[1] for e in EXTRAS)
    ex_hi = sum(e[2] for e in EXTRAS)
    return dict(build_lo=lo, build_hi=hi, ex_lo=ex_lo, ex_hi=ex_hi, tot_lo=lo + ex_lo, tot_hi=hi + ex_hi)
