"""
Site layout options: where the house sits on the plot and which way it runs.

Each layout is one dict in LAYOUTS. Change a number, or add a layout, and re-run
    python gen_farmhouse_options.py
The diagrams, the comparison table and the checks are all computed from this list,
so the page can never show a number that disagrees with the drawing.

When Pavan picks a layout, its setbacks and footprint are copied into
00_brief/project.py (the single source of facts) and the design variants follow.
"""
import math
from project import PLOT_EW, PLOT_NS

WALL_H = 10           # ft, ground storey, used only to compare wall areas
CAR = (16, 9)         # ft, one parked car (long, wide)

LAYOUTS = [
    dict(key="L0", name="As sketched (dropped, kept for reference)",
         setbacks=dict(E=22, W=10, N=5, S=5), ew=27, ns=32, sit="south",
         idea="Your first sketch. The 32 ft side runs along the road, so the long walls face east and west."),
    dict(key="L1", name="East-west bar, same front garden",
         setbacks=dict(E=22, W=5, N=3.25, S=5), ew=33, ns=24, sit="north",
         idea="Turn the house so its long walls face north and south. Trim the west and north setbacks and push the house north, leaving a deep south garden for the breeze."),
    dict(key="L2", name="Longer east-west bar, smaller front",
         setbacks=dict(E=18, W=5, N=3.25, S=5), ew=37, ns=24, sit="north",
         idea="Same idea, but the front strip shrinks to 18 ft (still enough to park two cars nose-in), so the house gets 4 ft longer."),
]


def place(L):
    """house rectangle (x0, y0, x1, y1) in plot feet: x west->east, y south->north"""
    sb = L["setbacks"]
    x0 = sb["W"]
    if L["sit"] == "north":
        y1 = PLOT_NS - sb["N"]; y0 = y1 - L["ns"]
    else:
        y0 = sb["S"]; y1 = y0 + L["ns"]
    return x0, y0, x0 + L["ew"], y1


def check(L):
    sb = L["setbacks"]
    x0, y0, x1, y1 = place(L)
    probs = []
    if x1 > PLOT_EW - sb["E"] + 1e-6:
        probs.append(f"too long east-west by {x1 - (PLOT_EW - sb['E']):.1f} ft")
    if y0 < sb["S"] - 1e-6 or y1 > PLOT_NS - sb["N"] + 1e-6:
        probs.append("does not fit north-south")
    return probs


def metrics(L, fh):
    """fh = hours of sun per day on each wall, per month (from facade_hours)"""
    yr = {k.split()[0][0]: sum(v) * 30.4 for k, v in fh.items()}     # N, E, S, W -> hours a year
    x0, y0, x1, y1 = place(L)
    ew, ns = L["ew"], L["ns"]
    sun = {d: (ns if d in "EW" else ew) * WALL_H * yr[d] for d in "NESW"}   # sq ft x sun hours
    sb = L["setbacks"]
    front = sb["E"]
    cars = 2 if front >= CAR[0] + 2 and PLOT_NS >= 2 * CAR[1] + 4 else (1 if front >= CAR[0] else 0)
    return dict(area=ew * ns, west_len=ns, ns_len=ew, west_sun=sun["W"], ew_sun=sun["E"] + sun["W"],
                breeze=ns, south_yard=y0, north_gap=PLOT_NS - y1, front=front, cars=cars,
                open_area=PLOT_EW * PLOT_NS - ew * ns, cover=ew * ns / (PLOT_EW * PLOT_NS))


def ft(v):
    """3.25 -> 3'3" ; 24 -> 24'"""
    f = int(v); i = round((v - f) * 12)
    return f"{f}′" if i == 0 else f"{f}′{i}″"


