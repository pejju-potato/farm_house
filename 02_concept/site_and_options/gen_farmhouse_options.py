"""
Farm house, Anandapuram: generates farmhouse_design_options.html
All diagrams are drawn as inline SVG from the data below, so any number
(plot, setbacks, room sizes, heights) can be changed here and re-run:

    python gen_farmhouse_options.py

No third-party libraries needed.
"""
import math, json, html, sys
from pathlib import Path

# ---------------------------------------------------------------- site data
# all project facts come from 00_brief/project.py (one place, shared with 03_design)
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "00_brief"))
from project import LAT, LON, TZ, PLOT_NS, PLOT_EW, TMAX, TMIN, RAIN, RH  # noqa: E402
from project import FOOTPRINT_NS as FOOT_NS, FOOTPRINT_EW as FOOT_EW, SETBACKS as SB  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_layouts  # noqa: E402  site layout options (section 1b)
import zoning  # noqa: E402  zoning + bubble diagrams (section 1c)

# ---------------------------------------------------------------- sun maths (NOAA approximation)
def sunpos(doy, hour):
    g = 2 * math.pi / 365 * (doy - 1 + (hour - 12) / 24)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                    - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    d = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
         + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    tst = hour * 60 + eqt + 4 * LON - 60 * TZ
    ha = math.radians(tst / 4 - 180)
    p = math.radians(LAT)
    cz = math.sin(p) * math.sin(d) + math.cos(p) * math.cos(d) * math.cos(ha)
    alt = math.degrees(math.asin(max(-1, min(1, cz))))
    az = (math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(p) - math.tan(d) * math.cos(p))) + 180) % 360
    return alt, az

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
MID_DOY = [15, 46, 74, 105, 135, 166, 196, 227, 258, 288, 319, 349]


def esc(s): return html.escape(str(s), quote=True)

# ---------------------------------------------------------------- generic SVG helpers
def svg_open(w, h, cls="dia", label=""):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}" xmlns="http://www.w3.org/2000/svg">'

