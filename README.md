# Farm house, Anandapuram

A low-carbon, vernacular farm house for Pavan's parents, and a retreat for the wider family.

## Site
- Anandapuram, Gidijala road (near Visakhapatnam, AP). Plot 43 x 60 ft, east facing, road on the east.
- Setbacks in the brief: E 22, N 5, S 5, W 10 ft (still to confirm). The newer options assume W 5 ft and a smaller front strip; each option's sheet says which.
- Current lead option: **split-level court house** (`split_level_court`), from Pavan's DXF in `misc/`. Earlier options stay for comparison.
- Warm-humid coastal climate, cyclone wind zone, hills around.

## Start here
Open **`index.html`** in this folder: all design variants compared, the 3D model, concept studies and decisions.

## Folders
| Folder | What goes in it |
|---|---|
| `00_brief/` | `project.py`: plot, setbacks, climate, budget, cost rates. The ONE place for project facts |
| `01_site/` | sketch, site photos, survey, layout plan |
| `02_concept/` | concept studies, one named folder each (e.g. `site_and_options/`) |
| `03_design/` | the design in Python: `engine/` (shared code) + `variants/<name>/model.py` (one folder per idea) |
| `04_drawings/` | generated, never hand-edited: `<variant>/sheet.html` + plans, sections, DXF; `model3d.html` |
| `05_cost/` | cost estimates |
| `misc/` | Pavan's working CAD files (`farmhouse.dxf` / `.dwg`), read by `02_concept/split_level_dxf/` |

## How we work
- **One idea = one variant** folder in `03_design/variants/`. Its drawings appear in `04_drawings/<name>/`.
- **Improving an idea** = edit its folder. Git keeps the history.
- **A fact changes** (setback, budget, plot angle) = edit `00_brief/project.py`, rebuild. Concepts and designs both read it.
- **Concept correction** = edit that concept folder in place. A new topic = a new named concept folder.
- **Staying in sync** = each variant has `checked="date"`. If its concept or the brief changes later, `index.html` shows a ⚠ until you review it and update the date.
- **Important day** (architect meeting, approval) = git tag, e.g. `v0.2`.
- Work happens locally first; it is pushed to GitHub only after review.

## Bookmarks (git tags)
| Tag | What |
|---|---|
| `v0.1-concept` | First study: site, climate, sun, wind, options A/B/C, materials (`02_concept/site_and_options/`) |

See `DECISIONS.md` for everything agreed so far.

## Revit
Each measured option also writes Revit scripts (`04_drawings/<variant>/revit_ground.py`, `revit_stair.py`) that build it through the `revit-python` MCP server. The Revit files themselves live outside this repo, in `C:\Users\prajn\revit_mcp\models\` (see `DECISIONS.md`, 2026-12-03).

## Rebuild the drawings
```
python 03_design/build.py    # redraw every variant, the 3D model and index.html
pip install ezdxf            # once, for the DXF export
```
