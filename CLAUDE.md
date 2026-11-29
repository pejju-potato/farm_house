# Farm house project: notes for Claude

Read `README.md` (site + folders) and `DECISIONS.md` (everything agreed) before any design work.

## Owner preferences
- Pavan prefers Python, code-generated drawings and visualizations, and simple language.
- Explain options simply, recommend one, and let Pavan decide. Log every decision in `DECISIONS.md` with the date.

## How this repo works
- Work locally first in R:\pejju_ws\farm_house; commit and push only when Pavan says the work is good.
- One idea = one variant: `03_design/variants/<name>/model.py` (Python data); `03_design/engine/` is shared code. Name variants by what they are, never v1/v2.
- `python 03_design/build.py` regenerates `index.html` (front page), `04_drawings/<variant>/` (sheet.html, SVG plans/sections, DXF, areas CSV) and `04_drawings/model3d.html`. Never hand-edit generated files.
- History is git; important days get a git tag (`v0.2`, ...). No version-numbered folders.
- `00_brief/project.py` is the single source for plot, setbacks, climate, budget and cost rates; concept generators and the design engine both import it.
- `02_concept/<name>/` holds named concept studies (`site_and_options/` = the first options page). Corrections are made in place; new topics get a new folder.
- Each variant has `based_on=[(concept, what)]` and `checked="YYYY-MM-DD"`. build.py flags a variant when its concept or 00_brief changed after that date. After reviewing a flagged variant against the change, update `checked`.
- Units: feet and inches. Plan convention: north up, road (east) on the right. x = west to east from the west wall, y = south to north from the south wall.

## Design rules so far
- Warm-humid coastal climate (Visakhapatnam region): shade first, cross and stack ventilation, cyclone-safe details (wind zone ~50 m/s).
- Parents' daily route (bedroom, bath, kitchen, living, entrance) stays on one level; playful levels go in family and kids' areas.
- Climate first, Vastu loosely. Budget ₹30–40 lakh → keep built area around 1,200–1,400 sq ft.
