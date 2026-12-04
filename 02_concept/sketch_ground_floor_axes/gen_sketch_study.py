"""
Measure the family's axis-numbered ground floor sketch (sketch.jpeg) and write sketch_study.html.

    python 02_concept/sketch_ground_floor_axes/gen_sketch_study.py

The sketch has its own axes in feet: 1 to 25 left to right (north to south), 1 to 35 top to bottom (east to west).
TICKS holds where those numbers sit in the photo; PX holds pixel boxes read off it. Everything else is calculated.
The agreed sizes come from 03_design/variants/south_dining_court/model.py, so this page cannot disagree with it.
"""
import html, importlib.util, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "00_brief"))
sys.path.insert(0, str(ROOT / "03_design"))
from project import PLOT_NS, PLOT_EW, RATE_LOW, RATE_HIGH, EXTRAS, BUDGET_LAKH, TARGET_AREA_SQFT   # noqa: E402
from engine.render_svg import ftin, plan                          # noqa: E402
from engine.detail import clear                                   # noqa: E402

IMG_W, IMG_H = 1280, 831
TICK_X = [(1, 150), (5, 239), (10, 322), (15, 417), (20, 510), (25, 597)]           # photo x of axis numbers
TICK_Y = [(1, 127), (5, 209), (10, 287), (15, 365), (20, 450), (25, 527), (30, 607), (35, 692)]
#        label                  photo box (left, top, right, bottom)   room in the variant
PX = [
    ("1 Foyer / entrance",      (150, 127, 300, 245),  "Foyer"),
    ("2 Kitchen",               (310, 45, 495, 212),   "Kitchen"),
    ("3 Pantry / store",        (482, 127, 585, 210),  "Pantry / store"),
    ("4 Court",                 (320, 282, 487, 445),  "Court"),
    ("5 Dining",                (487, 210, 585, 445),  "Dining"),
    ("6 Double height + stairs", (150, 245, 320, 450), "Stair hall (double height)"),
    ("7 Family",                (150, 450, 327, 657),  "Family"),
    ("8 Bedroom",               (327, 445, 495, 607),  "Parents' bedroom"),
    ("9 Powder room",           (495, 445, 585, 512),  "Powder room"),
    ("10 Toilet",               (495, 512, 600, 692),  "Toilet"),
    ("11 Wardrobe",             (415, 607, 500, 692),  "Wardrobe"),
]


def esc(s):
    return html.escape(str(s))


def axis(ticks, p):
    """Photo pixel -> sketch feet, straight-line between the nearest two axis numbers."""
    for (fa, pa), (fb, pb) in zip(ticks, ticks[1:]):
        if p <= pb or (fb, pb) == ticks[-1]:
            return fa + (p - pa) * (fb - fa) / (pb - pa)


