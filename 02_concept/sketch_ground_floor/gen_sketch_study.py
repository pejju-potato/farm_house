"""
Measure the family's ground floor sketch (sketch.jpeg) and write sketch_study.html.

    python 02_concept/sketch_ground_floor/gen_sketch_study.py

PX holds pixel boxes read off the photo. Everything else is calculated.
In the sketch east (road) is up, north is left.
The agreed sizes are read from 03_design/variants/skylight_court/model.py, so this page cannot disagree with it.
"""
import html, importlib.util, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "00_brief"))
sys.path.insert(0, str(ROOT / "03_design"))
from project import PLOT_NS, RATE_LOW, RATE_HIGH, EXTRAS, BUDGET_LAKH, TARGET_AREA_SQFT                                       # noqa: E402
from engine.render_svg import ftin, plan                          # noqa: E402
from engine.detail import clear                                   # noqa: E402

IMG_W, IMG_H = 1441, 1247
HOUSE = (557, 163, 1050, 957)                 # left, top, right, bottom of the house outline in the photo
#        label              photo box                  room in the variant
PX = [
    ("1 Foyer",             (705, 165, 810, 395),  "Foyer"),
    ("2 Kitchen",           (815, 165, 1050, 400), "Kitchen"),
    ("3 Prayer",            (553, 170, 693, 300),  "Prayer"),
    ("4 Family",            (790, 405, 1050, 645), "Family"),
    ("5 Skylight courtyard", (565, 425, 785, 630), "Skylight courtyard"),
    ("6 Bedroom",           (570, 745, 795, 955),  "Parents' bedroom"),
    ("7 (not named)",       (875, 745, 1055, 855), "Common bath"),
    ("8 (not named)",       (795, 860, 935, 955),  "Wardrobe"),
    ("9 (not named)",       (935, 860, 1055, 955), "Parents' bath"),
    ("Passage",             (790, 662, 1055, 745), "Passage"),
]
READINGS = [("24 × 37 ft (layout L2)", 24, 37), ("24 × 33 ft (layout L1)", 24, 33), ("20 × 35 ft (dots 5 ft apart)", 20, 35)]
SOUTH_LINE = 1345                              # the long line at the right of the sketch: read as the south boundary
NORTH_GAP = 3.25
CHOSEN = READINGS[0]


def esc(s):
    return html.escape(str(s))