def arrow_defs(idn="ar"):
    return (f'<defs><marker id="{idn}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" class="ahead"/></marker>'
            '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            '<line x1="0" y1="0" x2="0" y2="6" class="hatchl"/></pattern></defs>')

# ---------------------------------------------------------------- 1. site plan with setback check
def site_svg():
    s = 6.0; pad = 46
    W = PLOT_EW * s + pad * 2 + 70; H = PLOT_NS * s + pad * 2 + 20
    X = lambda x: pad + x * s                # x: 0 = west boundary -> east
    Y = lambda y: pad + (PLOT_NS - y) * s    # y: 0 = south boundary -> north
    o = [svg_open(W, H, label="Site plan with setbacks"), arrow_defs("ar0")]
    o.append(f'<rect x="{X(0)}" y="{Y(PLOT_NS)}" width="{PLOT_EW*s}" height="{PLOT_NS*s}" class="plot"/>')
    # buildable envelope
    bx0, bx1 = SB["W"], PLOT_EW - SB["E"]; by0, by1 = SB["S"], PLOT_NS - SB["N"]
    o.append(f'<rect x="{X(bx0)}" y="{Y(by1)}" width="{(bx1-bx0)*s}" height="{(by1-by0)*s}" class="env"/>')
    # footprint (as in sketch: 32 along N-S, 27 along E-W), placed at W & S setback lines
    o.append(f'<rect x="{X(bx0)}" y="{Y(by0+FOOT_NS)}" width="{FOOT_EW*s}" height="{FOOT_NS*s}" class="foot"/>')
    o.append(f'<text x="{X(bx0+FOOT_EW/2)}" y="{Y(by0+FOOT_NS/2)}" class="lbl c">House 27 x 32</text>')
    o.append(f'<text x="{X(bx0+FOOT_EW/2)}" y="{Y(by0+FOOT_NS/2)+14}" class="sm c">864 sq ft</text>')
    # parking (2 cars, 9 x 18 each) in front setback, north side near gate
    px = PLOT_EW - 20
    for i, py in enumerate([PLOT_NS - 2 - 9, PLOT_NS - 2 - 18 - 0.5]):
        o.append(f'<rect x="{X(px)}" y="{Y(py+9)}" width="{18*s}" height="{9*s}" class="car"/>')
        o.append(f'<text x="{X(px+9)}" y="{Y(py+4.5)+4}" class="sm c">Car {i+1}</text>')
    o.append(f'<text x="{X(PLOT_EW-11)}" y="{Y(9)}" class="sm c">front garden</text>')
    o.append(f'<text x="{X(5)}" y="{Y(PLOT_NS*0.78)}" class="sm c" transform="rotate(-90 {X(5)} {Y(PLOT_NS*0.78)})">back garden / trees</text>')
    # dimension labels
    def dim(x1, y1, x2, y2, t, dx=0, dy=0):
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" class="dim" marker-start="url(#ar0)" marker-end="url(#ar0)"/>')
        o.append(f'<text x="{(x1+x2)/2+dx}" y="{(y1+y2)/2+dy}" class="sm c">{t}</text>')
    yy = Y(by0 + FOOT_NS / 2) + 34
    dim(X(0), yy, X(bx0), yy, "W 10", 0, -5)
    dim(X(bx0 + FOOT_EW), yy, X(PLOT_EW), yy, "E 23 (22 + 1 spare)", 0, -5)
    xx = X(bx0 + FOOT_EW / 2) + 40
    dim(xx, Y(0), xx, Y(by0), "S 5", 22, 4)
    dim(xx, Y(by0 + FOOT_NS), xx, Y(PLOT_NS), "N 5′10½″ (5 + 10½″ spare)", 50, 4)
    dim(X(0), Y(0) + 34, X(PLOT_EW), Y(0) + 34, "60 ft (east - west)", 0, -5)
    o.append(f'<text x="{X(0)-14}" y="{Y(PLOT_NS/2)}" class="sm c" transform="rotate(-90 {X(0)-14} {Y(PLOT_NS/2)})">42′10½″ frontage</text>')
    # road + neighbours
    rx = X(PLOT_EW) + 8
    o.append(f'<rect x="{rx}" y="{Y(PLOT_NS)-30}" width="40" height="{PLOT_NS*s+60}" class="road"/>')
    o.append(f'<text x="{rx+20}" y="{Y(PLOT_NS/2)}" class="lbl c roadt" transform="rotate(90 {rx+20} {Y(PLOT_NS/2)})">MAIN ROAD (Gidijala road side)</text>')
    o.append(f'<text x="{X(PLOT_EW/2)}" y="{Y(PLOT_NS)-12}" class="sm c mut">neighbour plot (north)</text>')
    o.append(f'<text x="{X(PLOT_EW/2)}" y="{Y(0)+16}" class="sm c mut">neighbour plot (south)</text>')
    o.append(f'<text x="{X(0)}" y="{Y(PLOT_NS)-26}" class="sm mut">west neighbour ←</text>')
    # gate
    o.append(f'<line x1="{X(PLOT_EW)}" y1="{Y(PLOT_NS-2)}" x2="{X(PLOT_EW)}" y2="{Y(PLOT_NS-22)}" class="gate"/>')
    o.append(f'<text x="{X(PLOT_EW)-6}" y="{Y(PLOT_NS-1)+1}" class="sm" text-anchor="end">gate (NE)</text>')
    # north arrow
    nx, ny = W - 30, H - 50
    o.append(f'<g class="narrow"><line x1="{nx}" y1="{ny+18}" x2="{nx}" y2="{ny-14}" marker-end="url(#ar0)"/><text x="{nx}" y="{ny-20}" class="lbl c">N</text></g>')
    o.append("</svg>")
    return "".join(o)

# ---------------------------------------------------------------- 2. climate chart
def climate_svg():
    W, H = 640, 300; l, r, t, b = 46, 46, 20, 40
    cw = (W - l - r) / 12
    ty = lambda v: t + (40 - v) / (40 - 10) * (H - t - b)
    ry = lambda v: H - b - v / 300 * (H - t - b)
    o = [svg_open(W, H, label="Monthly temperature and rainfall")]
    for v in (15, 20, 25, 30, 35, 40):
        o.append(f'<line x1="{l}" x2="{W-r}" y1="{ty(v)}" y2="{ty(v)}" class="grid"/><text x="{l-6}" y="{ty(v)+4}" class="sm" text-anchor="end">{v}°</text>')
    for v in (100, 200, 300):
        o.append(f'<text x="{W-r+6}" y="{ry(v)+4}" class="sm">{v}</text>')
    # comfort band (naturally ventilated, with ceiling fan / breeze)
    o.append(f'<rect x="{l}" y="{ty(31)}" width="{W-l-r}" height="{ty(24)-ty(31)}" class="comfort"/>')
    o.append(f'<text x="{l+6}" y="{ty(31)+13}" class="sm comfortt">comfortable with breeze or fan (approx. 24–31 °C)</text>')
    for i in range(12):
        x = l + i * cw
        o.append(f'<rect x="{x+cw*0.22}" y="{ry(RAIN[i])}" width="{cw*0.56}" height="{H-b-ry(RAIN[i])}" class="rain"><title>{MONTHS[i]}: {RAIN[i]} mm rain</title></rect>')
        o.append(f'<text x="{x+cw/2}" y="{H-b+16}" class="sm c">{MONTHS[i]}</text>')
    def line(vals, cls):
        pts = " ".join(f"{l+i*cw+cw/2:.1f},{ty(v):.1f}" for i, v in enumerate(vals))
        o.append(f'<polyline points="{pts}" class="{cls}"/>')
        for i, v in enumerate(vals):
            o.append(f'<circle cx="{l+i*cw+cw/2:.1f}" cy="{ty(v):.1f}" r="3" class="{cls}d"><title>{MONTHS[i]}: {v} °C</title></circle>')
    line(TMAX, "tmax"); line(TMIN, "tmin")
    o.append(f'<text x="{l}" y="{H-6}" class="sm">— day max  — night min  ▮ rain (mm, right axis)</text>')
    o.append("</svg>")
    return "".join(o)

# ---------------------------------------------------------------- 3. sun path diagram (polar)
def sunpath_svg():
    R = 150; cx = cy = R + 60; W = H = 2 * cx
    P = lambda alt, az: (cx + R * (90 - alt) / 90 * math.sin(math.radians(az)),
                         cy - R * (90 - alt) / 90 * math.cos(math.radians(az)))
    o = [svg_open(W, H, label="Sun path diagram")]
    for a in (0, 30, 60):
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{R*(90-a)/90}" class="grid"/>')
        o.append(f'<text x="{cx+3}" y="{cy-R*(90-a)/90+11}" class="sm mut">{a}°</text>')
    for d, t in ((0, "N"), (90, "E"), (180, "S"), (270, "W")):
        x, y = P(-12, d); o.append(f'<text x="{x}" y="{y+4}" class="lbl c">{t}</text>')
        x2, y2 = P(0, d); o.append(f'<line x1="{cx}" y1="{cy}" x2="{x2}" y2="{y2}" class="grid"/>')
    # house footprint, to scale-ish, centred
    hs = 2.2
    o.append(f'<rect x="{cx-FOOT_EW*hs/2}" y="{cy-FOOT_NS*hs/2}" width="{FOOT_EW*hs}" height="{FOOT_NS*hs}" class="foot"/>')
    days = [(172, "21 Jun", "sp1"), (135, "May/Jul", "sp2"), (80, "21 Mar / Sep", "sp3"), (46, "Feb/Oct", "sp4"), (355, "21 Dec", "sp5")]
    for doy, name, cls in days:
        pts = []
        for m in range(4 * 60, 20 * 60, 10):
            a, z = sunpos(doy, m / 60)
            if a > 0: pts.append(P(a, z))
        o.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" class="spl {cls}"/>')
        x, y = pts[0]
        o.append(f'<text x="{x+6}" y="{y+4}" class="sm {cls}t">{name}</text>')
    for h in (7, 9, 12, 15, 17):
        pts = [P(*sunpos(doy, h)) for doy, _, _ in days if sunpos(doy, h)[0] > 0]
        o.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + '" class="hrl"/>')
        x, y = pts[-1]
        o.append(f'<text x="{x}" y="{y+14}" class="sm c mut">{h}:00</text>')
    o.append("</svg>")
    return "".join(o)

# ---------------------------------------------------------------- 4. sun-on-wall heat map
def facade_hours():
    F = {"North wall": 0, "East wall": 90, "South wall": 180, "West wall": 270}
    out = {}
    for f, n in F.items():
        row = []
        for doy in MID_DOY:
            c = 0; pm = 0
            for m in range(5 * 60, 19 * 60, 5):
                a, z = sunpos(doy, m / 60)
                if a > 3 and math.cos(math.radians(z - n)) > 0.05:
                    c += 5
            row.append(round(c / 60, 1))
        out[f] = row
    return out

def facade_svg(fh):
    W, H = 640, 200; l = 90; t = 26; cw = (W - l - 10) / 12; rh = 36
    o = [svg_open(W, H, label="Hours of direct sun on each wall")]
    for i, m in enumerate(MONTHS):
        o.append(f'<text x="{l+i*cw+cw/2}" y="{t-8}" class="sm c">{m}</text>')
    for j, (f, row) in enumerate(fh.items()):
        y = t + j * rh
        o.append(f'<text x="{l-8}" y="{y+rh/2+4}" class="sm" text-anchor="end">{f}</text>')
        for i, v in enumerate(row):
            k = min(1, v / 12)
            warm = "west" if f.startswith("West") else ""
            o.append(f'<rect x="{l+i*cw+1}" y="{y+1}" width="{cw-2}" height="{rh-2}" rx="3" class="hm {warm}" style="opacity:{0.1+0.9*k:.2f}"><title>{f}, {MONTHS[i]}: {v} h</title></rect>')
            o.append(f'<text x="{l+i*cw+cw/2}" y="{y+rh/2+4}" class="sm c hmt">{v:g}</text>')
    o.append("</svg>")
    return "".join(o)

def overhang_rows():
    """depth of overhang (ft) needed to fully shade a 7 ft tall south window at noon, and a west window at 3 pm"""
    rows = []
    for i, doy in enumerate(MID_DOY):
        a, z = sunpos(doy, 12.0)
        s_need = "sun is north, no sun on south wall" if (z < 90 or z > 270) else f"{7/math.tan(math.radians(a))*math.cos(math.radians(z-180)):.1f} ft"
        a3, z3 = sunpos(doy, 15.5)
        prof = math.degrees(math.atan(math.tan(math.radians(a3)) / max(0.05, math.cos(math.radians(z3 - 270)))))
        w_need = 7 / math.tan(math.radians(prof))
        rows.append((MONTHS[i], round(a, 0), s_need, round(prof, 0), f"{w_need:.1f} ft"))
    return rows

# ---------------------------------------------------------------- 5. concept plans
# room tuple: (x0, y0, x1, y1, label, kind)   x: 0 = west wall -> 27 east wall, y: 0 = south wall -> 32 north wall
KIND_NOTE = {"live": "Living / kitchen", "sleep": "Bedrooms", "serv": "Bath / WC / utility", "store": "Storage",
             "open": "Open to sky", "circ": "Stair / passage", "void": "Double-height void", "terr": "Terrace / roof",
             "play": "Play / meeting level"}

OPTIONS = {
"A": dict(
    name="Courtyard house (Manduva)",
    tag="Closest to your sketch",
    idea="Your sketch, tidied up. A double-height courtyard sits next to the road, and every room opens onto it, like the old Manduva Logili houses of coastal Andhra. Parents live entirely on the ground floor. A small upper level gives a convertible room, a play loft over the foyer, and a roof garden.",
    ground=[(0,0,6,4,"WC","serv"),(0,4,6,12,"Farm & garden store","store"),(6,0,16,12,"Living","live"),
            (16,0,27,12,"Kitchen + dining","live"),(0,12,7,22,"Dog-leg stair","circ"),(7,12,14,22,"Verandah (arugu)","circ"),
            (14,12,27,22,"Courtyard","open"),(0,22,5,26,"Wardrobe","serv"),(0,26,5,32,"Bath","serv"),
            (5,22,18,32,"Parents' bedroom","sleep"),(18,22,27,32,"Foyer + thinnai","circ")],
    upper=[(0,0,16,12,"Convertible room + bath","sleep"),(16,0,27,12,"Tiled roof","terr"),(0,12,7,22,"Stair","circ"),
           (7,12,14,22,"Gallery","circ"),(14,12,27,22,"Courtyard void","void"),(0,22,18,32,"Roof garden","terr"),
           (18,22,27,32,"Play loft +7'6\"","play")],
    upper_title="Upper level (+10'6\") and play loft",
    levels="Ground 0 · Play loft +7'6\" · First +10'6\" · Roof garden +12'",
    section=dict(title="Section, west to east, through the courtyard", span=(-6, 33), zmax=28, solids=[
        ("ground", [(-6,0),(33,0),(33,-1.5),(-6,-1.5)]),
        ("wall", [(0,0),(0.75,0),(0.75,24),(0,24)]),
        ("slab", [(0,1.5),(14,1.5),(14,2),(0,2)]),
        ("slab", [(0,11.5),(14,11.5),(14,12.3),(0,12.3)]),
        ("roof", [(-1.5,23),(0,24),(15.5,18.5),(15.5,17.8)]),
        ("slab", [(14,1),(27,1),(27,1.4),(14,1.4)]),
        ("wall", [(26.3,1),(27,1),(27,9),(26.3,9)]),
        ("jaali", [(26.3,2.5),(27,2.5),(27,8),(26.3,8)]),
        ("roof", [(25,9.8),(28.5,9.0),(28.5,8.6),(25,9.4)]),
        ("tree", [(20,1.4),(21,1.4),(21,13),(20,13)]),
    ], labels=[(3.5,6,"stair"),(10.5,6,"verandah"),(10.5,16,"gallery"),(20.5,15.5,"courtyard tree"),(29.5,4,"road side"),(4,20,"tile roof")],
       air=[[(31,4),(26,4),(21,6),(18,14),(17,24)],[(-5,15),(0.5,15),(6,15),(12,18)]],
       tags=[(0,"±0"),(11.5,"+10'6\""),(18.5,"eave")]),
    pros=["Very close to the sketch you drew", "Parents never need the stairs", "Simple to build with load-bearing walls and a tiled roof",
          "Courtyard pulls hot air up and out (stack effect)", "Lowest cost of the three"],
    cons=["Least 'play with levels' (one loft only)", "Courtyard right next to the road side needs a good jaali/gate for privacy",
          "Upper floor is small, so the second couple gets one convertible room"],
    score=dict(Breeze=4, Daylight=4, Play=3, Elders=5, Cost=5, Ease=4, Future=3)),
"B": dict(
    name="Split-level house",
    tag="Most playful",
    idea="The house is cut into a north half and a south half, set half a storey apart and joined by a breezeway with short flights of stairs. Every 5 to 8 steps you reach a new place: a sunken living room, a play and meeting deck, a bedroom level, a reading loft, then the roof. Parents' bedroom stays on the entry level.",
    ground=[(0,0,15,13,"Sunken living −1'6\"","live"),(15,0,27,13,"Kitchen + dining","live"),
            (0,13,6,19,"Farm store","store"),(6,13,27,19,"Breezeway + split stair","circ"),
            (0,19,5,32,"Bath + robe","serv"),(5,19,18,32,"Parents' bedroom","sleep"),
            (18,19,27,24,"WC + utility","serv"),(18,24,27,32,"Foyer","circ")],
    upper=[(0,0,15,13,"Living void (double height)","void"),(15,0,27,13,"Play & meeting deck +7'6\"","play"),
           (0,13,27,19,"Stair-court + bridge","void"),(0,19,18,32,"Convertible room + bath +10'6\"","sleep"),
           (18,19,27,32,"Kids' bunk nook +10'6\"","play")],
    upper_title="Upper levels (+7'6\" and +10'6\")",
    levels="Sunken living −1'6\" · Entry 0 · Deck +7'6\" · First +10'6\" · Reading loft +15'9\" · Roof terrace +21'",
    section=dict(title="Section, south to north, through the breezeway", span=(-6, 38), zmax=30, solids=[
        ("ground", [(-6,0),(38,0),(38,-1.5),(-6,-1.5)]),
        ("slab", [(0,-0.1),(13,-0.1),(13,0.3),(0,0.3)]),
        ("slab", [(19,1.5),(32,1.5),(32,2),(19,2)]),
        ("slab", [(6,9),(13,9),(13,9.6),(6,9.6)]),
        ("slab", [(19,12),(32,12),(32,12.6),(19,12.6)]),
        ("slab", [(6,17.25),(13,17.25),(13,17.85),(6,17.85)]),
        ("slab", [(19,22.5),(32,22.5),(32,23.1),(19,23.1)]),
        ("wall", [(0,0),(0.75,0),(0.75,25),(0,25)]),
        ("wall", [(31.25,1.5),(32,1.5),(32,26),(31.25,26)]),
        ("roof", [(-1.2,24.5),(13.5,26.5),(13.5,27.1),(-1.2,25.1)]),
        ("roof", [(13,28.5),(19.5,28.5),(19.5,29.1),(13,29.1)]),
        ("stairs", [(13,0.3),(16,5),(19,9.6),(16,12.6),(19,17.85),(16,23)]),
        ("rail", [(19,23.1),(19.2,23.1),(19.2,26),(19,26)]),
    ], labels=[(4,4,"sunken living"),(9.5,12,"play deck"),(9.5,19.5,"reading loft"),(25.5,6,"parents' bedroom"),
               (25.5,16,"convertible room"),(25.5,25,"roof terrace"),(16,27.3,"vent")],
       air=[[(-5,3),(3,4),(10,6),(15,14),(16,27.5)]],
       tags=[(0,"−1'6\""),(1.5,"0"),(9,"+7'6\""),(12,"+10'6\""),(17.25,"+15'9\""),(22.5,"+21'")]),
    pros=["Most fun: many small levels for play, meetings and quiet corners", "Breezeway runs east to west, road to back garden, a natural wind tunnel",
          "Sunken living feels big and cool", "Easy to turn the deck or bunk nook into a room later"],
    cons=["Most steps in daily life; parents use only the entry level", "More complex structure and stair work, so higher cost",
          "Sunken floor needs good waterproofing for heavy monsoon rain"],
    score=dict(Breeze=4, Daylight=4, Play=5, Elders=3, Cost=3, Ease=2, Future=4)),
"C": dict(
    name="Breeze tower + garden court",
    tag="Best for heat and air",
    idea="All the hot, west-facing parts (store, stair, baths) form a thick two-to-three storey 'heat shield' on the west. The living side toward the road stays low under a sloping tiled roof. A long garden court sits in between, and a wind tower on the roof catches the south-west and sea breezes and drops them into the house.",
    ground=[(0,0,10,8,"Farm & garden store","store"),(0,8,10,13,"Stair","circ"),(0,13,10,26,"Parents' bedroom","sleep"),
            (0,26,10,32,"Bath + wardrobe","serv"),(10,0,17,8,"WC + utility","serv"),(10,8,17,24,"Garden court + water","open"),
            (10,24,17,32,"Prayer / reading nook","circ"),(17,0,27,13,"Kitchen + dining","live"),(17,13,27,26,"Living","live"),
            (17,26,27,32,"Entrance verandah","circ")],
    upper=[(0,0,10,8,"Terrace","terr"),(0,8,10,13,"Stair","circ"),(0,13,10,32,"Convertible room + bath","sleep"),
           (10,0,17,8,"Solar roof","terr"),(10,8,17,24,"Court void","void"),(10,24,17,32,"Reading bridge","circ"),
           (17,0,27,13,"Sloping tile roof","terr"),(17,13,21,26,"Play deck +8'","play"),(21,13,27,32,"Sloping tile roof","terr")],
    upper_title="First level (+10'6\") and mezzanine",
    levels="Ground 0 · Mezzanine +8' · First +10'6\" · Tower loft +21' · Wind tower top +30'",
    section=dict(title="Section, west to east, through the garden court", span=(-6, 33), zmax=33, solids=[
        ("ground", [(-6,0),(33,0),(33,-1.5),(-6,-1.5)]),
        ("wall", [(0,0),(0.75,0),(0.75,31),(0,31)]),
        ("wall", [(9.25,1.5),(10,1.5),(10,23),(9.25,23)]),
        ("slab", [(0,1.5),(10,1.5),(10,2),(0,2)]),
        ("slab", [(0,12),(10,12),(10,12.6),(0,12.6)]),
        ("slab", [(0,22.5),(10,22.5),(10,23.1),(0,23.1)]),
        ("tower", [(2,23.1),(8,23.1),(8,31),(2,31)]),
        ("roof", [(1.5,31),(8.5,31),(8.5,31.6),(1.5,31.6)]),
        ("slab", [(10,1),(17,1),(17,1.4),(10,1.4)]),
        ("water", [(11,1),(15,1),(15,1.6),(11,1.6)]),
        ("slab", [(17,1.5),(27,1.5),(27,2),(17,2)]),
        ("slab", [(17,9.5),(21,9.5),(21,10.1),(17,10.1)]),
        ("roof", [(16.5,18),(29,10.5),(29,9.9),(16.5,17.4)]),
        ("wall", [(26.3,1.5),(27,1.5),(27,10.8),(26.3,10.8)]),
    ], labels=[(5,6,"parents' bedroom"),(5,16,"convertible room"),(5,27,"wind tower"),(13,4,"garden court"),
               (19,12.5,"play"),(22.5,5.5,"living"),(30,4,"road side")],
       air=[[(-5,30),(1,29),(5,27),(5,24),(6,14),(8,6),(14,6),(20,6)],[(13,3),(13,14),(14,24)]],
       tags=[(0,"±0"),(8,"+8'"),(10.5,"+10'6\""),(21,"+21'"),(29.5,"+30'")]),
    pros=["Coolest house: west sun blocked, wind tower plus courtyard keep air moving even when neighbours block the breeze",
          "Clear zones: quiet sleeping side (west), social side (east)", "Upper room easily splits into two bedrooms later",
          "Low east roof keeps the street face friendly and in scale"],
    cons=["Parents' bedroom is only 10 ft wide (fine for a double bed, no extra furniture)", "Wind tower needs careful cyclone detailing",
          "Moves furthest from your sketch"],
    score=dict(Breeze=5, Daylight=4, Play=4, Elders=4, Cost=3, Ease=3, Future=5)),
}

def plan_svg(rooms, title, sc=9.5, show_entry=True):
    pad = 28; W = FOOT_EW * sc + pad * 2; H = FOOT_NS * sc + pad * 2 + 6
    X = lambda x: pad + x * sc; Y = lambda y: pad + (FOOT_NS - y) * sc
    o = [svg_open(W, H, cls="dia plan", label=title), arrow_defs("arp")]
    for x0, y0, x1, y1, lab, k in rooms:
        o.append(f'<rect x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{(x1-x0)*sc:.1f}" height="{(y1-y0)*sc:.1f}" class="rm k-{k}"><title>{esc(lab)}: about {x1-x0} x {y1-y0} ft</title></rect>')
        if k in ("open", "void"):
            o.append(f'<rect x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{(x1-x0)*sc:.1f}" height="{(y1-y0)*sc:.1f}" fill="url(#hatch)" class="nohit"/>')
        cx, cy = X((x0 + x1) / 2), Y((y0 + y1) / 2)
        w = (x1 - x0) * sc
        words = lab.split(" "); lines = []; cur = ""
        maxc = max(4, int(w / 6.2))
        for wd in words:
            if len(cur + " " + wd) > maxc and cur: lines.append(cur); cur = wd
            else: cur = (cur + " " + wd).strip()
        lines.append(cur)
        for i, ln in enumerate(lines):
            o.append(f'<text x="{cx:.1f}" y="{cy - (len(lines)-1)*6 + i*12 + 3:.1f}" class="rl c">{esc(ln)}</text>')
        if (x1 - x0) * (y1 - y0) >= 50 and k not in ("terr",):
            o.append(f'<text x="{cx:.1f}" y="{cy + (len(lines))*6 + 9:.1f}" class="rd c">{x1-x0}×{y1-y0}</text>')
    o.append(f'<rect x="{X(0)}" y="{Y(FOOT_NS)}" width="{FOOT_EW*sc}" height="{FOOT_NS*sc}" class="outline"/>')
    o.append(f'<text x="{X(FOOT_EW)+14}" y="{Y(FOOT_NS/2)}" class="sm c mut" transform="rotate(90 {X(FOOT_EW)+14} {Y(FOOT_NS/2)})">EAST · road side</text>')
    o.append(f'<text x="{X(0)-12}" y="{Y(FOOT_NS/2)}" class="sm c mut" transform="rotate(-90 {X(0)-12} {Y(FOOT_NS/2)})">WEST · back garden</text>')
    o.append(f'<text x="{X(FOOT_EW/2)}" y="{Y(FOOT_NS)-10}" class="sm c mut">NORTH</text>')
    o.append(f'<text x="{X(FOOT_EW/2)}" y="{Y(0)+18}" class="sm c mut">SOUTH · breeze side</text>')
    o.append("</svg>")
    return "".join(o)

def section_svg(sec):
    x0, x1 = sec["span"]; zmax = sec["zmax"]; s = 11; pad = 34
    W = (x1 - x0) * s + pad * 2; H = (zmax + 3) * s + pad
    X = lambda x: pad + (x - x0) * s; Z = lambda z: pad / 2 + (zmax - z) * s
    o = [svg_open(W, H, cls="dia sec", label=sec["title"]), arrow_defs("ars")]
    for kind, pts in sec["solids"]:
        if kind == "stairs":
            d = "M" + " L".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in pts)
            o.append(f'<path d="{d}" class="stairs"/>')
            continue
        if kind == "tree":
            xa = (pts[0][0] + pts[1][0]) / 2
            o.append(f'<line x1="{X(xa)}" y1="{Z(pts[0][1])}" x2="{X(xa)}" y2="{Z(pts[2][1]-3)}" class="trunk"/>')
            o.append(f'<circle cx="{X(xa)}" cy="{Z(pts[2][1])}" r="{3.2*s}" class="canopy"/>')
            continue
        d = " ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in pts)
        o.append(f'<polygon points="{d}" class="s-{kind}"/>')
    for z, t in sec["tags"]:
        o.append(f'<line x1="{X(x0)}" x2="{X(x0)+16}" y1="{Z(z)}" y2="{Z(z)}" class="tagl"/><text x="{X(x0)+2}" y="{Z(z)-3}" class="sm mut">{esc(t)}</text>')
    for x, z, t in sec["labels"]:
        o.append(f'<text x="{X(x)}" y="{Z(z)}" class="rl c">{esc(t)}</text>')
    for path in sec["air"]:
        d = "M" + " ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in path)
        o.append(f'<path d="{d}" class="air" marker-end="url(#ars)"/>')
    o.append("</svg>")
    return "".join(o)

