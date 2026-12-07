"""Measured plans: real walls, openings, stair flights and fittings.

Used when a variant fills Design.plan_walls. Older variants (rooms only) are drawn as before.
The same lists feed the SVG plan, the 3D model, the sections and the Revit script.
"""
EPS = 0.01
PANEL_KINDS = ("folding", "sliding", "jaali", "glass", "shutter")   # openings filled with panels, not a family


def along(w):
    """'x' if the wall runs west-east, 'y' if it runs south-north."""
    return "x" if abs(w.y1 - w.y0) < EPS else "y"


def _meets(px, py, w, others):
    for o in others:
        if o is w or along(o) == along(w):
            continue
        if along(o) == "x" and abs(py - o.y0) < o.t / 2 + EPS and min(o.x0, o.x1) - EPS <= px <= max(o.x0, o.x1) + EPS:
            return o.t / 2
        if along(o) == "y" and abs(px - o.x0) < o.t / 2 + EPS and min(o.y0, o.y1) - EPS <= py <= max(o.y0, o.y1) + EPS:
            return o.t / 2
    return 0.0


def rect(w, ws):
    """Plan rectangle of a wall (x0, y0, x1, y1), run into the walls it meets."""
    a, b = _meets(w.x0, w.y0, w, ws), _meets(w.x1, w.y1, w, ws)
    if along(w) == "x":
        return w.x0 - a, w.y0 - w.t / 2, w.x1 + b, w.y0 + w.t / 2
    return w.x0 - w.t / 2, w.y0 - a, w.x0 + w.t / 2, w.y1 + b


def host(design, op, walls=None):
    """The wall an opening sits in: on its line, spanning it, and (for stacked walls) covering its height.
    Raises if there is none, so a typo cannot pass silently."""
    ws = walls if walls is not None else design.plan_walls
    fits = [w for w in ws if w.z0 - EPS <= op.sill and op.head <= w.h + EPS]
    for w in fits + [w for w in ws if w not in fits]:
        if along(w) != op.axis:
            continue
        if op.axis == "x" and abs(w.y0 - op.y) < EPS and w.x0 - EPS <= op.x - op.w / 2 and op.x + op.w / 2 <= w.x1 + EPS:
            return w
        if op.axis == "y" and abs(w.x0 - op.x) < EPS and w.y0 - EPS <= op.y - op.w / 2 and op.y + op.w / 2 <= w.y1 + EPS:
            return w
    raise ValueError(f"{design.key}: opening '{op.name}' is not inside any wall")


def pieces(design, upper=False):
    """Solid wall boxes with the openings cut out: (x0, y0, x1, y1, z0, z1). upper=True: first floor, parapets, shaft."""
    out = []
    ws, opl = (design.upper_walls, design.upper_openings) if upper else (design.plan_walls, design.openings)
    for w in ws:
        x0, y0, x1, y1 = rect(w, ws)
        ax = along(w)
        lo, hi = (x0, x1) if ax == "x" else (y0, y1)
        ops = sorted((o for o in opl if host(design, o, ws) is w), key=lambda o: o.x if ax == "x" else o.y)
        cur, parts = lo, []
        for o in ops:
            c = o.x if ax == "x" else o.y
            a, b = c - o.w / 2, c + o.w / 2
            parts += [(cur, a, w.z0, w.h), (a, b, w.z0, o.sill), (a, b, o.head, w.h)]
            cur = b
        parts.append((cur, hi, w.z0, w.h))
        for a, b, z0, z1 in parts:
            if b - a > EPS and z1 - z0 > EPS:
                out.append((a, y0, b, y1, z0, z1) if ax == "x" else (x0, a, x1, b, z0, z1))
    return out


def panels(design, upper=False):
    """Thin boxes that fill folding / sliding doors and terracotta jaali: (name, kind, x0, y0, x1, y1, z0, z1)."""
    out = []
    for o in (design.upper_openings if upper else design.openings):
        if o.kind not in PANEL_KINDS:
            continue
        def add(a, b, z0, z1, t, shift=0.0):
            c = (o.x if o.axis == "x" else o.y) - o.w / 2
            p = (o.y if o.axis == "x" else o.x) + shift
            r = (c + a, p - t / 2, c + b, p + t / 2) if o.axis == "x" else (p - t / 2, c + a, p + t / 2, c + b)
            out.append((o.name, o.kind) + r + (z0, z1))
        if o.kind == "jaali":                       # 2" bars, 1 ft apart both ways
            for i in range(1, int(o.w)):
                add(i - .08, i + .08, o.sill, o.head, 0.33)
            z = o.sill + 1
            while z < o.head - .1:
                add(0, o.w, z - .08, z + .08, 0.33)
                z += 1
        else:
            fold = o.kind in ("folding", "shutter")
            n = max(2, round(o.w / (1.5 if o.kind == "shutter" else 2.0 if fold else 3.2)))
            for i in range(n):
                add(i * o.w / n + .04, (i + 1) * o.w / n - .04, o.sill + .05, o.head - .05, 0.15 if o.kind == "shutter" else 0.12,
                    (.1 if i % 2 else -.1) if o.kind == "sliding" else 0.0)
    return out


