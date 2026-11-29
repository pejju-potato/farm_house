"""DXF export (opens in AutoCAD, LibreCAD, SketchUp Pro, FreeCAD). Needs:  pip install ezdxf"""
from .model import KINDS


def write(design, path):
    try:
        import ezdxf
    except ImportError:
        return False
    doc = ezdxf.new("R2010", setup=True)
    doc.units = ezdxf.units.FT
    msp = doc.modelspace()
    colors = {"live": 30, "sleep": 190, "serv": 140, "store": 42, "stair": 8, "circ": 9,
              "veran": 52, "play": 50, "open": 3, "terr": 41}
    for k, c in colors.items():
        doc.layers.add(f"ROOM_{k.upper()}", color=c)
    doc.layers.add("TEXT", color=7)
    doc.layers.add("OUTLINE", color=7, lineweight=50)
    for i, (label, pick) in enumerate([("GROUND FLOOR", lambda r: not r.upper), ("UPPER LEVELS", lambda r: r.upper)]):
        ox = i * (design.width + 15)
        msp.add_text(f"{design.title} - {label}", height=1.0, dxfattribs={"layer": "TEXT"}).set_placement((ox, design.depth + 3))
        msp.add_lwpolyline([(ox, 0), (ox + design.width, 0), (ox + design.width, design.depth), (ox, design.depth)],
                           close=True, dxfattribs={"layer": "OUTLINE"})
        for r in design.rooms:
            if not pick(r):
                continue
            msp.add_lwpolyline([(ox + r.x0, r.y0), (ox + r.x1, r.y0), (ox + r.x1, r.y1), (ox + r.x0, r.y1)],
                               close=True, dxfattribs={"layer": f"ROOM_{r.kind.upper()}"})
            cx, cy = ox + (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            msp.add_text(r.name, height=0.6, dxfattribs={"layer": "TEXT"}).set_placement(
                (cx, cy + 0.4), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
            msp.add_text(f"{r.w:g}x{r.d:g} ft  FL {r.z:+g}", height=0.45, dxfattribs={"layer": "TEXT"}).set_placement(
                (cx, cy - 0.6), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    doc.saveas(path)
    return True
