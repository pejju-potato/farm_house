"""Plans and auto-generated sections as SVG, drawn straight from a Design."""
import html
from .model import KINDS, PLINTH, SLAB, WALL, wall_top

FILL = {"live": "#f4d9b8", "sleep": "#d7c7ea", "serv": "#cfe2f3", "store": "#e3d6c4", "stair": "#e9e2d4",
        "circ": "#efe9dd", "veran": "#f3ecd9", "play": "#f9e3a3", "open": "#d6e8c9", "terr": "#ece3d3", "sky": "#dcefe6"}
INK, MUT, TERRA, SKY = "#2a2420", "#7a6e63", "#b5562d", "#2f74b5"


def esc(s):
    return html.escape(str(s), quote=True)


def ftin(v):
    """12.5 -> 12'6\""""
    neg = v < 0
    v = abs(v)
    f = int(v)
    i = round((v - f) * 12)
    if i == 12:
        f, i = f + 1, 0
    s = f"{f}'" + (f'{i}"' if i else "")
    return ("-" if neg else "") + s


def _wrap(label, width_px, cw=6.0):
    maxc = max(4, int(width_px / cw))
    lines, cur = [], ""
    for wd in label.split():
        if len(cur) + 1 + len(wd) > maxc and cur:
            lines.append(cur)
            cur = wd
        else:
            cur = (cur + " " + wd).strip()
    lines.append(cur)
    return lines


def _head(w, h, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" '
            f'font-family="system-ui,Segoe UI,sans-serif" role="img" aria-label="{esc(title)}">'
            '<defs><pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="7" stroke="#6f9a5f" stroke-width="1" opacity=".5"/></pattern>'
            f'<marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{MUT}"/></marker></defs>'
            f'<rect width="100%" height="100%" fill="#fffdf8"/>')


