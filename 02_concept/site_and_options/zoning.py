"""
Zoning and bubble diagrams for the east-west layouts (section 1c of the concept page).

SPACES  : every room with a target size, floor, kind (colour) and a rough position
          in the footprint (fx 0 = west .. 1 = east, fy 0 = south .. 1 = north).
LINKS   : which spaces must sit next to each other (2 = must touch, 1 = near).
ZONES   : the bands the footprint is split into.
Change any of these and re-run gen_farmhouse_options.py; diagrams and the area check
for every layout in site_layouts.LAYOUTS follow automatically.
"""
import math
from site_layouts import LAYOUTS, place

CIRCULATION = 0.10       # extra share for passages and walls inside the house

#        key        name                         sq ft floor  kind    fx    fy
SPACES = [
    ("foyer",   "Foyer / thinnai",              50, "G", "circ",  0.94, 0.72),
    ("living",  "Sunken living",               180, "G", "live",  0.48, 0.30),
    ("dining",  "Dining",                       80, "G", "live",  0.70, 0.30),
    ("kitchen", "Kitchen",                     100, "G", "live",  0.89, 0.28),
    ("utility", "Utility / wash",               30, "G", "serv",  0.74, 0.84),
    ("court",   "Courtyard / light well",       60, "G", "open",  0.50, 0.78),
    ("pbed",    "Parents' bedroom",            140, "G", "sleep", 0.24, 0.32),
    ("pbath",   "Parents' bath",                45, "G", "serv",  0.24, 0.84),
    ("ward",    "Wardrobe",                     25, "G", "store", 0.06, 0.55),
    ("wc",      "Common WC",                    25, "G", "serv",  0.80, 0.93),
    ("store",   "Farm store 6×8",               48, "G", "store", 0.06, 0.20),
    ("stair",   "Stair",                        60, "G", "circ",  0.06, 0.86),
    ("ustair",  "Stair",                        60, "U", "circ",  0.06, 0.80),
    ("pass",    "Gallery over living",          40, "U", "circ",  0.50, 0.84),
    ("family",  "Family room (convertible)",   140, "U", "sleep", 0.31, 0.78),
    ("ubath",   "Bath",                         40, "U", "serv",  0.16, 0.86),
    ("play",    "Play deck / bunk loft",       100, "U", "play",  0.68, 0.78),
    ("terr",    "Terrace on the lower roof",    90, "U", "open",  0.62, 0.28),
]
LINKS = [
    ("foyer", "living", 2), ("foyer", "kitchen", 1), ("foyer", "wc", 2), ("living", "dining", 2),
    ("dining", "kitchen", 2), ("kitchen", "utility", 2), ("living", "court", 2), ("pbed", "living", 1),
    ("pbed", "pbath", 2), ("pbed", "ward", 2), ("stair", "living", 1), ("stair", "pbed", 1), ("store", "pbed", 1),
    ("ustair", "pass", 2), ("pass", "family", 2), ("family", "ubath", 2), ("pass", "play", 2), ("play", "terr", 2),
]
#        name                       fx0   fy0   fx1   fy1   kind
ZONES = [
    ("West buffer: store, wardrobe, stair", 0.00, 0.00, 0.12, 1.00, "store"),
    ("North service band (high windows)",   0.12, 0.68, 1.00, 1.00, "serv"),
    ("Parents' zone",                       0.12, 0.00, 0.37, 0.68, "sleep"),
    ("Living + court (heart)",              0.37, 0.00, 0.62, 0.68, "live"),
    ("Kitchen + dining",                    0.62, 0.00, 0.80, 0.68, "live"),
    ("Entry (road side)",                   0.80, 0.00, 1.00, 0.68, "circ"),
]
KCOL = {k: f"var(--k-{k})" for k in ("live", "sleep", "serv", "store", "circ", "open", "play", "terr")}


def totals():
    g = sum(a for _, _, a, f, k, *_ in SPACES if f == "G" and k != "open")
    u = sum(a for _, _, a, f, k, *_ in SPACES if f == "U" and k != "open")
    return g, round(g * (1 + CIRCULATION)), u, round(u * (1 + CIRCULATION))


def _frame(L, svg_open, s, title):
    x0, y0, x1, y1 = place(L)
    ew, ns = x1 - x0, y1 - y0
    pad = 34
    W, H = ew * s + pad * 2, ns * s + pad * 2 + 6
    X = lambda fx: pad + fx * ew * s
    Y = lambda fy: pad + (1 - fy) * ns * s
    o = [svg_open(W, H, label=title)]
    o.append(f'<rect x="{X(0)}" y="{Y(1)}" width="{ew*s}" height="{ns*s}" fill="none" stroke="var(--ink)" stroke-width="1.5"/>')
    # context: road east, breeze south, west sun
    o.append(f'<text x="{X(1)+6}" y="{Y(0.5)}" class="sm" transform="rotate(90 {X(1)+6} {Y(0.5)})" text-anchor="middle">road / entry →</text>')
    o.append(f'<text x="{X(0)-8}" y="{Y(0.5)}" class="sm" fill="#d1495b" transform="rotate(-90 {X(0)-8} {Y(0.5)})" text-anchor="middle">west sun</text>')
    o.append(f'<text x="{X(0.5)}" y="{Y(0)+22}" class="sm c lbreezet">↑ summer breeze from the south garden</text>')
    o.append(f'<text x="{X(0.5)}" y="{Y(1)-10}" class="sm c mut">north: neighbour close, winter wind</text>')
    return o, X, Y