def load():
    p = ROOT / "03_design/variants/south_dining_court/model.py"
    spec = importlib.util.spec_from_file_location("south_dining_court", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.DESIGN


def main():
    d = load()
    rooms = {r.name: r for r in d.rooms}
    rows, boxes = "", ""
    for name, (x0, y0, x1, y1), rn in PX:
        q = rooms[rn]
        cw, cd = clear(d, q)
        sew = axis(TICK_Y, y1) - axis(TICK_Y, y0)          # sketch top-bottom = east-west
        sns = axis(TICK_X, x1) - axis(TICK_X, x0)          # sketch left-right = north-south
        rows += (f"<tr><td>{esc(name)}</td><td>{esc(rn)}</td><td>{sew:.1f} × {sns:.1f}</td><td>{ftin(q.w)} × {ftin(q.d)}</td>"
                 f"<td>{ftin(cw)} × {ftin(cd)}</td><td>{cw*cd:.0f}</td></tr>")
        boxes += f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}"><title>{esc(name)}: {esc(rn)}</title></rect>'
    pts = d.outline
    area = 0.5 * abs(sum(a * d_ - c * b for (a, b), (c, d_) in zip(pts, pts[1:] + pts[:1])))
    lo = lambda a: a * RATE_LOW / 1e5 + sum(e[1] for e in EXTRAS)
    hi = lambda a: a * RATE_HIGH / 1e5 + sum(e[2] for e in EXTRAS)
    bed, wc = clear(d, rooms["Parents' bedroom"]), clear(d, rooms["Toilet"])
    f = d.flights[0]
    run = abs(f.x1 - f.x0)
    checks = [
        ("Parents' route on one level", all(r.z == 0 for r in d.rooms), "Foyer, hall, kitchen, dining, bedroom and toilet are all at level 0."),
        ("Bedroom takes a 5' × 6'6\" bed", bed[0] >= 9.5 and bed[1] >= 9.5, f"{ftin(bed[0])} × {ftin(bed[1])} clear, {bed[0]*bed[1]:.0f} sq ft. Under the 9.5 m² (102 sq ft) usual minimum for a main bedroom."),
        ("Parents' toilet", wc[0] >= 7 and wc[1] >= 4.5, f"{ftin(wc[0])} × {ftin(wc[1])} clear: room for a separate shower, WC and basin, and grab bars."),
        ("Stair", f.riser * 12 <= 7.5 and run / f.treads * 12 >= 10, f"{f.treads + 1} risers of {f.riser*12:g}\" = {ftin((f.treads + 1) * f.riser)} floor to floor, {f.treads} treads of {run / f.treads * 12:.0f}\", {ftin(f.y1 - f.y0)} wide. Needs a 10 ft floor height (other options use 10'6\")."),
        ("Dining for 6", False, f"The dining strip is {ftin(clear(d, rooms['Dining'])[1])} deep: the table needs the court edge for the second row of chairs."),
        ("Front strip and cars", d.setbacks["E"] >= 16, f"{d.setbacks['E']} ft from the road edge of the plot to the kitchen bay, {d.setbacks['E'] + 4} ft to the foyer. Cars park beside the bay."),
        ("Setbacks", False, f"Needs W {d.setbacks['W']} ft (brief 10) and E {d.setbacks['E']} ft (brief 22). N and S follow the brief. Confirm with the Panchayat / VMRDA."),
        ("Budget", hi(TARGET_AREA_SQFT[0]) <= BUDGET_LAKH[1], f"Ground floor {area:g} sq ft: rough {lo(area):.0f} to {hi(area):.0f} lakh. With upstairs, at {TARGET_AREA_SQFT[0]:,} sq ft in total: {lo(TARGET_AREA_SQFT[0]):.0f} to {hi(TARGET_AREA_SQFT[0]):.0f} lakh, against {BUDGET_LAKH[0]} to {BUDGET_LAKH[1]}."),
    ]
    ch = "".join(f"<tr><td>{'✓' if ok else '⚠'}</td><td>{esc(n)}</td><td>{esc(x)}</td></tr>" for n, ok, x in checks)
    q = ["Is the road at the top of the sketch (as in the earlier sketches)? That puts the kitchen bay towards the road and dining along the south garden.",
         "The stair: one straight flight along the north wall, climbing west from the foyer? The sketch shows treads in two strips; I drew one flight.",
         "Does the powder room open from the dining room (my choice) or from near the bedroom (as it looks in the sketch)?",
         "Is a 9'4\" × 8'3\" bedroom enough, or should it take space from the court?",
         "Should the zigzag at the west of the family room be folding doors to the garden? I drew them so."]
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sketch study: south dining court ground floor</title><style>
:root{{--bg:#f7f3ec;--paper:#fffdf8;--ink:#2a2420;--mut:#7a6e63;--line:#d9cfc1;--terra:#b5562d}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,Segoe UI,sans-serif}}
main{{max-width:1150px;margin:0 auto;padding:20px 16px 60px}} h2{{border-left:5px solid var(--terra);padding-left:10px;margin-top:32px}}
.card{{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:12px 0;overflow-x:auto}}
svg{{max-width:100%;height:auto;display:block}} table{{border-collapse:collapse;width:100%;font-size:14px}} th,td{{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left}}
th{{color:var(--mut)}} a{{color:var(--terra)}} .mut{{color:var(--mut);font-size:13px}} .ov rect{{fill:#b5562d22;stroke:#b5562d;stroke-width:2}}
</style></head><body><main><p class="mut"><a href="../../index.html">← Farm house front page</a> · <a href="../../04_drawings/south_dining_court/sheet.html">drawings of this option</a></p>
<h1>Sketch study: south dining court ground floor</h1>
<p>The family's third ground floor sketch, drawn with its own axes in feet. <b>Orientation:</b> road (east) at the top, north on the left, as in the earlier sketches. That puts the kitchen bay and foyer towards the road, the dining room along the south garden and the parents' suite at the west.</p>
<div class="card"><svg viewBox="0 0 {IMG_W} {IMG_H}" role="img" aria-label="Sketch with measured boxes"><image href="sketch.jpeg" width="{IMG_W}" height="{IMG_H}"/><g class="ov">{boxes}</g></svg>
<p class="mut">Orange boxes are the areas that were measured.</p></div>
<h2>1. Scale</h2><p>No guessing this time: every photo position is turned into feet between the two nearest axis numbers. The axes say the main block runs from 1 to 25 (north to south, 24 ft) and from 1 to 35 (east to west, 34 ft). The kitchen pushes about 4 ft past the east line, towards the road.</p>
<h2>2. Rooms</h2><div class="card"><table><tr><th>Sketch</th><th>Used as</th><th>Sketch size, ft (EW × NS)</th><th>Set to (grid)</th><th>Clear, wall to wall</th><th>Sq ft</th></tr>{rows}</table>
<p class="mut">Sketch sizes are the drawn boxes, wall lines included. Grid lines: {", ".join(ftin(v) for v in d.grid_x)} from the west and {", ".join(ftin(v) for v in d.grid_y)} from the south. Built-up {area:g} sq ft.</p></div>
<h2>3. Measured plan</h2><div class="card">{plan(d, "ground")}</div>
<h2>4. Checks</h2><div class="card"><table>{ch}</table></div>
<h2>5. Please confirm</h2><div class="card"><ol>{"".join(f"<li>{esc(x)}</li>" for x in q)}</ol></div>
</main></body></html>"""
    (HERE / "sketch_study.html").write_text(page, encoding="utf-8")
    print("Wrote sketch_study.html")


if __name__ == "__main__":
    main()