def score_svg(score):
    W = 300; rh = 20; H = rh * len(score) + 6
    o = [svg_open(W, H, cls="dia score", label="Scores")]
    for i, (k, v) in enumerate(score.items()):
        y = i * rh + 3
        o.append(f'<text x="0" y="{y+13}" class="sm">{k}</text>')
        for j in range(5):
            o.append(f'<rect x="{78+j*42}" y="{y+3}" width="38" height="12" rx="3" class="{"pip on" if j < v else "pip"}"/>')
    o.append("</svg>")
    return "".join(o)

def areas(rooms, exclude=("open", "void", "terr")):
    return sum((x1 - x0) * (y1 - y0) for x0, y0, x1, y1, _, k in rooms if k not in exclude)

# ---------------------------------------------------------------- vertical level toolkit (tiny sections)
TOOLKIT = [
 ("Sunken living", "Drop the living floor 1'6\" (3 steps). It feels taller, cooler and cosier, and the steps become seats for gatherings.",
  [("ground",[(0,0),(3,0),(3,-0.4),(0,-0.4)]),("ground",[(9,0),(12,0),(12,-0.4),(9,-0.4)]),("slab",[(3,-1.5),(9,-1.5),(9,-1.1),(3,-1.1)]),("stairs",[(3,0),(3.6,-1.1)]),("wall",[(0,0),(0.4,0),(0.4,9),(0,9)]),("wall",[(11.6,0),(12,0),(12,9),(11.6,9)]),("roof",[(-0.5,9),(12.5,9),(12.5,9.4),(-0.5,9.4)])]),
 ("Mezzanine / loft", "A half floor at about +7'6\" over a low room (store, kitchen, foyer). Kids' den, guest bunks or a meeting deck.",
  [("ground",[(0,0),(12,0),(12,-0.4),(0,-0.4)]),("slab",[(0,7.5),(6,7.5),(6,7.9),(0,7.9)]),("wall",[(0,0),(0.4,0),(0.4,14),(0,14)]),("wall",[(11.6,0),(12,0),(12,14),(11.6,14)]),("roof",[(-0.5,14),(12.5,14),(12.5,14.4),(-0.5,14.4)])]),
 ("Split level", "Two halves of the house offset by half a storey. Short flights of 6 to 8 steps link them, so no long tiring stair.",
  [("ground",[(0,0),(12,0),(12,-0.4),(0,-0.4)]),("slab",[(6,4.5),(12,4.5),(12,4.9),(6,4.9)]),("slab",[(0,9),(6,9),(6,9.4),(0,9.4)]),("stairs",[(4,0),(6,4.5),(4,9)]),("roof",[(-0.5,14),(12.5,14),(12.5,14.4),(-0.5,14.4)])]),
 ("Double-height + bridge", "A tall void over the courtyard or living, crossed by a light bridge. Pulls hot air up and connects both floors by sight and sound.",
  [("ground",[(0,0),(12,0),(12,-0.4),(0,-0.4)]),("slab",[(0,9),(3,9),(3,9.4),(0,9.4)]),("slab",[(9,9),(12,9),(12,9.4),(9,9.4)]),("rail",[(3,9.1),(9,9.1),(9,9.3),(3,9.3)]),("wall",[(0,0),(0.4,0),(0.4,15),(0,15)]),("wall",[(11.6,0),(12,0),(12,15),(11.6,15)]),("roof",[(-0.5,15),(12.5,15),(12.5,15.4),(-0.5,15.4)])]),
 ("Stepped terraces", "Roofs step down toward the road like a hillside. Each step is an outdoor room for evenings, drying grain or a kitchen garden.",
  [("ground",[(0,0),(12,0),(12,-0.4),(0,-0.4)]),("slab",[(0,13),(4,13),(4,13.4),(0,13.4)]),("slab",[(4,9),(8,9),(8,9.4),(4,9.4)]),("slab",[(8,5),(12,5),(12,5.4),(8,5.4)]),("wall",[(0,0),(0.4,0),(0.4,13),(0,13)])]),
 ("Raised thinnai / plinth", "Lift the house 1'6\" to 2' on a stone plinth with a sit-out platform at the entrance. Keeps monsoon water out and gives elders a place to sit and watch the road.",
  [("ground",[(0,0),(12,0),(12,-0.4),(0,-0.4)]),("slab",[(0,0),(12,0),(12,1.8),(0,1.8)]),("wall",[(3,1.8),(3.4,1.8),(3.4,10),(3,10)]),("roof",[(-0.5,10),(12.5,8),(12.5,8.4),(-0.5,10.4)])]),
]

