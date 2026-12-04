"""
Read Pavan's DXF (misc/farmhouse.dxf) and write dxf_study.html: what the drawing says, the levels, and the plan made from it.

    python 02_concept/split_level_dxf/gen_dxf_study.py

The DXF is in inches. Plot corner = the BOUNDARY polyline's south-west corner. House plan coordinates = DXF feet minus HOUSE_ORIGIN.
Levels come from the DXF texts plus Pavan's answers of 2026-12-04 (ANSWERS below).
"""
import html, importlib.util, sys, collections
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "03_design"))
from dxf_read import load, blocks, flatten, g, pts      # noqa: E402
from engine.render_svg import ftin, plan                # noqa: E402

DXF = ROOT / "misc" / "farmhouse.dxf"
HOUSE_ORIGIN = (5, 13)
COL = {"AR_Wall": "#2a2420", "AR_Stairs": "#c0392b", "AR_Doors": "#2f74b5", "AR_Furniture": "#9a9187", "AR_FUR": "#a9784a",
       "AR_Landscape": "#4f7a45", "0": "#e08a1e", "BOUNDARY": "#b03bb0"}
ANSWERS = [
    ("Family room", "4'6\", like the 4'6\" landing; the bedroom, toilet and wardrobe too (their only door is from the family room)."),
    ("Foyer, kitchen, dining", "1'6\", the same level."),
    ("3 steps beside the dining room", "Up to a 3'0\" internal raised court. Its 3 seats at the table are floor seating (Japanese style); the other side has plain chairs."),
    ("Upper floor", "Multilevel: 11' level over the foyer and kitchen, 14' level over the family room and bedroom, 9'6\" floor to floor each."),
    ("Risers", "All 6\"."),
]


def esc(s):
    return html.escape(str(s))


def load_variant():
    p = ROOT / "03_design/variants/split_level_court/model.py"
    spec = importlib.util.spec_from_file_location("split_level_court", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.DESIGN


def main():
    ents, pairs = load(str(DXF))
    bnd = [d for t, d in ents if t == "LWPOLYLINE" and g(d, "8", f=str) == "BOUNDARY"][0]
    bp = pts(bnd)
    x0, y0 = min(x for x, y in bp), min(y for x, y in bp)
    F = lambda x, y: ((x - x0) / 12, (y - y0) / 12)
    pw = (max(x for x, y in bp) - x0) / 12
    ph = (max(y for x, y in bp) - y0) / 12
    geo = flatten(ents, blocks(pairs), F)
    inside = [q for q in geo if all(-3 < x < pw + 3 and -3 < y < ph + 3 for x, y in (q[2] if q[1] == "line" else [q[2][0]]))]
    counts = collections.Counter(q[0] for q in inside)
    texts = sorted({(round(x, 1), round(y, 1), t.replace("\\A1;", "")) for L, k, ((x, y), t) in [q for q in inside if q[1] == "text"]})
    d = load_variant()
    ox, oy = HOUSE_ORIGIN
    s = 16
    X = lambda x: round(20 + x * s, 1)
    Y = lambda y: round(20 + (ph - y) * s, 1)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {pw*s+40:.0f} {ph*s+40:.0f}" font-family="system-ui,sans-serif">',
         '<rect width="100%" height="100%" fill="#fffdf8"/>']
    shade = {0: "#cfe2f3", 1: "#d6ecd0", 1.5: "#e3f0c8", 3: "#f6d0cf"}
    for r in d.rooms:
        c = shade.get(r.z, "#eee")
        o.append(f'<rect x="{X(r.x0+ox)}" y="{Y(r.y1+oy)}" width="{r.w*s}" height="{r.d*s}" fill="{c}" opacity=".75"/>')
    for L, k, p in inside:
        if k == "line" and L in COL:
            o.append(f'<polyline points="{" ".join(f"{X(x)},{Y(y)}" for x, y in p)}" fill="none" stroke="{COL[L]}" stroke-width="{2.4 if L == "AR_Wall" else 0.8}"/>')
    for x, y, t in texts:
        o.append(f'<text x="{X(x)}" y="{Y(y)+9}" font-size="10" fill="#c0392b">{esc(t)}</text>')
    for v in range(0, int(pw) + 1, 5):
        o.append(f'<text x="{X(v)}" y="{Y(-0.8)}" font-size="9" fill="#7a6e63" text-anchor="middle">{v}</text>')
    o.append("</svg>")
    lv = collections.defaultdict(list)
    for r in d.rooms:
        lv[d.ffl_abs + r.z].append(r.name)
    lv_rows = "".join(f"<tr><td>{ftin(z)}</td><td>{esc(', '.join(n))}</td></tr>" for z, n in sorted(lv.items()))
    step_rows = "".join(f"<tr><td>{ftin(d.ffl_abs + f.z0)} → {ftin(d.ffl_abs + f.z0 + (f.treads + 1) * f.riser)}</td><td>{f.treads + 1} risers of {f.riser*12:g}\", {f.treads} treads</td>"
                        f"<td>{'main stair' if not f.steps else 'steps'}</td></tr>" for f in d.flights)
    ans = "".join(f"<tr><td>{esc(a)}</td><td>{esc(b)}</td></tr>" for a, b in ANSWERS)
    cnt = ", ".join(f"{k}: {v}" for k, v in sorted(counts.items()))
    page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>DXF study: split-level court house</title><style>
:root{{--bg:#f7f3ec;--paper:#fffdf8;--ink:#2a2420;--mut:#7a6e63;--line:#d9cfc1;--terra:#b5562d}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,Segoe UI,sans-serif}}
main{{max-width:1150px;margin:0 auto;padding:20px 16px 60px}} h2{{border-left:5px solid var(--terra);padding-left:10px;margin-top:32px}}
.card{{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:12px 0;overflow-x:auto}}
svg{{max-width:100%;height:auto;display:block}} table{{border-collapse:collapse;width:100%;font-size:14px}} th,td{{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left}}
th{{color:var(--mut)}} a{{color:var(--terra)}} .mut{{color:var(--mut);font-size:13px}}
</style></head><body><main><p class="mut"><a href="../../index.html">← Farm house front page</a> · <a href="../../04_drawings/split_level_court/sheet.html">drawings of this option</a></p>
<h1>DXF study: split-level court house</h1>
<p>Read from <code>misc/farmhouse.dxf</code> (inches). Plot {ftin(pw)} × {ftin(ph)}, north up, road on the east. The house is drawn on a 5 ft grid.</p>
<div class="card">{"".join(o)}<p class="mut">Coloured by level: blue 1'6", green 2'6" and 3'0", red 4'6". Red text is the DXF's own level and UP notes. Lines read: {esc(cnt)}.</p></div>
<h2>1. Levels</h2><div class="card"><table><tr><th>Level above the garden</th><th>Spaces</th></tr>{lv_rows}</table>
<table><tr><th>Change</th><th>Risers</th><th></th></tr>{step_rows}</table></div>
<h2>2. Pavan's answers (2026-12-04)</h2><div class="card"><table>{ans}</table></div>
<h2>3. Measured plan</h2><div class="card">{plan(d, "ground")}</div>
</main></body></html>"""
    (HERE / "dxf_study.html").write_text(page, encoding="utf-8")
    print("Wrote dxf_study.html")


if __name__ == "__main__":
    main()