def plan(design, floor, s=14):
    """floor = 'ground' or 'upper'. Upper plan also shows voids from tall ground rooms."""
    if floor == "ground" and design.plan_walls:
        from .detail import plan as measured_plan
        return measured_plan(design)
    W, D = design.width, design.depth
    pad = 60
    w, h = W * s + pad * 2, D * s + pad * 2 + 30
    X = lambda x: pad + x * s
    Y = lambda y: pad + 24 + (D - y) * s
    rooms = [r for r in design.rooms if (r.upper if floor == "upper" else not r.upper)]
    title = f"{design.title}: {'upper levels' if floor == 'upper' else 'ground floor'}"
    if floor == "upper" and not rooms:
        title = "Upper floor not designed yet (roofs shown)"
    o = [_head(w, h, title)]
    o.append(f'<text x="{pad}" y="26" font-size="16" font-weight="700" fill="{INK}">{esc(title)}</text>')
    if floor == "upper":
        covered = rooms
        for r in design.rooms:
            if r.upper:
                continue
            if r.kind == "open" or (r.z + r.h) > 12 and r.kind != "stair":
                if any(c.x0 <= r.x0 and c.x1 >= r.x1 and c.y0 <= r.y0 and c.y1 >= r.y1 for c in covered):
                    continue
                o.append(f'<rect x="{X(r.x0)}" y="{Y(r.y1)}" width="{r.w*s}" height="{r.d*s}" fill="url(#hatch)" stroke="{MUT}" stroke-dasharray="4 3"/>')
                o.append(f'<text x="{X((r.x0+r.x1)/2)}" y="{Y((r.y0+r.y1)/2)+4}" font-size="11" fill="{MUT}" text-anchor="middle">'
                         f'{"open to sky" if r.kind=="open" else "void over " + esc(r.name.lower())}</text>')
            elif not any(c.x0 < r.x1 and c.x1 > r.x0 and c.y0 < r.y1 and c.y1 > r.y0 for c in covered):
                roof = [f for f in design.roofs if f.x0 <= r.x0 and f.x1 >= r.x1 and f.y0 <= r.y0 and f.y1 >= r.y1 and r.kind != "stair"]
                if roof:
                    o.append(f'<rect x="{X(r.x0)}" y="{Y(r.y1)}" width="{r.w*s}" height="{r.d*s}" fill="#e7efe0" stroke="{MUT}" stroke-dasharray="2 3"/>')
                    for i, ln in enumerate(_wrap(roof[0].name, r.w * s - 6)):
                        o.append(f'<text x="{X((r.x0+r.x1)/2)}" y="{Y((r.y0+r.y1)/2)+4+i*12}" font-size="11" fill="{MUT}" text-anchor="middle">{esc(ln)}</text>')
        stair = [r for r in design.rooms if r.kind == "stair"]
        rooms = stair + rooms
    for r in rooms:
        dash = ' stroke-dasharray="5 3"' if not KINDS[r.kind]["enclosed"] else ""
        sw = 1.2 if not KINDS[r.kind]["enclosed"] else 2.2
        fill = "url(#hatch)" if r.kind == "open" else FILL[r.kind]
        o.append(f'<rect x="{X(r.x0)}" y="{Y(r.y1)}" width="{r.w*s}" height="{r.d*s}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"{dash}>'
                 f'<title>{esc(r.name)} {ftin(r.w)} x {ftin(r.d)}, floor {ftin(r.z)}</title></rect>')
        if r.kind == "stair":   # dog-leg: two flights + landing at the north end
            mid = (r.x0 + r.x1) / 2
            land = r.y1 - 3
            for k in range(1, 9):
                yy = r.y0 + k * (land - r.y0) / 9
                o.append(f'<line x1="{X(r.x0)}" y1="{Y(yy)}" x2="{X(r.x1)}" y2="{Y(yy)}" stroke="{MUT}" stroke-width=".8"/>')
            o.append(f'<line x1="{X(mid)}" y1="{Y(r.y0)}" x2="{X(mid)}" y2="{Y(land)}" stroke="{INK}" stroke-width="1.2"/>')
            o.append(f'<path d="M{X((r.x0+mid)/2)},{Y(r.y0+1)} L{X((r.x0+mid)/2)},{Y(land-0.5)} L{X((mid+r.x1)/2)},{Y(land-0.5)} L{X((mid+r.x1)/2)},{Y(r.y0+1.5)}" fill="none" stroke="{TERRA}" stroke-width="1.5" marker-end="url(#ah)"/>')
            continue
        cx, cy = X((r.x0 + r.x1) / 2), Y((r.y0 + r.y1) / 2)
        lines = _wrap(r.name, r.w * s - 6)
        lvl = f"{'+' if r.z > 0 else ''}{ftin(r.z)}" if r.z != 0 else ""
        extra = [f"{ftin(r.w)} × {ftin(r.d)}"] + ([lvl] if lvl else [])
        n = len(lines) + len(extra)
        y0 = cy - (n - 1) * 6.5
        for i, ln in enumerate(lines):
            o.append(f'<text x="{cx}" y="{y0 + i*13 + 4}" font-size="12" font-weight="600" fill="{INK}" text-anchor="middle">{esc(ln)}</text>')
        for j, ln in enumerate(extra):
            o.append(f'<text x="{cx}" y="{y0 + (len(lines)+j)*13 + 4}" font-size="11" fill="{MUT}" text-anchor="middle">{esc(ln)}</text>')
    # overall outline + dimensions + labels
    o.append(f'<rect x="{X(0)}" y="{Y(D)}" width="{W*s}" height="{D*s}" fill="none" stroke="{INK}" stroke-width="{WALL*s/2:.1f}" opacity=".85"/>')
    o.append(f'<line x1="{X(0)}" y1="{Y(0)+26}" x2="{X(W)}" y2="{Y(0)+26}" stroke="{MUT}" marker-start="url(#ah)" marker-end="url(#ah)"/>'
             f'<text x="{X(W/2)}" y="{Y(0)+22}" font-size="12" fill="{MUT}" text-anchor="middle">{ftin(W)}</text>')
    o.append(f'<line x1="{X(W)+26}" y1="{Y(0)}" x2="{X(W)+26}" y2="{Y(D)}" stroke="{MUT}" marker-start="url(#ah)" marker-end="url(#ah)"/>'
             f'<text x="{X(W)+40}" y="{Y(D/2)}" font-size="12" fill="{MUT}" text-anchor="middle" transform="rotate(90 {X(W)+40} {Y(D/2)})">{ftin(D)}</text>')
    o.append(f'<text x="{X(W/2)}" y="{Y(D)-10}" font-size="11" fill="{MUT}" text-anchor="middle">NORTH</text>')
    o.append(f'<text x="{X(0)-16}" y="{Y(D/2)}" font-size="11" fill="{MUT}" text-anchor="middle" transform="rotate(-90 {X(0)-16} {Y(D/2)})">WEST · back garden</text>')
    o.append(f'<text x="{X(W)+12}" y="{Y(D)-10}" font-size="11" fill="{TERRA}" font-weight="700">ROAD → EAST</text>')
    nx, ny = w - 26, 40
    o.append(f'<line x1="{nx}" y1="{ny+22}" x2="{nx}" y2="{ny-8}" stroke="{INK}" stroke-width="2" marker-end="url(#ah)"/><text x="{nx}" y="{ny-12}" font-size="13" font-weight="700" text-anchor="middle">N</text>')
    # section cut markers
    for lab, axis, c in design_cuts(design):
        if axis == "y":
            o.append(f'<line x1="{X(0)-30}" y1="{Y(c)}" x2="{X(W)+30}" y2="{Y(c)}" stroke="{TERRA}" stroke-width="1.2" stroke-dasharray="10 4 2 4"/>'
                     f'<text x="{X(0)-36}" y="{Y(c)+4}" font-size="13" font-weight="700" fill="{TERRA}" text-anchor="end">{lab}</text>')
        else:
            o.append(f'<line x1="{X(c)}" y1="{Y(0)+30}" x2="{X(c)}" y2="{Y(D)-24}" stroke="{TERRA}" stroke-width="1.2" stroke-dasharray="10 4 2 4"/>'
                     f'<text x="{X(c)}" y="{Y(0)+44}" font-size="13" font-weight="700" fill="{TERRA}" text-anchor="middle">{lab}</text>')
    o.append(f'<text x="{pad}" y="{h-10}" font-size="11" fill="{MUT}">Scale bar: </text>')
    for k in range(3):
        o.append(f'<rect x="{pad+62+k*5*s}" y="{h-20}" width="{5*s}" height="6" fill="{INK if k%2==0 else "#fff"}" stroke="{INK}"/>')
    o.append(f'<text x="{pad+62+15*s+6}" y="{h-12}" font-size="11" fill="{MUT}">15 ft</text>')
    o.append("</svg>")
    return "".join(o)