PERSON = {"Sunken living": (-1.1, 6), "Mezzanine / loft": (7.9, 2.5), "Split level": (4.9, 9.5), "Double-height + bridge": (9.3, 6), "Stepped terraces": (5.4, 10), "Raised thinnai / plinth": (1.8, 1.6)}

def mini_svg(solids, pz=0.0, px=2.6):
    s = 9; W = 14 * s; H = 17 * s
    X = lambda x: s + x * s; Z = lambda z: H - 2.2 * s - z * s
    o = [svg_open(W, H, cls="dia mini", label="mini section")]
    for kind, pts in solids:
        if kind == "stairs":
            o.append('<path d="M' + " L".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in pts) + '" class="stairs"/>'); continue
        o.append('<polygon points="' + " ".join(f"{X(x):.1f},{Z(z):.1f}" for x, z in pts) + f'" class="s-{kind}"/>')
    o.append(f'<circle cx="{X(px)}" cy="{Z(pz+5.3)}" r="4" class="person"/><line x1="{X(px)}" y1="{Z(pz+4.8)}" x2="{X(px)}" y2="{Z(pz+0.2)}" class="personl"/>')
    o.append("</svg>")
    return "".join(o)

# ---------------------------------------------------------------- materials menu
MATERIALS = [
 ("Structure", [
   ("Load-bearing walls + RCC bands", "Thick walls carry the roof; lintel and roof bands tie everything for cyclone and quake safety. Ideal for G+1.", "Low", "₹", True),
   ("RCC frame + light infill", "Columns and beams carry load; walls are just infill. Flexible for big openings and future changes, but more cement and steel.", "High", "₹₹", False),
   ("Hybrid: masonry ground + timber/steel upper", "Solid ground floor, light upper floor and lofts. Easy to add or change rooms later.", "Medium", "₹₹", False)]),
 ("Walls", [
   ("CSEB (pressed earth blocks)", "Made from your own site soil with ~6–8% cement. Cool, beautiful, low carbon. Can be made on site with a hand press.", "Low", "₹", True),
   ("Rat-trap bond brick", "Country bricks laid on edge with a hollow inside. Saves ~25% bricks and mortar and insulates better.", "Low–Med", "₹", True),
   ("Khondalite / laterite stone", "Local Eastern Ghats stone. Best for plinth, garden walls and the hot west wall where mass helps.", "Low", "₹₹", False),
   ("Lime or mud plaster", "Breathes, controls humidity, no paint needed. Use lime outside (rain), mud or lime inside.", "Low", "₹", True)]),
 ("Roofs", [
   ("Clay tiles (Mangalore / country) on rafters", "The coastal Andhra look. Add a ventilated gap and insulation board below. Clip every tile for cyclones.", "Low", "₹₹", True),
   ("Filler slab", "RCC slab with clay pots or tiles in the bottom zone where concrete is not needed. ~25% less concrete, cooler ceiling.", "Medium", "₹", True),
   ("Madras terrace", "Old South Indian flat roof of brick-on-edge over timber or steel joists, lime-concrete on top. Good for usable terraces.", "Low–Med", "₹₹", False),
   ("CSEB vault or dome", "Curved roof built without shuttering. Dramatic tall spaces, very low carbon, needs a skilled team.", "Low", "₹₹", False)]),
 ("Floors", [
   ("Kadapa stone", "Andhra's own grey limestone. Cool underfoot, cheap, lasts for generations.", "Low", "₹", True),
   ("Red oxide / IPS", "Smooth polished cement floor in red, yellow or black oxide. Seamless, cool, easy for elders.", "Medium", "₹", False),
   ("Terracotta / Athangudi tiles", "Handmade tiles for verandah, courtyard and play decks.", "Low", "₹₹", False),
   ("Timber / bamboo boards", "For mezzanines, lofts and bridges. Light and warm, can be removed later.", "Low", "₹₹", False)]),
 ("Openings & shading", [
   ("Terracotta jaali", "Lets breeze through, blocks sun and eyes. Great on the south and west.", "Low", "₹", True),
   ("Louvred timber shutters", "Full-height doors with fixed or moving louvres for night ventilation with security.", "Low", "₹₹", True),
   ("Deep verandah / chajja 2'6\"–3'", "Shades the south completely from March to September (see sun table).", "Low", "₹", True),
   ("Bamboo chiks / vertical fins", "For east and west where the sun is low and an overhang does not work.", "Low", "₹", False)]),
 ("Water & energy", [
   ("Rainwater harvesting", "About 70,000 litres a year from an 864 sq ft roof: a tank for use plus a recharge pit.", "—", "₹", True),
   ("Solar PV ~3 kW + solar water heater", "Roughly 300 sq ft of south-facing roof is enough. Put it on the flat or south-sloping part.", "—", "₹₹", True),
   ("Grey-water reed bed", "Bath and kitchen water cleaned in a planted bed to water the garden.", "—", "₹", False)]),
]

