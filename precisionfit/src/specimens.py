"""One row per physical specimen. Never split the repeated measurements."""
from contextlib import closing
from math import isfinite
from numbers import Real
import re

import numpy as np
from openpyxl import load_workbook
import pandas as pd

FEATURES = ["taper_angle_deg", "wall_height_mm"]
TARGET = "mean_initial_force_n"
SHEET = re.compile(r"(\d+(?:\.\d+)?)°\s*(\d+(?:\.\d+)?)mm\s*P(\d+)")


def load_data(path):
    rows = []
    seen = set()
    # Read only column B. Reject formulas instead of treating absent caches as blanks.
    with closing(load_workbook(path, read_only=True, data_only=False)) as book:
        for sheet in book:
            match = SHEET.fullmatch(sheet.title.strip())
            if not match:
                raise ValueError(f"{sheet.title}: expected a name such as 2° 4mm P1")
            angle, height, identifier = match.groups()
            key = float(angle), float(height), int(identifier)
            if key[1] <= 0 or key in seen:
                raise ValueError(f"{sheet.title}: invalid height or duplicate specimen")
            seen.add(key)
            cells = sheet.iter_rows(min_col=2, max_col=2, values_only=True)
            if str(next(cells, (None,))[0]).strip() != "Initial":
                raise ValueError(f"{sheet.title}: expected Initial in B1")
            values = []
            for index, (value,) in enumerate(cells, 2):
                if value is None or (isinstance(value, str) and not value.strip()):
                    continue
                if isinstance(value, bool) or not isinstance(value, Real) or not isfinite(value):
                    raise ValueError(f"{sheet.title}!B{index}: expected a finite numeric reading")
                values.append(abs(value))
            if not values:
                raise ValueError(f"{sheet.title}: no initial readings")
            rows.append(dict(specimen=sheet.title, taper_angle_deg=key[0],
                             wall_height_mm=key[1], mean_initial_force_n=np.mean(values),
                             measurement_count=len(values)))
    return pd.DataFrame(rows)


def demo_data():
    """Invented response surface, independent of the private workbook."""
    rng = np.random.default_rng(42)
    rows = []
    for angle in (1, 3, 5, 7):
        for height in (2, 4, 6):
            for replicate in range(1, 4):
                center = 14 + 1.8 * height - 1.3 * angle + 0.18 * angle * height
                center += 2.8 * np.cos(angle) + rng.normal(0, 0.65)
                readings = rng.normal(center, 0.4, 5)
                rows.append(dict(specimen=f"{angle}° {height}mm P{replicate}",
                                 taper_angle_deg=angle, wall_height_mm=height,
                                 mean_initial_force_n=np.abs(readings).mean(),
                                 measurement_count=len(readings)))
    return pd.DataFrame(rows)
