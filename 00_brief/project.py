"""
Project facts: the ONE place for site, climate and budget numbers.

Both the concept studies (02_concept) and the design engine (03_design) read
from this file, so a correction here flows into everything on the next build:

    python 03_design/build.py
    python 02_concept/site_and_options/gen_farmhouse_options.py

Change a number here -> rebuild -> every page and drawing is updated.
"""

# ------------------------------------------------------------------ site
LAT, LON, TZ = 17.8916, 83.2604, 5.5   # Suvarna Bhoomi layout, Tangudubilli (plus code V7R6+J4X)
PLOT_EW, PLOT_NS = 60, 42.875           # ft; south half of plot 28, layout B: 42'10.5" frontage on the east road (01_site/README.md)
SETBACKS = dict(E=22, N=5, S=5, W=10)   # ft, as given (confirm with Panchayat / VMRDA)
ROAD_SIDE = "E"
PLOT_ROTATION_DEG = 0                   # road assumed exactly N-S; update after a compass reading

# ------------------------------------------------------------------ brief
FOOTPRINT_EW, FOOTPRINT_NS = 27, 32     # starting footprint from the sketch (not fixed)
BUDGET_LAKH = (30, 40)
TARGET_AREA_SQFT = (1200, 1400)

# ------------------------------------------------------------------ climate (approx. IMD normals, Visakhapatnam)
TMAX = [28.9, 31.1, 33.4, 34.6, 35.4, 34.0, 32.0, 32.2, 32.1, 31.4, 30.0, 28.6]
TMIN = [18.2, 20.2, 23.3, 26.0, 27.5, 27.2, 26.0, 26.0, 25.6, 24.3, 21.4, 18.6]
RAIN = [8, 12, 9, 21, 64, 103, 140, 150, 185, 255, 85, 15]
RH = [72, 71, 73, 74, 72, 73, 76, 77, 79, 77, 72, 70]

# ------------------------------------------------------------------ cost assumptions (2026, rule of thumb)
RATE_LOW, RATE_HIGH = 2400, 3000        # Rs per sq ft built-up, load-bearing CSEB/brick, tile + filler-slab roofs
EXTRAS = [  # (item, low, high) in lakh
    ("Compound wall, gate, parking paving", 2.0, 3.0),
    ("Rainwater tank + recharge pit", 0.8, 1.2),
    ("Solar PV 3 kW + solar water heater", 2.0, 2.5),
    ("Borewell, pump, septic / reed bed", 1.5, 2.5),
    ("Approvals, structural design, supervision", 1.0, 2.0),
]