# ---------------------------------------------------------------- HTML
def build():
    fh = facade_hours()
    oh = overhang_rows()
    area_txt = {}
    for k, op in OPTIONS.items():
        g = areas(op["ground"]); u = areas(op["upper"])
        area_txt[k] = (g, u, g + u)

    rainwater = round(FOOT_EW * FOOT_NS * 0.0929 * 1.1 * 0.8 * 1000 / 1000) * 1000  # m2 * m rain * runoff, litres

    cards = []
    for k, op in OPTIONS.items():
        g, u, t = area_txt[k]
        cards.append(f'''
<article class="opt" id="opt{k}">
  <header><span class="badge">Option {k}</span><h3>{esc(op["name"])}</h3><span class="tag">{esc(op["tag"])}</span></header>
  <p>{esc(op["idea"])}</p>
  <div class="plans">
    <figure>{plan_svg(op["ground"], "Ground floor")}<figcaption>Ground floor</figcaption></figure>
    <figure>{plan_svg(op["upper"], op["upper_title"])}<figcaption>{esc(op["upper_title"])}</figcaption></figure>
  </div>
  <figure class="secfig">{section_svg(op["section"])}<figcaption>{esc(op["section"]["title"])}. Blue arrows show how air moves.</figcaption></figure>
  <p class="levels"><b>Levels:</b> {esc(op["levels"])}</p>
  <p class="area"><b>Rough built area:</b> ground ≈ {g} sq ft, upper ≈ {u} sq ft, <b>total ≈ {t} sq ft</b> (open courtyards and terraces not counted)</p>
  <div class="pc"><div><h4>Good</h4><ul>{"".join(f"<li>{esc(x)}</li>" for x in op["pros"])}</ul></div>
  <div><h4>Watch out</h4><ul>{"".join(f"<li>{esc(x)}</li>" for x in op["cons"])}</ul></div></div>
  {score_svg(op["score"])}
</article>''')

    tk = "".join(f'<div class="tk">{mini_svg(sol, *PERSON.get(n, (0.0, 2.6)))}<h4>{esc(n)}</h4><p>{esc(d)}</p></div>' for n, d, sol in TOOLKIT)

    mat = []
    for grp, items in MATERIALS:
        rows = "".join(
            f'<label class="mi"><input type="checkbox" data-grp="{esc(grp)}" value="{esc(n)}" {"checked" if rec else ""}>'
            f'<span><b>{esc(n)}</b>{" <em class=rec>suggested</em>" if rec else ""}<br><small>{esc(d)}</small>'
            f'<br><small class="meta">Carbon: {esc(c)} · Cost: {esc(cost)}</small></span></label>'
            for n, d, c, cost, rec in items)
        mat.append(f'<fieldset><legend>{esc(grp)}</legend>{rows}</fieldset>')

    ohrows = "".join(f"<tr><td>{m}</td><td>{int(a)}°</td><td>{s}</td><td>{int(p)}°</td><td>{w}</td></tr>" for m, a, s, p, w in oh)

    cmp_rows = ""
    for crit in OPTIONS["A"]["score"]:
        cmp_rows += f"<tr><td>{crit}</td>" + "".join(f'<td>{"●"*OPTIONS[k]["score"][crit]}{"○"*(5-OPTIONS[k]["score"][crit])}</td>' for k in OPTIONS) + "</tr>"
    cmp_rows += "<tr><td>Total area</td>" + "".join(f"<td>≈ {area_txt[k][2]} sq ft</td>" for k in OPTIONS) + "</tr>"

    lay_cards, lay_rows = site_layouts.section_html(svg_open, arrow_defs, fh, esc)
    zon_cards, zon_rows = zoning.section_html(svg_open, esc)
    tpl = Path(__file__).with_name("farmhouse_template.html").read_text(encoding="utf-8")
    out = (tpl.replace("{{SITE}}", site_svg()).replace("{{CLIMATE}}", climate_svg()).replace("{{SUNPATH}}", sunpath_svg())
              .replace("{{FACADE}}", facade_svg(fh)).replace("{{OHROWS}}", ohrows).replace("{{CARDS}}", "".join(cards))
              .replace("{{TOOLKIT}}", tk).replace("{{MATERIALS}}", "".join(mat)).replace("{{CMP}}", cmp_rows)
              .replace("{{LAYOUTS}}", lay_cards).replace("{{LAYOUT_ROWS}}", lay_rows)
              .replace("{{ZONING}}", zon_cards).replace("{{ZONING_ROWS}}", zon_rows)
              .replace("{{RAINWATER}}", f"{rainwater:,}").replace("{{LAT}}", str(LAT)).replace("{{LON}}", str(LON)))
    Path(__file__).with_name("farmhouse_design_options.html").write_text(out, encoding="utf-8")
    print("written farmhouse_design_options.html", len(out) // 1024, "KB")

if __name__ == "__main__":
    build()
