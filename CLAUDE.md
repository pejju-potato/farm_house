# Farm house project: notes for Claude

Read `README.md` (site + folders) and `DECISIONS.md` (everything agreed) before any design work.

## Owner preferences
- Pavan prefers Python, code-generated drawings and visualizations, and simple language.
- Explain options simply, recommend one, and let Pavan decide. Log every decision in `DECISIONS.md` with the date.

## How this repo works
- `03_design/` holds the design as Python data (rooms, walls, levels, openings). It is the single source of truth.
- Scripts generate plans, sections, DXF and a browser 3D view into `04_drawings/`. Never hand-edit generated files.
- Frozen milestones go in `02_concept/vX.Y/` and get a git tag (`v0.1-concept`, `v0.2-plan`, ...). Never edit a frozen folder.
- Units: feet and inches. Plan convention: north up, road (east) on the right. x = west to east from the west wall, y = south to north from the south wall.

## Design rules so far
- Warm-humid coastal climate (Visakhapatnam region): shade first, cross and stack ventilation, cyclone-safe details (wind zone ~50 m/s).
- Parents' daily route (bedroom, bath, kitchen, living, entrance) stays on one level; playful levels go in family and kids' areas.
- Climate first, Vastu loosely. Budget ₹30–40 lakh → keep built area around 1,200–1,400 sq ft.