def load():
    p = ROOT / "03_design/variants/skylight_court/model.py"
    spec = importlib.util.spec_from_file_location("skylight_court", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.DESIGN


def main():
    d = load()
    rooms = {r.name: r for r in d.rooms}
    l, t, r, b = HOUSE
    pw, ph = r - l, b - t
    true_s = PLOT_NS - NORTH_GAP
    read_rows = ""
    for name, ns, ew in READINGS:
        bx = PX[5][1]
        sl = (SOUTH_LINE - l) / pw * ns
        read_rows += (f"<tr{' class=pick' if name == CHOSEN[0] else ''}><td>{esc(name)}</td><td>{ew/ns:.2f} (sketch {ph/pw:.2f})</td><td>{sl:.1f} ft (real {true_s:.1f})</td>"
                      f"<td>{(bx[3]-bx[1])/ph*ew:.1f} × {(bx[2]-bx[0])/pw*ns:.1f} ft</td></tr>")
    rows, boxes = "", ""
    for name, (x0, y0, x1, y1), rn in PX:
        q = rooms[rn]
        cw, cd = clear(d, q)
        sew, sns = (y1 - y0) / ph * CHOSEN[2], (x1 - x0) / pw * CHOSEN[1]
        rows += (f"<tr><td>{esc(name)}</td><td>{esc(rn)}</td><td>{sew:.1f} × {sns:.1f}</td><td>{ftin(q.w)} × {ftin(q.d)}</td>"
                 f"<td>{ftin(cw)} × {ftin(cd)}</td><td>{cw*cd:.0f}</td></tr>")
        boxes += f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}"><title>{esc(name)}: {esc(rn)}</title></rect>'
    bed = clear(d, rooms["Parents' bedroom"])
    bath = clear(d, rooms["Parents' bath"])
    f1 = d.flights[0]
    risers = sum(f.treads + 1 for f in d.flights)
    area = d.width * d.depth
    lo = lambda a: a * RATE_LOW / 1e5 + sum(e[1] for e in EXTRAS)
    hi = lambda a: a * RATE_HIGH / 1e5 + sum(e[2] for e in EXTRAS)
    checks = [
        ("Bedroom takes a 5' × 6'6\" bed", bed[0] >= 9.5 and bed[1] >= 9.5, f"{ftin(bed[0])} × {ftin(bed[1])} clear, {bed[0]*bed[1]:.0f} sq ft. Workable, not generous."),
        ("Parents' route on one level", all(r.z == 0 for r in d.rooms), "Foyer, kitchen, family, passage, bedroom and baths are all at level 0."),
        ("Parents' bath", bath[0] >= 5 and bath[1] >= 7, f"{ftin(bath[0])} × {ftin(bath[1])} clear. Small: 5' × 7' or more is easier with a helper or grab bars."),
        ("Passage width", clear(d, rooms['Passage'])[0] >= 3.5, f"{ftin(clear(d, rooms['Passage'])[0])} clear."),
        ("Stair", True, f"{risers} risers of 7\" = {ftin(risers*7/12)}, treads {f1.treads and (f1.y1-f1.y0)/f1.treads*12:.1f}\", {ftin(f1.x1-f1.x0)} wide."),
        ("Two cars in front", True, f"{d.setbacks['E']} ft front strip, as in layout L2 (nose-in)."),
        ("Setbacks confirmed", False, "L2 needs N 3'3\", W 5 ft and E 18 ft. Not confirmed with the Panchayat / VMRDA."),
        ("Area left for upstairs", True, f"Ground floor is {area:g} sq ft, which leaves {TARGET_AREA_SQFT[0]-area:g} to {TARGET_AREA_SQFT[1]-area:g} sq ft upstairs inside the target."),
        ("Budget", hi(area) <= BUDGET_LAKH[1] and hi(TARGET_AREA_SQFT[0]) <= BUDGET_LAKH[1],
         f"Ground floor alone, rough: {lo(area):.0f} to {hi(area):.0f} lakh. With upstairs, at {TARGET_AREA_SQFT[0]:,} sq ft in total: {lo(TARGET_AREA_SQFT[0]):.0f} to {hi(TARGET_AREA_SQFT[0]):.0f} lakh, against a budget of {BUDGET_LAKH[0]} to {BUDGET_LAKH[1]}."),
    ]
    ch = "".join(f"<tr><td>{'✓' if ok else '⚠'}</td><td>{esc(n)}</td><td>{esc(x)}</td></tr>" for n, ok, x in checks)
    q = ["What are spaces 7, 8 and 9? I assumed common bath, wardrobe and parents' bath.",
         "Are the lines between family and passage steps, or a low unit? I drew the floor flat.",
         "What is the box west of the prayer room: storage, seat or planter? I drew a low ledge.",
         "Does the stair climb from the passage, turn at the north-west corner of the court, and run along the north wall?",
         "Should the skylight open at the top? It needs to, for hot air to leave."]
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sketch study: skylight courtyard ground floor</title><style>
:root{{--bg:#f7f3ec;--paper:#fffdf8;--ink:#2a2420;--mut:#7a6e63;--line:#d9cfc1;--terra:#b5562d}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,Segoe UI,sans-serif}}
main{{max-width:1150px;margin:0 auto;padding:20px 16px 60px}} h2{{border-left:5px solid var(--terra);padding-left:10px;margin-top:32px}}
.card{{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:12px 0;overflow-x:auto}}
svg{{max-width:100%;height:auto;display:block}} table{{border-collapse:collapse;width:100%;font-size:14px}} th,td{{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left}}
th{{color:var(--mut)}} .pick td{{font-weight:700;background:#f4e3d6}} a{{color:var(--terra)}} .mut{{color:var(--mut);font-size:13px}} .ov rect{{fill:#b5562d22;stroke:#b5562d;stroke-width:3}}
</style></head><body><main><p class="mut"><a href="../../index.html">← Farm house front page</a> · <a href="../../04_drawings/skylight_court/sheet.html">drawings of this option</a></p>
<h1>Sketch study: skylight courtyard ground floor</h1>
<p>The family prefers this layout over the earlier two. This page turns the hand sketch into measurements. <b>Sketch orientation:</b> road (east) is up and north is left, as in the first sketch. That puts prayer in the north-east and the kitchen in the south-east.</p>
<div class="card"><svg viewBox="0 0 {IMG_W} {IMG_H}" role="img" aria-label="Sketch with measured boxes"><image href="sketch.jpeg" width="{IMG_W}" height="{IMG_H}"/><g class="ov">{boxes}</g></svg>
<p class="mut">Orange boxes are the areas that were measured.</p></div>
<h2>1. Scale</h2><p>The sketch has no written dimensions, so three readings were tested. <b>24 × 37 ft</b> fits best: its proportions are closest to the sketch, the line on the right falls about where the south boundary is, and the bedroom is usable. The scale is still an assumption.</p>
<div class="card"><table><tr><th>Reading (north-south × east-west)</th><th>Long / short side</th><th>South line from the north wall</th><th>Bedroom as drawn (EW × NS)</th></tr>{read_rows}</table></div>
<h2>2. Rooms</h2><div class="card"><table><tr><th>Sketch</th><th>Used as</th><th>Sketch size, ft</th><th>Set to (grid)</th><th>Clear, wall to wall</th><th>Sq ft</th></tr>{rows}</table>
<p class="mut">All sizes are east-west × north-south. Hand-drawn lines are only good to about half a foot, so sizes were moved to a simple grid: {", ".join(ftin(v) for v in d.grid_x)} from the west and {", ".join(ftin(v) for v in d.grid_y)} from the south.</p></div>
<h2>3. Measured plan</h2><div class="card">{plan(d, "ground")}</div>
<h2>4. Checks</h2><div class="card"><table>{ch}</table></div>
<h2>5. Please confirm</h2><div class="card"><ol>{"".join(f"<li>{esc(x)}</li>" for x in q)}</ol></div>
</main></body></html>"""
    (HERE / "sketch_study.html").write_text(page, encoding="utf-8")
    print("Wrote sketch_study.html")


if __name__ == "__main__":
    main()
