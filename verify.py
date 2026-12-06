import argparse

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--log", default="cleaning_log.csv")
a = ap.parse_args()

EXPECTED = {
    "Empty after tag removal": (107, 2823975),
    "Duplicates after tag removal": (2346, 2821629),
    "Overlap with ASALA-QA": (399, 2821230),
    "Mainly Latin script or containing URLs": (580817, 2240413),
}
log = pd.read_csv(a.log).set_index("step")
for step, (rem, left) in EXPECTED.items():
    r, l = int(log.loc[step, "removed"]), int(log.loc[step, "remaining"])
    print(f"{'OK  ' if (r, l) == (rem, left) else 'DIFF'} {step}: removed {r:,} (paper {rem:,}) | remaining {l:,} (paper {left:,})")