def zoning_svg(L, svg_open, esc):
    o, X, Y = _frame(L, svg_open, 10, "Zoning")
    for name, a, b, c, d, k in ZONES:
        o.append(f'<rect x="{X(a)}" y="{Y(d)}" width="{X(c)-X(a)}" height="{Y(b)-Y(d)}" fill="{KCOL[k]}" stroke="var(--paper)" stroke-width="2"><title>{esc(name)}</title></rect>')
        cx, cy = (X(a) + X(c)) / 2, (Y(b) + Y(d)) / 2
        words = name.split(": ")[0].split(" ")
        lines, cur = [], ""
        for w in words:
            if len(cur + " " + w) > 12 and cur:
                lines.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        lines.append(cur)
        vertical = (X(c) - X(a)) < 60
        for i, ln in enumerate(lines):
            if vertical:
                o.append(f'<text x="{cx + (i - (len(lines)-1)/2)*13}" y="{cy}" class="sm c" transform="rotate(-90 {cx + (i - (len(lines)-1)/2)*13} {cy})">{esc(ln)}</text>')
            else:
                o.append(f'<text x="{cx}" y="{cy + (i - (len(lines)-1)/2)*13 + 4}" class="sm c">{esc(ln)}</text>')
    o.append("</svg>")
    return "".join(o)


def bubble_svg(L, floor, svg_open, esc):
    s = 10
    o, X, Y = _frame(L, svg_open, s, "Bubble diagram")
    x0, y0, x1, y1 = place(L)
    sp = {k: (n, a, f, kd, fx, fy) for k, n, a, f, kd, fx, fy in SPACES if f == floor}
    R = {k: math.sqrt(v[1] / math.pi) * s * 0.66 for k, v in sp.items()}
    def pos(k):   # keep every bubble inside the house outline
        fx, fy, r = sp[k][4], sp[k][5], R[k]
        cx = min(max(X(fx), X(0) + r + 2), X(1) - r - 2)
        cy = min(max(Y(fy), Y(1) + r + 2), Y(0) - r - 2)
        return cx, cy
    for a, b, w in LINKS:
        if a in sp and b in sp:
            (ax, ay), (bx, by) = pos(a), pos(b)
            o.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="var(--ink)" '
                     f'stroke-width="{3 if w == 2 else 1.2}" {"" if w == 2 else "stroke-dasharray=4 3"} opacity=".55"/>')
    for k, (n, a, f, kd, fx, fy) in sp.items():
        cx, cy = pos(k); r = R[k]
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{KCOL[kd]}" stroke="var(--ink)" stroke-width="1"><title>{esc(n)}: {a} sq ft</title></circle>')
        words = n.split(" ")
        l1 = " ".join(words[:2]); l2 = " ".join(words[2:])
        o.append(f'<text x="{cx:.1f}" y="{cy-(2 if l2 else -3):.1f}" class="sm c">{esc(l1)}</text>')
        if l2:
            o.append(f'<text x="{cx:.1f}" y="{cy+10:.1f}" class="sm c">{esc(l2)}</text>')
        o.append(f'<text x="{cx:.1f}" y="{cy+(22 if l2 else 12):.1f}" class="sm c mut">{a}</text>')
    o.append("</svg>")
    return "".join(o)


def section_html(svg_open, esc):
    g, gc, u, uc = totals()
    cards = []
    for L in LAYOUTS:
        if L["key"] == "L0":
            continue
        x0, y0, x1, y1 = place(L)
        fp = (x1 - x0) * (y1 - y0)
        diff = fp - gc
        fit = (f'<div class="flag ok">Ground floor rooms need about <b>{gc} sq ft</b> with passages; this footprint gives {fp:,.0f}. '
               f'{diff:,.0f} sq ft to spare.</div>' if diff >= 0 else
               f'<div class="flag">Ground floor rooms need about <b>{gc} sq ft</b> with passages; this footprint gives only {fp:,.0f}. '
               f'<b>{-diff:,.0f} sq ft short</b>: shrink rooms or move the courtyard outside.</div>')
        cards.append(f'<div class="card"><h3>{L["key"]} · {esc(L["name"])}</h3>'
                     f'<figure>{zoning_svg(L, svg_open, esc)}<figcaption>Zoning: which band of the house does what</figcaption></figure>'
                     f'<figure>{bubble_svg(L, "G", svg_open, esc)}<figcaption>Ground floor bubbles (size = area). Thick line = must touch, dashed = near.</figcaption></figure>'
                     f'<figure>{bubble_svg(L, "U", svg_open, esc)}<figcaption>Upper floor bubbles: a strip along the north, over the service band</figcaption></figure>'
                     f'{fit}</div>')
    rows = "".join(f'<tr><td>{esc(n)}</td><td>{"Ground" if f == "G" else "Upper"}</td><td>{a}{" (open, not counted)" if kd == "open" else ""}</td></tr>'
                   for _, n, a, f, kd, *_ in SPACES)
    rows += (f'<tr><th>Ground floor rooms</th><th></th><th>{g} + {int(CIRCULATION*100)}% passages ≈ {gc}</th></tr>'
             f'<tr><th>Upper floor rooms</th><th></th><th>{u} + {int(CIRCULATION*100)}% ≈ {uc}</th></tr>'
             f'<tr><th>Total built-up</th><th></th><th>≈ {gc + uc:,} sq ft</th></tr>')
    return "".join(cards), rows