def layout_svg(L, svg_open, arrow_defs):
    s = 4.6; pad = 30; rw = 26
    W = PLOT_EW * s + pad * 2 + rw; H = PLOT_NS * s + pad * 2 + 6
    X = lambda x: pad + x * s
    Y = lambda y: pad + (PLOT_NS - y) * s
    sb = L["setbacks"]; x0, y0, x1, y1 = place(L)
    aid = "ar" + L["key"]
    o = [svg_open(W, H, label=L["name"]), arrow_defs(aid)]
    o.append(f'<rect x="{X(0)}" y="{Y(PLOT_NS)}" width="{PLOT_EW*s}" height="{PLOT_NS*s}" class="plot"/>')
    ex0, ex1, ey0, ey1 = sb["W"], PLOT_EW - sb["E"], sb["S"], PLOT_NS - sb["N"]
    o.append(f'<rect x="{X(ex0)}" y="{Y(ey1)}" width="{(ex1-ex0)*s}" height="{(ey1-ey0)*s}" class="env"/>')
    # breeze from the south / south-east, crossing the short depth of the house
    for bx in (x0 + (x1 - x0) * f for f in (0.2, 0.5, 0.8)):
        o.append(f'<line x1="{X(bx-3)}" y1="{Y(-1)+18}" x2="{X(bx+1)}" y2="{Y(PLOT_NS)-4}" class="lbreeze" marker-end="url(#{aid})"/>')
    o.append(f'<rect x="{X(x0)}" y="{Y(y1)}" width="{(x1-x0)*s}" height="{(y1-y0)*s}" class="foot"/>')
    # walls coloured by how much sun they take: west worst, east next
    o.append(f'<line x1="{X(x0)}" y1="{Y(y0)}" x2="{X(x0)}" y2="{Y(y1)}" class="lwW"><title>West wall {ft(y1-y0)}</title></line>')
    o.append(f'<line x1="{X(x1)}" y1="{Y(y0)}" x2="{X(x1)}" y2="{Y(y1)}" class="lwE"><title>East wall {ft(y1-y0)}</title></line>')
    o.append(f'<text x="{X((x0+x1)/2)}" y="{Y((y0+y1)/2)}" class="lbl c">{ft(x1-x0)} × {ft(y1-y0)}</text>')
    o.append(f'<text x="{X((x0+x1)/2)}" y="{Y((y0+y1)/2)+14}" class="sm c">{(x1-x0)*(y1-y0):,.0f} sq ft</text>')
    # cars in the front strip, nose-in from the road
    cx = PLOT_EW - 1 - 16
    for i in range(2):
        cy = PLOT_NS - 2 - (i + 1) * 9.5
        if sb["E"] >= 17:
            o.append(f'<rect x="{X(cx)}" y="{Y(cy+9)}" width="{16*s}" height="{9*s}" rx="3" class="car"/>')
    # setback labels
    o.append(f'<text x="{X(sb["W"]/2)}" y="{Y((y0+y1)/2)+4}" class="sm c">{ft(sb["W"])}</text>')
    o.append(f'<text x="{X(PLOT_EW - sb["E"]/2)}" y="{Y(8)}" class="sm c">front {ft(sb["E"])}</text>')
    o.append(f'<text x="{X((x0+x1)/2)}" y="{Y(PLOT_NS - (PLOT_NS-y1)/2)+4}" class="sm c">{ft(PLOT_NS-y1)}</text>')
    o.append(f'<text x="{X((x0+x1)/2)}" y="{Y(y0/2)+4}" class="sm c">{ft(y0)} garden</text>' if y0 > 8
             else f'<text x="{X((x0+x1)/2)}" y="{Y(y0/2)+4}" class="sm c">{ft(y0)}</text>')
    # road, labels
    o.append(f'<rect x="{X(PLOT_EW)+4}" y="{Y(PLOT_NS)-10}" width="{rw-6}" height="{PLOT_NS*s+20}" class="road"/>')
    o.append(f'<text x="{X(PLOT_EW)+4+(rw-6)/2}" y="{Y(PLOT_NS/2)}" class="sm c" transform="rotate(90 {X(PLOT_EW)+4+(rw-6)/2} {Y(PLOT_NS/2)})">ROAD</text>')
    o.append(f'<text x="{X(PLOT_EW/2)}" y="{Y(PLOT_NS)-10}" class="sm c mut">N neighbour (other half of plot 28)</text>')
    o.append(f'<text x="{X(0)}" y="{Y(0)+22}" class="sm lbreezet">↑ summer breeze from S / SE</text>')
    o.append("</svg>")
    return "".join(o)


def section_html(svg_open, arrow_defs, fh, esc):
    ms = {L["key"]: metrics(L, fh) for L in LAYOUTS}
    base = ms[LAYOUTS[0]["key"]]
    cards = []
    for L in LAYOUTS:
        m = ms[L["key"]]; probs = check(L)
        fit = ('<div class="flag ok">Fits the setbacks shown.</div>' if not probs
               else '<div class="flag">' + "; ".join(probs) + '</div>')
        cards.append(f'<div class="card"><h3>{L["key"]} · {esc(L["name"])}</h3>'
                     f'<figure>{layout_svg(L, svg_open, arrow_defs)}</figure>'
                     f'<p style="font-size:14px">{esc(L["idea"])}</p>{fit}</div>')

    def pct(v, b):
        return "same" if abs(v - b) < 1e-6 else f"{(v/b-1)*100:+.0f}%"
    rows = [
        ("Ground floor footprint", lambda m: f'{m["area"]:,.0f} sq ft', None),
        ("West wall length (the hottest wall)", lambda m: ft(m["west_len"]), None),
        ("Afternoon sun on the west wall, per year", lambda m: pct(m["west_sun"], base["west_sun"]), "lower is cooler"),
        ("Sun on east + west walls together", lambda m: pct(m["ew_sun"], base["ew_sun"]), "lower is cooler"),
        ("North + south wall length (easy to shade with a chajja)", lambda m: ft(2 * m["ns_len"]), None),
        ("Breeze path through the house (south to north)", lambda m: ft(m["breeze"]), "shorter flushes better"),
        ("Open south garden (breeze comes in here)", lambda m: ft(m["south_yard"]), None),
        ("Gap to the north neighbour", lambda m: ft(m["north_gap"]), None),
        ("Front strip on the road side", lambda m: f'{ft(m["front"])}, {m["cars"]} cars', None),
        ("Ground coverage", lambda m: f'{m["cover"]*100:.0f}%', None),
    ]
    head = "".join(f'<th>{L["key"]}</th>' for L in LAYOUTS)
    body = "".join(f'<tr><td>{esc(t)}{f"<br><span class=mut style=font-size:12px>{h}</span>" if h else ""}</td>'
                   + "".join(f'<td>{f(ms[L["key"]])}</td>' for L in LAYOUTS) + "</tr>" for t, f, h in rows)
    return "".join(cards), f'<tr><th></th>{head}</tr>{body}'