def clear(design, r):
    """Clear (wall to wall) size of a room: grid size less the walls standing on its edges."""
    def off(edge, ax, lo, hi, side):
        best = 0.0
        for w in design.plan_walls:
            if along(w) != ax:
                continue
            c = w.y0 if ax == "x" else w.x0
            a, b = (w.x0, w.x1) if ax == "x" else (w.y0, w.y1)
            if min(b, hi) - max(a, lo) > 0.25 * (hi - lo) and abs(c - edge) <= w.t / 2 + EPS:
                best = max(best, (c + w.t / 2 - edge) if side < 0 else (edge - (c - w.t / 2)))
        return best
    cw = r.w - off(r.x0, "y", r.y0, r.y1, -1) - off(r.x1, "y", r.y0, r.y1, 1)
    cd = r.d - off(r.y0, "x", r.x0, r.x1, -1) - off(r.y1, "x", r.x0, r.x1, 1)
    return cw, cd


def plan(design, s=24):
    from .render_svg import _head, _wrap, esc, ftin, FILL, INK, MUT, TERRA, SKY, design_cuts
    W, D = design.width, design.depth
    pad = 92
    w, h = W * s + pad * 2, D * s + pad * 2 + 20
    X = lambda x: round(pad + x * s, 2)
    Y = lambda y: round(pad + 14 + (D - y) * s, 2)
    title = f"{design.title}: ground floor"
    o = [_head(w, h, title), f'<text x="{pad}" y="24" font-size="16" font-weight="700" fill="{INK}">{esc(title)}</text>',
         f'<text x="{pad}" y="41" font-size="11" fill="{MUT}">Room sizes are clear, wall to wall. Outer dimensions are to the outside face.</text>']

    def box(x0, y0, x1, y1, fill, extra=""):
        return f'<rect x="{X(x0)}" y="{Y(y1)}" width="{(x1-x0)*s:.2f}" height="{(y1-y0)*s:.2f}" fill="{fill}" {extra}/>'
    ground = [r for r in design.rooms if not r.upper]
    for r in ground:
        o.append(box(r.x0, r.y0, r.x1, r.y1, FILL[r.kind]))
        if r.kind == "sky":
            o.append(f'<path d="M{X(r.x0)},{Y(r.y0)} L{X(r.x1)},{Y(r.y1)} M{X(r.x0)},{Y(r.y1)} L{X(r.x1)},{Y(r.y0)}" stroke="{SKY}" stroke-dasharray="7 5" opacity=".6"/>')
    for f in design.fittings:
        green = "plant" in f.name.lower()
        o.append(box(f.x0, f.y0, f.x1, f.y1, "#8fbf78" if green else "#fffdf8", f'stroke="{MUT}" opacity=".85"'))
        if f.name in ("Stove", "Hob", "Sink", "Fridge", "WC", "Basin", "Shower", "Powder WC", "Powder basin"):
            o.append(f'<text x="{X((f.x0+f.x1)/2)}" y="{Y((f.y0+f.y1)/2)+3}" font-size="9.5" fill="{INK}" text-anchor="middle">{f.name.replace("Powder ", "")}</text>')
    for nm, x0, y0, x1, y1, z in design.landings:
        o.append(box(x0, y0, x1, y1, "#fffdf8", f'stroke="{INK}" opacity=".9"'))
    for nm, x0, y0, x1, y1, z in design.platforms:
        o.append(box(x0, y0, x1, y1, "none", f'stroke="{TERRA}" stroke-width="1.2" stroke-dasharray="3 3"'))
    for nm, x0, y0, x1, y1 in design.voids:
        o.append(box(x0, y0, x1, y1, "#f6a8bd", f'fill-opacity=".28" stroke="#d1708c" stroke-width="1.5" stroke-dasharray="8 5"'))
        o.append(f'<text x="{X((x0+x1)/2)}" y="{Y(y1)+36}" font-size="10.5" fill="#a8476a" text-anchor="middle" paint-order="stroke" stroke="#fffdf8" stroke-width="3">{esc(nm)}</text>')
    for f in design.flights:
        o.append(box(f.x0, f.y0, f.x1, f.y1, "#fffdf8", f'stroke="{INK}" opacity=".9"'))
        ew = f.dir in "EW"
        for i in range(1, f.treads):
            t = i / f.treads
            if ew:
                x = f.x0 + t * (f.x1 - f.x0)
                o.append(f'<line x1="{X(x)}" x2="{X(x)}" y1="{Y(f.y0)}" y2="{Y(f.y1)}" stroke="{MUT}"/>')
            else:
                y = f.y0 + t * (f.y1 - f.y0)
                o.append(f'<line x1="{X(f.x0)}" x2="{X(f.x1)}" y1="{Y(y)}" y2="{Y(y)}" stroke="{MUT}"/>')
        mx, my = (f.x0 + f.x1) / 2, (f.y0 + f.y1) / 2
        a = {"N": (mx, f.y0 + .4, mx, f.y1 - .4), "S": (mx, f.y1 - .4, mx, f.y0 + .4),
             "E": (f.x0 + .4, my, f.x1 - .4, my), "W": (f.x1 - .4, my, f.x0 + .4, my)}[f.dir]
        o.append(f'<line x1="{X(a[0])}" y1="{Y(a[1])}" x2="{X(a[2])}" y2="{Y(a[3])}" stroke="{TERRA}" stroke-width="1.8" marker-end="url(#ah)"/>')
    for x0, y0, x1, y1 in (rect(wl, design.plan_walls) for wl in design.plan_walls):
        o.append(box(x0, y0, x1, y1, INK))
    for op in design.openings:
        t = host(design, op).t
        hx, hy = (op.w / 2, t / 2) if op.axis == "x" else (t / 2, op.w / 2)
        glass = op.kind in ("window", "louvre")
        o.append(box(op.x - hx, op.y - hy, op.x + hx, op.y + hy, "#fffdf8", f'stroke="{SKY if glass else MUT}" stroke-width=".8"'))
        if glass:
            o.append(f'<line x1="{X(op.x-(hx if op.axis=="x" else 0))}" y1="{Y(op.y-(hy if op.axis=="y" else 0))}" x2="{X(op.x+(hx if op.axis=="x" else 0))}" '
                     f'y2="{Y(op.y+(hy if op.axis=="y" else 0))}" stroke="{SKY}" stroke-width="2"/>')
        if op.kind in PANEL_KINDS:
            col = "#b5562d" if op.kind == "jaali" else "#8a5a2b" if op.kind == "shutter" else SKY
            a, b = (op.x if op.axis == "x" else op.y) - op.w / 2, (op.x if op.axis == "x" else op.y) + op.w / 2
            n = int(op.w * 2) if op.kind == "jaali" else max(2, round(op.w / (1.5 if op.kind == "shutter" else 2.0 if op.kind == "folding" else 3.2)))
            amp = t * (.32 if op.kind in ("folding", "shutter") else 0.0 if op.kind == "glass" else .18)
            pts = []
            for i in range(n + 1):
                u, v = a + (b - a) * i / n, (amp if i % 2 else -amp)
                pts.append(f"{X(u)},{Y(op.y+v)}" if op.axis == "x" else f"{X(op.x+v)},{Y(u)}")
            if op.kind in ("sliding", "glass"):
                for i in range(n):
                    u0, u1, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n, (amp if i % 2 else -amp)
                    q = f'x1="{X(u0)}" x2="{X(u1)}" y1="{Y(op.y+v)}" y2="{Y(op.y+v)}"' if op.axis == "x" else f'x1="{X(op.x+v)}" x2="{X(op.x+v)}" y1="{Y(u0)}" y2="{Y(u1)}"'
                    o.append(f'<line {q} stroke="{col}" stroke-width="2.5"/>')
            else:
                o.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="2"/>')
        if op.kind in ("door", "double"):      # leaf drawn open at 90 degrees, on the side given by op.swing (+1 / -1)
            n = 2 if op.kind == "double" else 1
            lw = op.w / n
            for i in range(n):
                sgn = -1 if i == 0 else 1
                if op.axis == "x":
                    hxp = op.x + sgn * op.w / 2
                    p1, p0 = (hxp, op.y + op.swing * lw), (hxp - sgn * lw, op.y)
                    q = (hxp, op.y)
                else:
                    hyp = op.y + sgn * op.w / 2
                    p1, p0 = (op.x + op.swing * lw, hyp), (op.x, hyp - sgn * lw)
                    q = (op.x, hyp)
                cross = (p1[0] - q[0]) * (p0[1] - q[1]) - (p1[1] - q[1]) * (p0[0] - q[0])
                o.append(f'<path d="M{X(q[0])},{Y(q[1])} L{X(p1[0])},{Y(p1[1])} A{lw*s:.1f},{lw*s:.1f} 0 0 {0 if cross > 0 else 1} {X(p0[0])},{Y(p0[1])}" fill="none" stroke="{TERRA}"/>')
    for r in ground:
        cw, cd = clear(design, r)
        lx, ly = r.label or ((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2)
        lines = _wrap(r.name, r.w * s - 10)
        extra = [f"{ftin(cw)} × {ftin(cd)}"] if cw >= 2.5 else []
        if design.ffl_abs is not None and cw >= 2.5:
            extra.append(f"lvl {ftin(design.ffl_abs + r.z)}")
        for i, ln in enumerate(lines + extra):
            last = i >= len(lines)
            o.append(f'<text x="{X(lx)}" y="{Y(ly) + (i - len(lines)/2)*13 + 4:.1f}" font-size="{10.5 if last else 12}" font-weight="{400 if last else 600}" '
                     f'fill="{MUT if last else INK}" text-anchor="middle" paint-order="stroke" stroke="#fffdf8" stroke-width="3">{esc(ln)}</text>')
    # dimension chains from the grid lines
    def chain(vals, horiz, off):
        for a, b in zip(vals, vals[1:]):
            m = (a + b) / 2
            if horiz:
                yy = Y(0) + off
                o.append(f'<line x1="{X(a)}" x2="{X(b)}" y1="{yy}" y2="{yy}" stroke="{MUT}" marker-start="url(#ah)" marker-end="url(#ah)"/>'
                         f'<text x="{X(m)}" y="{yy-4}" font-size="11" fill="{MUT}" text-anchor="middle">{ftin(b-a)}</text>')
            else:
                xx = X(W) + off
                o.append(f'<line x1="{xx}" x2="{xx}" y1="{Y(a)}" y2="{Y(b)}" stroke="{MUT}" marker-start="url(#ah)" marker-end="url(#ah)"/>'
                         f'<text x="{xx+12}" y="{Y(m)}" font-size="11" fill="{MUT}" text-anchor="middle" transform="rotate(90 {xx+12} {Y(m)})">{ftin(b-a)}</text>')
    chain(design.grid_x, True, 24); chain([0, W], True, 46)
    chain(design.grid_y, False, 22); chain([0, D], False, 48)
    o.append(f'<text x="{X(W*0.38)}" y="{Y(D)-10}" font-size="11" fill="{MUT}" text-anchor="middle">NORTH · neighbour</text>')
    o.append(f'<text x="{X(0)-16}" y="{Y(D/2)}" font-size="11" fill="{MUT}" text-anchor="middle" transform="rotate(-90 {X(0)-16} {Y(D/2)})">WEST</text>')
    o.append(f'<text x="{X(W)+8}" y="{Y(D)-10}" font-size="11" fill="{TERRA}" font-weight="700">ROAD → EAST</text>')
    o.append(f'<text x="{X(W/2)}" y="{Y(0)+66}" font-size="11" fill="{SKY}" text-anchor="middle">SOUTH · garden and summer breeze</text>')
    nx = w - 22
    o.append(f'<line x1="{nx}" y1="56" x2="{nx}" y2="30" stroke="{INK}" stroke-width="2" marker-end="url(#ah)"/><text x="{nx}" y="24" font-size="13" font-weight="700" text-anchor="middle">N</text>')
    for lab, axis, c in design_cuts(design):
        if axis == "y":
            o.append(f'<line x1="{X(0)-34}" x2="{X(0)-4}" y1="{Y(c)}" y2="{Y(c)}" stroke="{TERRA}" stroke-width="1.5"/><text x="{X(0)-40}" y="{Y(c)+4}" font-size="13" font-weight="700" fill="{TERRA}" text-anchor="end">{lab}</text>')
        else:
            o.append(f'<line x1="{X(c)}" x2="{X(c)}" y1="{Y(D)-26}" y2="{Y(D)-4}" stroke="{TERRA}" stroke-width="1.5"/><text x="{X(c)}" y="{Y(D)-30}" font-size="13" font-weight="700" fill="{TERRA}" text-anchor="middle">{lab}</text>')
    o.append("</svg>")
    return "".join(o)
