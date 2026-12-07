# Decision log

## 2026-11-28 · v0.1 concept
- **Concept:** Hybrid = A courtyard (Manduva) + B sunken living & play deck + C west buffer & roof vent.
- **Parents' bedroom:** ground floor.
- **Level ideas:** sunken living, mezzanine / play loft, split levels, double height + bridge, stepped terraces, raised thinnai / plinth.
- **Structure:** load-bearing walls + RCC bands.
- **Walls:** CSEB, rat-trap bond brick, lime or mud plaster.
- **Roofs:** clay tiles on rafters (main), filler slab (terraces), Madras terrace, CSEB vault (one feature at most). To narrow down.
- **Floors:** Kadapa stone.
- **Openings:** terracotta jaali, louvred timber shutters, 2'6"–3' chajja / verandah.
- **Water & energy:** rainwater harvesting, ~3 kW solar PV + solar water heater.
- **Budget:** ₹30–40 lakh → target about 1,200–1,400 sq ft built.
- **Vastu:** not strict; climate comes first.
- **Store:** 6 x 8 ft inside the house is enough, no separate shed.
- **Footprint:** 27 x 32 is not fixed; L-shape can be explored.

## Open
- Plot rotation from true north (assumed road runs exactly N–S).
- Site slope, trees, borewell, photos, layout plan (possibly a Suvarna Bhoomi layout).
- Setbacks to confirm with Panchayat / VMRDA.

## 2026-11-29 · Plot confirmed
- Our plot is the **south half of plot 28, layout B** of the Suvarna Bhoomi phase 2 layout (Tangudubilli, Anandapuram mandal): 60 ft E-W x 42'10½" N-S, 40 ft road on the east, neighbours on the other three sides. Details and the layout PDF in `01_site/`.
- The 27 x 32 ft footprint still fits, with 10½" spare north-south instead of 1 ft.

## 2026-11-29 · Site layout and zoning
- House turned east-west. Site layouts L1 (33 x 24) and L2 (37 x 24) go forward, L0 (27 x 32 north-south) is dropped. Setbacks N 3'3" and W 5 ft still to confirm with Panchayat / VMRDA.
- Zoning: entry and kitchen at the east (road), living and courtyard in the middle, baths and stair in a north service band.
- Parents' bedroom at the west, not the east: the east is the entrance, where a bedroom would be on show.
- Upper floor not over the west and middle; placement being decided (suggested: a strip along the north).

## 2026-12-03 · Revit tools
- Use both Revit servers with Claude: the Python server (`revit-python`) to build geometry, Autodesk's official server (`revit-autodesk`) for checks, views, sheets and schedules.
- Tool files and test models stay outside this repo, in `C:\Users\prajn\revit_mcp`.

## 2026-12-03 · New ground floor from the family's sketch
- The family prefers the new sketch over the hybrid and the L-shape. Ground floor first, then Revit. It is variant `skylight_court`; the measuring is in `02_concept/sketch_ground_floor/`.
- Assumed, to confirm: 24 x 37 ft house on the L2 layout, spaces 7, 8, 9 = common bath, wardrobe, parents' bath, flat floor between family and passage, ledge west of the prayer room.
- The hybrid and the L-shape stay in the repo for comparison.

## 2026-12-03 · Marked-up changes, built-up 22 x 30 ft
- Built-up can go down to 22 x 30 ft (660 sq ft on the ground). It is variant `skylight_court_compact`, read as 30 ft east-west x 22 ft north-south. The 37 x 24 version stays in `skylight_court` for comparison.
- Fully folding glass / wood shutters between the family room and the court.
- Metal floating staircase.
- No wall between the court and the entry side: a green pocket with plants, and the same folding door behind it.
- Breakfast counter against the south wall, doubling as dining for 6.
- Full-length sliding glass door from the family room to the south garden.
- Kitchen: 6 ft east window, stove on the east platform, sink and fridge placed as a working triangle.
- North wall of the court: double-height feature wall with terracotta jaali.
- Double height over the south part of the family room.
- Assumed, to confirm: west setback 8 ft (brief says 10), green pocket only beside the prayer lobby.
- Markup: `02_concept/sketch_ground_floor/markup_2026-12-03.png`.

## 2026-12-04 · Third ground floor option: axis-numbered sketch
- New option from the family's sketch with its own axes in feet: variant `south_dining_court`, measured in `02_concept/sketch_ground_floor_axes/`. The two skylight court variants stay for comparison.
- 34 x 24 ft main block plus a 4 ft kitchen bay towards the road: 809 sq ft on the ground floor. Kitchen and foyer on the road side, court in the middle, dining along the south garden, double-height stair hall and family room on the north, parents' bedroom, toilet and wardrobe at the west.
- Floor to floor 10 ft in this option, so the straight 12'6" stair works (16 risers of 7.5").
- Assumed, to confirm: road at the top of the sketch; one straight stair along the north wall; powder room door from the dining room; folding doors from the family room to the west garden; setbacks W 5 ft and E 17 ft.

## 2026-12-04 · Split levels from Pavan's DXF
- Pavan's DXF (`misc/farmhouse.dxf`, 5 ft grid) becomes variant `split_level_court`; reading and levels in `02_concept/split_level_dxf/`.
- Levels above the garden: foyer, kitchen and dining 1'6"; lounge 2'6"; internal raised court 3'0" with floor seating (Japanese style) on its side of the dining table, plain chairs on the other; family room, parents' bedroom, toilet and wardrobe 4'6". All risers 6".
- Upper floor is multilevel: 11' over the foyer and kitchen, 14' over the family room and bedroom (9'6" floor to floor each). The stair climbs from the family room (4'6") to 11'.
- Windows are not in the DXF; the ones drawn are proposals.
- Plan comments (2026-12-04): full-length glass on the south walls of the court and dining; 7 ft traditional wooden folding shutter between the bedroom and the raised court; wooden folding doors along the whole west wall of the family room; skylight over the foyer's green pocket; floating stair in structural steel or wood.
- Upper floor slabs (2026-12-04): only over the family and bedroom side (14') and the kitchen and foyer side (11'); no slab over the court, lounge and stair, which stay open.

## 2026-12-07 · Revit model in git
- The Revit model now lives in the repo as one file, `05_revit/farmhouse.rvt`, stored with Git LFS and updated in place; commit it only when a stage is agreed. It starts from `split_level_court.rvt` (4 Dec). Older Revit test files stay outside the repo in `C:\Users\prajn\revit_mcp\models`.
- Pavan's DXF now also has the first floor (`misc/farmhouse.dxf`, second plot, labelled FIRST FLOOR); the ground floor in it is unchanged.
