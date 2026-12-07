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

## 2026-12-07 · First floor, roofs and shaft
- First floor from Pavan's DXF (FIRST FLOOR plot): west part at 14' (bedroom, bath, lobby, lounge), east part at 11' (a room and a covered sit-out), joined by 6 steps of 6" and a bridge. It reaches 5 ft further south than the ground floor (cantilever, needs beams) with 2 ft planter balconies behind a 3 ft parapet.
- Roofs: flat on both sides at 23'6" (9'6" above the 14' floor), sustainable and budget friendly: filler slab (clay pots in RCC) with lime-brick weathering tiles, 3 ft parapets, usable roof terrace reached by a spiral stair from the 11' sit-out.
- Ventilation shaft over the open middle (court, lounge void, stair), 4 ft above the roof to 27'6" (14' + 9'6" + 4'): terracotta jaali on all four sides and a glass top.
- West part at 14' (Pavan, 7 Dec): the lounge is an open terrace sit-out, no walls on three sides, only the roof over it (3 ft parapet).
- East part at 11' (Pavan, 7 Dec): south of the sliding doors is a covered roof terrace with open sides (3 ft parapet, walls only up to the sliding doors); north of them a room.
- Assumed, to confirm: the 4 steps at x 40–44 in the DXF are the entrance steps below; one shaft over the whole middle.

## 2026-12-07 · Pitched roof over the shaft
- Pavan (comment on the 3D): a pitched roof with a connection between both roof terraces, right over the first-floor steps.
- Read as: the shaft's glass top becomes a clay-tile gable roof (eaves 27'6", ridge 31'6") whose ridge runs east-west over the first-floor steps; under the ridge a 3 ft roof walkway with railings joins the west and east roof terraces at 23'6" (about 7'3" headroom). The shaft's west and east jaali walls open for the walkway.
- Open: gable ends are left open for air (could take jaali); glass tiles in the slopes could bring back some top light to the court.

## 2026-12-07 · Mezzanine over the upper room
- Pavan: the hatch in the first-floor DXF is a mezzanine 6 ft above the first-floor slab; the steps beside the skylight lead to it.
- Built as: mezzanine at 17' (11' + 6') over the north part of the upper room (x 25-39, y 15-22.5, less the stair well), railings on its open edges, and 12 steep steps of 6" (a ship-ladder, 3'4" run) beside the foyer skylight. The room's east window drops under the mezzanine and a second window lights the mezzanine.
- Open: about 5'6" clear under it and 6' over it; a normal stair would need about 10 ft of run.

## 2026-12-07 · Shaft roof slopes east and west, with glass and jaali
- Pavan: slope the pitched roof towards east and west, and add jaali and glass at its top.
- Built as: ridge north-south at 34' over the middle, clay tiles at the eaves, a 4 ft glass band along the ridge (sloped glazing), terracotta jaali in the north and south gables.
- Because the eaves now sit over the roof walkway's ends, the shaft walls rise to 31'6" (8 ft above the roof, was 4 ft) to keep about 7'3" headroom on the walkway. To confirm with Pavan.

## 2026-12-07 · Full-length glass over the court
- Pavan: the first-floor wall over the court gets the same full-length glass as the court and dining below (8'6" wide, from 14' up to 1 ft under the roof slab).

## 2026-12-08 · Observatory glass on the east wall
- Pavan: huge windows, almost end to end, like an observatory, above and below the mezzanine. The upper room's east wall now has two glass bands 11'3" wide (6" from each end): 1 ft above the 11' floor to just under the mezzanine, and 1 ft above the mezzanine to 1 ft under the roof slab. They replace the two small east windows. Generator: openings over the same span now stack.
- To think about: this wall faces the road and the morning sun; a chajja or blinds may help with glare and privacy.

## 2026-12-08 · Court's north wall: jaali and glass, double height
- Pavan: the court's north wall gets terracotta and glass jaali for privacy and ventilation, double height. Built as an 8'6" wide terracotta jaali from the lounge floor to the 14' level (replaces the lounge north window), and glass above it up to 1 ft under the roof slab.

## 2026-12-08 · Shaft stays 4 ft; no roof walkway
- Pavan: "4 ft". The shaft walls go back to 4 ft above the roof (eaves 27'6", ridge 30'), keeping the east/west slopes, glass band and jaali gables. The roof walkway between the two roof terraces is dropped (no headroom under 4 ft eaves).
- Open: the spiral stair reaches only the east roof; the west roof terrace has no way up yet.
