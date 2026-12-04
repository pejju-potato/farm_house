# Design model

- `engine/` shared code: data classes (`model.py`), plans + sections (`render_svg.py`), 3D (`render_3d.py`), DXF (`render_dxf.py`), measured plans (`detail.py`), Revit scripts (`render_revit.py`), areas + cost (`report.py`).
- `variants/<name>/model.py` one design alternative each. The folder name is its id.
- `build.py` draws every variant into `../04_drawings/<variant>/` and refreshes the front page `../index.html`.

**New idea?** Copy `variants/hybrid` to `variants/my_idea`, change the title and rooms, run `python 03_design/build.py`.

Coordinates in feet: x west to east from the west wall, y south to north from the south wall, z above finished floor (plinth is 1'6" above the garden).
