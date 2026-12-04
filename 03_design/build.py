"""
Build every drawing for every design variant.

    python 03_design/build.py

Writes:
    index.html                         front page: all variants compared, decisions, links
    04_drawings/<variant>/sheet.html   one sheet per variant: plans, sections, areas, cost
    04_drawings/<variant>/*.svg|dxf|csv
    04_drawings/model3d.html           3D model of all variants, with sun

Variants are discovered automatically: every folder in 03_design/variants/ with a model.py.
New idea: copy a variant folder, rename it, edit its rooms, run this script.
History is kept by git; important days are bookmarked with git tags (v0.2, v0.3 ...).
Only the standard library is needed; DXF export also needs:  pip install ezdxf
"""
import csv, html, importlib.util, shutil, sys, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from engine import render_svg, render_3d, render_dxf, render_revit, report   # noqa: E402
from engine.model import (EXTRAS, RATE_LOW, RATE_HIGH, SETBACKS, PLOT_EW, PLOT_NS,  # noqa: E402
                          BUDGET_LAKH, TARGET_AREA_SQFT)
import subprocess  # noqa: E402


def last_changed(folder):
    """Date (YYYY-MM-DD) a folder last changed: today if it has uncommitted edits, else its last git commit."""
    rel = folder.relative_to(ROOT).as_posix()
    try:
        dirty = subprocess.run(["git", "status", "--porcelain", "--", rel], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
        if dirty:
            return datetime.date.today().isoformat()
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", rel], cwd=ROOT, capture_output=True, text=True, timeout=20).stdout.strip()
        if out:
            return out
    except (OSError, subprocess.SubprocessError):
        pass
    mt = max((p.stat().st_mtime for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts), default=0)
    return datetime.date.fromtimestamp(mt).isoformat()


def checks(d, tot, c):
    """Warnings shown on the front page and the variant sheet."""
    w = []
    sb = d.setbacks or SETBACKS
    maxw = PLOT_EW - sb["E"] - sb["W"]
    maxd = PLOT_NS - sb["N"] - sb["S"]
    if d.setbacks and d.setbacks != SETBACKS:
        fmt = lambda s: ", ".join(f"{k} {render_svg.ftin(s[k])}" for k in "ENSW")
        w.append(f"Assumes setbacks {fmt(sb)}, not the brief's {fmt(SETBACKS)}. Confirm with the Panchayat / VMRDA.")
    if d.width > maxw or d.depth > maxd:
        w.append(f"Does not fit the setbacks: house {d.width:g} x {d.depth:g} ft, allowed {maxw:g} x {maxd:g} ft.")
    srcs = [("00_brief", ROOT / "00_brief")] + [(cname, ROOT / "02_concept" / cname) for cname, _ in d.based_on]
    for name, folder in srcs:
        if not folder.exists():
            w.append(f"Based on '{name}', but 02_concept/{name} does not exist.")
            continue
        changed = last_changed(folder)
        if not d.checked or changed > d.checked:
            w.append(f"'{name}' changed on {changed}, after this variant was last checked ({d.checked or 'never'}). "
                     f"Review it, then set checked=\"{changed}\" in its model.py.")
    if tot["total"] > TARGET_AREA_SQFT[1]:
        w.append(f"Built-up {tot['total']:.0f} sq ft is above the {TARGET_AREA_SQFT[1]} sq ft target.")
    if c["tot_lo"] > BUDGET_LAKH[1] or c["tot_hi"] > BUDGET_LAKH[1]:
        w.append(f"Rough cost ₹{c['tot_lo']:.0f}–{c['tot_hi']:.0f} L goes over the ₹{BUDGET_LAKH[0]}–{BUDGET_LAKH[1]} L budget.")
    return w


def warn_html(ws):
    return "".join(f'<div class="warn">⚠ {esc(x)}</div>' for x in ws) or '<div class="okk">✓ Up to date with its concept and the brief, fits setbacks, area and budget.</div>'

ORDER = ["split_level_court", "south_dining_court", "skylight_court_compact", "skylight_court", "hybrid"]   # variants listed first; the rest follow alphabetically


def load_variants():
    out = []
    for p in sorted((HERE / "variants").glob("*/model.py")):
        spec = importlib.util.spec_from_file_location(f"variant_{p.parent.name}", p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        d = m.DESIGN
        d.key = p.parent.name       # folder name is the id
        out.append(d)
    out.sort(key=lambda d: (ORDER.index(d.key) if d.key in ORDER else 99, d.key))
    return out


def esc(s):
    return html.escape(str(s))


def concept_page(name):
    """The HTML page of a concept folder (relative to 02_concept)."""
    pages = sorted((ROOT / "02_concept" / name).glob("*.html"))
    main_page = [p for p in pages if p.name == "farmhouse_design_options.html"] or [p for p in pages if "template" not in p.name]
    return f"{name}/{main_page[0].name}" if main_page else name


CSS = """
:root{--bg:#f7f3ec;--paper:#fffdf8;--ink:#2a2420;--mut:#7a6e63;--line:#d9cfc1;--terra:#b5562d;--leaf:#4f7a45}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,Segoe UI,sans-serif}
main{max-width:1200px;margin:0 auto;padding:20px 16px 60px} h1{margin:6px 0} h2{border-left:5px solid var(--terra);padding-left:10px;margin-top:34px}
.card{background:var(--paper);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:12px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:14px}
svg{max-width:100%;height:auto;display:block} table{border-collapse:collapse;width:100%;font-size:14px}
th,td{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left} th{color:var(--mut)} td.n{text-align:right}
.mut{color:var(--mut);font-size:13px} .warn{border-left:4px solid #d99a1b;background:#fbf1dc;padding:6px 10px;border-radius:6px;margin:6px 0;font-size:14px} .okk{border-left:4px solid var(--leaf);background:#e8f1e3;padding:6px 10px;border-radius:6px;margin:6px 0;font-size:14px} a{color:var(--terra)} .btn{display:inline-block;background:var(--terra);color:#fff;padding:8px 14px;border-radius:10px;text-decoration:none;margin:4px 6px 4px 0}
nav a{margin-right:14px} .tag{display:inline-block;border:1px solid var(--leaf);color:var(--leaf);border-radius:999px;padding:0 8px;font-size:12px}
"""


def variant_section(d, rows, tot, c, files):
    rt = "".join(f"<tr><td>{esc(r['name'])}</td><td>{r['floor']}</td><td class=n>{r['level']:+g}</td><td class=n>{r['w']:g} × {r['d']:g}</td>"
                 f"<td class=n>{r['area'] or '—'}</td></tr>" for r in rows)
    notes = "".join(f"<li>{esc(n)}</li>" for n in d.notes)
    based = " · ".join(f'<a href="../../02_concept/{concept_page(c)}">{esc(c.replace("_", " "))}</a> ({esc(w)})' for c, w in d.based_on)
    return f"""
<section id="{d.key}">
<h2>{esc(d.title)}</h2>
<p>{esc(d.summary)}</p>{f'<p class="mut">Based on concept: {based}</p>' if based else ''}<ul>{notes}</ul>
<p><a class="btn" href="../model3d.html">Open 3D model</a>
<a href="plan_ground.svg">ground plan SVG</a> · <a href="plan_upper.svg">upper plan SVG</a> ·
<a href="section_A.svg">section A</a> · <a href="section_B.svg">section B</a> ·
{'<a href="revit_ground.py">Revit script</a> · ' if d.plan_walls else ''}{'<a href="plans.dxf">DXF for AutoCAD</a> · ' if files.get('dxf') else ''}<a href="areas.csv">areas CSV</a></p>
<div class="grid"><div class="card">{files['g']}</div><div class="card">{files['u']}</div></div>
<div class="card">{files['sa']}</div><div class="card">{files['sb']}</div>
<div class="grid">
<div class="card"><h3>Areas</h3><table><tr><th>Space</th><th>Floor</th><th>Level ft</th><th>Size ft</th><th>Sq ft</th></tr>{rt}</table>
<p><b>Ground {tot['ground']:.0f} + upper {tot['upper']:.0f} = {tot['total']:.0f} sq ft built-up</b>, plus {tot['open']:.0f} sq ft of courtyard and terrace (not counted).</p></div>
<div class="card"><h3>Rough cost</h3>
<table><tr><td>Building, {tot['total']:.0f} sq ft × ₹{RATE_LOW:,}–{RATE_HIGH:,}</td><td class=n>₹{c['build_lo']:.1f}–{c['build_hi']:.1f} L</td></tr>
{''.join(f'<tr><td>{esc(e[0])}</td><td class=n>₹{e[1]:g}–{e[2]:g} L</td></tr>' for e in EXTRAS)}
<tr><th>Total (excluding land, furniture, interiors)</th><th class=n>₹{c['tot_lo']:.1f}–{c['tot_hi']:.1f} L</th></tr></table>
<p class="mut">Rule-of-thumb rates for load-bearing CSEB / brick with clay-tile and filler-slab roofs in coastal AP, 2026. Not a quote: a local contractor's BOQ in v0.4 will replace this.</p></div>
</div></section>"""


def page(title, body, home):
    return (f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><style>{CSS}</style></head><body><main>
<nav class="mut"><a href="{home}">← Farm house front page</a></nav>{body}</main></body></html>""")


def main():
    designs = load_variants()
    out = ROOT / "04_drawings"
    out.mkdir(exist_ok=True)
    for p in out.iterdir():            # drawings are always regenerated from the models
        if p.is_dir():
            shutil.rmtree(p)
        elif p.name != "README.md":
            p.unlink()
    summary = []
    stamp = datetime.date.today().isoformat()
    for d in designs:
        if d.setbacks is None:          # a variant with its own setbacks also says where it sits
            d.site_offset = (SETBACKS["W"], SETBACKS["S"])
        vd = out / d.key
        vd.mkdir()
        files = {"g": render_svg.plan(d, "ground"), "u": render_svg.plan(d, "upper")}
        (vd / "plan_ground.svg").write_text(files["g"], encoding="utf-8")
        (vd / "plan_upper.svg").write_text(files["u"], encoding="utf-8")
        for key, (lab, axis, cpos) in zip(("sa", "sb"), render_svg.design_cuts(d)):
            files[key] = render_svg.section(d, lab, axis, cpos)
            (vd / f"section_{lab}.svg").write_text(files[key], encoding="utf-8")
        files["dxf"] = render_dxf.write(d, str(vd / "plans.dxf"))
        if d.plan_walls:
            render_revit.write(d, vd)
        rows, tot = report.areas(d)
        with open(vd / "areas.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        c = report.cost(tot["total"])
        ws = checks(d, tot, c)
        summary.append((d, tot, c, ws))
        body = (f'<p class="mut">Variant <code>{d.key}</code> · generated {stamp} from <code>03_design/variants/{d.key}/model.py</code> · feet, north up, road on the right</p>'
                + '<div class="card"><h3>Checks</h3>' + warn_html(ws) + '</div>'
                + variant_section(d, rows, tot, c, files))
        (vd / "sheet.html").write_text(page(d.title, body, "../../index.html"), encoding="utf-8")
    (out / "model3d.html").write_text(render_3d.page(designs), encoding="utf-8")
    write_front(designs, summary, stamp)
    print(f"Built {len(designs)} variant(s): " + ", ".join(d.key for d in designs))


def write_front(designs, summary, stamp):
    """index.html at the repo root: the one front page."""
    concepts = sorted(p.name for p in (ROOT / "02_concept").iterdir() if p.is_dir())
    dec = (ROOT / "DECISIONS.md").read_text(encoding="utf-8") if (ROOT / "DECISIONS.md").exists() else ""
    dec_html = []
    for ln in dec.splitlines():
        t = esc(ln).replace("**", "")
        if ln.startswith("## "):
            dec_html.append(f"<h3>{t[3:]}</h3>")
        elif ln.startswith("- "):
            dec_html.append(f"<li>{t[2:]}</li>")
    rows = "".join(f"<tr><td><a href='04_drawings/{d.key}/sheet.html'><b>{esc(d.title)}</b></a><br><span class=mut>{esc(d.summary)}</span></td>"
                   f"<td class=n>{t['ground']:.0f}</td><td class=n>{t['upper']:.0f}</td><td class=n><b>{t['total']:.0f}</b></td>"
                   f"<td class=n>₹{c['tot_lo']:.0f}–{c['tot_hi']:.0f} L</td></tr>"
                   f"<tr><td colspan=5>{warn_html(ws)}</td></tr>" for d, t, c, ws in summary)
    body = f"""<h1>Farm house, Anandapuram</h1>
<p>A low-carbon, vernacular home for Pavan's parents and a retreat for the family. Plot 43 × 60 ft, east-facing, warm-humid coastal climate.</p>
<div class="card"><h3>Design variants</h3>
<table><tr><th>Variant (click to open its drawings)</th><th>Ground sq ft</th><th>Upper sq ft</th><th>Total</th><th>Rough cost</th></tr>{rows}</table>
<p><a class="btn" href="04_drawings/model3d.html">Open the 3D model (all variants, with sun)</a></p>
<p class="mut">Updated {stamp}. Budget target ₹30–40 L. Costs are rule-of-thumb, not quotes.</p></div>
<div class="card"><h3>Concept studies → the variants that came from them</h3><ul>{''.join(f'<li><a href="02_concept/{concept_page(v)}">{esc(v.replace("_", " "))}</a> → ' + (", ".join(f'<a href="04_drawings/{d.key}/sheet.html">{esc(d.key)}</a>' for d in designs if any(cn == v for cn, _ in d.based_on)) or "no variants yet") + '</li>' for v in concepts)}</ul>
<p class="mut">Concept studies are research (site, climate, options) and are never edited. Variants are designs; each one says which concept it came from in its <code>model.py</code>.</p></div>
<div class="card"><h3>Decisions so far</h3><ul>{''.join(dec_html)}</ul><p class="mut">From DECISIONS.md</p></div>
<div class="card"><h3>How this folder works</h3><ul>
<li><b>One idea = one variant</b>: <code>03_design/variants/&lt;name&gt;/model.py</code>. Its drawings appear in <code>04_drawings/&lt;name&gt;/</code>.</li>
<li><b>New idea</b>: copy a variant folder, rename it, edit it, run <code>python 03_design/build.py</code>.</li>
<li><b>Project facts</b> (plot, setbacks, climate, budget, rates) live in one file, <code>00_brief/project.py</code>, read by both the concept studies and the design.</li>
<li><b>Concept corrections</b> are made in the same concept folder. New topics get a new named folder.</li>
<li><b>Staying in sync</b>: each variant records the date it was last checked. If its concept or the brief changes later, a ⚠ appears here until it is reviewed.</li>
<li><b>History</b> is kept by git. Important days are bookmarked with git tags (v0.2, v0.3 ...).</li></ul></div>"""
    (ROOT / "index.html").write_text(page("Farm House", body, "index.html").replace('<nav class="mut"><a href="index.html">← Farm house front page</a></nav>', ""), encoding="utf-8")


if __name__ == "__main__":
    main()