def design_cuts(design):
    """Default cut lines: A-A west-east through the courtyard/living, B-B south-north through the middle."""
    return getattr(design, "cuts", None) or [("A", "y", 16.0), ("B", "x", 11.5)]


def section(design, label, axis, c, s=13):
    """axis 'y': cut at y=c, looking north, horizontal = x (west->east).
       axis 'x': cut at x=c, looking west, horizontal = y (south->north)."""
    span = design.width if axis == "y" else design.depth
    hit = [r for r in design.rooms if (r.y0 <= c <= r.y1 if axis == "y" else r.x0 <= c <= r.x1)]
    roofs = [f for f in design.roofs if (f.y0 <= c <= f.y1 if axis == "y" else f.x0 <= c <= f.x1)]
    zmax = max([f.z_a for f in roofs] + [f.z_b for f in roofs] + [r.z + r.h for r in hit] + [12]) + 3
    zmin = -PLINTH - 3
    pad = 60
    w, h = max((span + 10) * s + pad * 2, 720), (zmax - zmin) * s + pad + 30
    U = lambda u: pad + (u + 5) * s
    Z = lambda z: pad + 20 + (zmax - z) * s
    lo = lambda r: (r.x0 if axis == "y" else r.y0)
    hi = lambda r: (r.x1 if axis == "y" else r.y1)
    title = f"Section {label}-{label} " + ("(west → east)" if axis == "y" else "(south → north)")
    o = [_head(w, h, title)]
    o.append(f'<text x="{pad}" y="26" font-size="16" font-weight="700" fill="{INK}">{esc(title)}</text>')
    # ground + plinth
    o.append(f'<rect x="{U(-5)}" y="{Z(-PLINTH)}" width="{(span+10)*s}" height="{3*s}" fill="#cfc6b8"/>')
    o.append(f'<rect x="{U(0)}" y="{Z(0)}" width="{span*s}" height="{PLINTH*s}" fill="#9a948b"/>')
    o.append(f'<text x="{U(-4.6)}" y="{Z(-PLINTH)-4}" font-size="10" fill="{MUT}">garden {ftin(-PLINTH)}</text>')
    tags = {0.0}
    for r in sorted(hit, key=lambda r: r.z):
        a, b = lo(r), hi(r)
        enclosed = KINDS[r.kind]["enclosed"]
        if r.kind != "open":
            o.append(f'<rect x="{U(a)}" y="{Z(r.z)}" width="{(b-a)*s}" height="{SLAB*s}" fill="#7d776f"/>')
            tags.add(r.z)
        if r.kind in ("open",):
            o.append(f'<text x="{U((a+b)/2)}" y="{Z(6)}" font-size="11" fill="#4f7a45" text-anchor="middle">{esc(r.name)}</text>')
            for u, edge in ((a, 0), (b, span)):
                if abs(u - edge) < 0.01:
                    o.append(f'<rect x="{U(u)-WALL*s/2}" y="{Z(8)}" width="{WALL*s}" height="{8*s}" fill="#fffdf8" stroke="{TERRA}" stroke-dasharray="3 2"/>'
                             f'<text x="{U(u) + (-6 if edge else 6)}" y="{Z(8.6)}" font-size="10" fill="{TERRA}" text-anchor="{"end" if edge else "start"}">jaali wall</text>')
            o.append(f'<line x1="{U((a+b)/2)}" y1="{Z(0)}" x2="{U((a+b)/2)}" y2="{Z(9)}" stroke="#a9784a" stroke-width="4"/>'
                     f'<circle cx="{U((a+b)/2)}" cy="{Z(11)}" r="{3*s}" fill="#4f7a45" opacity=".45"/>')
            continue
        top = r.z + r.h
        if design.plan_walls and not r.upper:
            pass                              # real walls are drawn below
        elif enclosed:
            for u in (a, b):
                t = wall_top(design, r, u, c) if axis == "y" else wall_top(design, r, c, u)
                o.append(f'<rect x="{U(u)-WALL*s/2}" y="{Z(t)}" width="{WALL*s}" height="{(t-r.z)*s}" fill="{TERRA}"/>')
        elif r.z == 0 and r.kind != "terr":
            for u in (a, b):
                o.append(f'<rect x="{U(u)-0.3*s}" y="{Z(r.h)}" width="{0.6*s}" height="{r.h*s}" fill="#a9784a"/>')
        else:
            for u in (a, b):
                o.append(f'<line x1="{U(u)}" y1="{Z(r.z)}" x2="{U(u)}" y2="{Z(r.z+3)}" stroke="#a9784a" stroke-width="2"/>')
            o.append(f'<line x1="{U(a)}" y1="{Z(r.z+3)}" x2="{U(b)}" y2="{Z(r.z+3)}" stroke="#a9784a" stroke-width="1.5"/>')
        lines = _wrap(r.name, (b - a) * s - 4, 5.6)
        zy = r.z + min(max(r.h, 3), 9) / 2 + 0.5
        for i, ln in enumerate(lines):
            o.append(f'<text x="{U((a+b)/2)}" y="{Z(zy)+i*12}" font-size="11" fill="{INK}" text-anchor="middle">{esc(ln)}</text>')
    if design.plan_walls:
        from .detail import pieces
        for x0, y0, x1, y1, z0, z1 in pieces(design):
            cut = y0 <= c <= y1 if axis == "y" else x0 <= c <= x1
            if cut:
                a, b = (x0, x1) if axis == "y" else (y0, y1)
                o.append(f'<rect x="{U(a)}" y="{Z(z1)}" width="{(b-a)*s}" height="{(z1-z0)*s}" fill="{TERRA}"/>')
    for f in roofs:
        a = f.x0 if axis == "y" else f.y0
        b = f.x1 if axis == "y" else f.y1
        if (axis == "y" and f.axis == "x") or (axis == "x" and f.axis == "y"):
            za, zb = f.z_a, f.z_b
        else:
            za = zb =(f.z_at(0, c) if axis == "y" else f.z_at(c, 0))
        oh = f.overhang
        # extend by overhang along slope
        k = (zb - za) / (b - a) if b != a else 0
        a2, b2 = a - oh, b + oh
        za2, zb2 = za - k * oh, zb + k * oh
        col = {"tile": TERRA, "slab": "#7d776f", "vent": "#7d776f", "sky": SKY}[f.kind]
        th = 0.6 if f.kind == "tile" else SLAB
        o.append(f'<polygon points="{U(a2)},{Z(za2)} {U(b2)},{Z(zb2)} {U(b2)},{Z(zb2-th)} {U(a2)},{Z(za2-th)}" fill="{col}"/>')
        tags.add(round(min(za, zb), 2))
        if f.kind == "vent":
            for i in range(4):
                o.append(f'<line x1="{U(a)+3}" y1="{Z(za-1-i*0.7)}" x2="{U(b)-3}" y2="{Z(za-1-i*0.7)}" stroke="{SKY}" stroke-width="1.5"/>')
            o.append(f'<text x="{U((a+b)/2)}" y="{Z(za)-8}" font-size="11" fill="{SKY}" text-anchor="middle">roof vent (louvres)</text>')
    for z in sorted(tags):
        o.append(f'<line x1="{U(span)+8}" x2="{U(span)+36}" y1="{Z(z)}" y2="{Z(z)}" stroke="{MUT}"/>'
                 f'<text x="{U(span)+40}" y="{Z(z)+4}" font-size="11" fill="{MUT}">{"+" if z>0 else ""}{ftin(z)}</text>')
    ends = ("WEST", "EAST · road") if axis == "y" else ("SOUTH", "NORTH")
    o.append(f'<text x="{U(-4.6)}" y="{Z(zmax-1)}" font-size="12" font-weight="700" fill="{MUT}">{ends[0]}</text>')
    o.append(f'<text x="{U(span+4.6)}" y="{Z(zmax-1)}" font-size="12" font-weight="700" fill="{MUT}" text-anchor="end">{ends[1]}</text>')
    o.append("</svg>")
    return "".join(o)
