import argparse
import re
import unicodedata

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--input", required=True)
ap.add_argument("--text-col", default="Text")
ap.add_argument("--label-col", default="Dialect")
a = ap.parse_args()


def normalize(t):
    if pd.isna(t):
        return ""
    t = unicodedata.normalize("NFKC", str(t)).replace("ـ", "")
    t = re.sub(r"[\u0617-\u061A\u064B-\u0652]", "", t)
    return re.sub(r"\s+", " ", t).strip()


d = pd.read_csv(a.input, dtype=str, keep_default_na=False, encoding="utf-8-sig")
d[a.label_col] = d[a.label_col].str.strip().str.upper()
d["_n"] = d[a.text_col].apply(normalize)
d = d[d["_n"] != ""].drop_duplicates(subset=["_n", a.label_col])
combos = d.groupby("_n")[a.label_col].agg(lambda s: tuple(sorted(set(s))))
multi = combos[combos.map(len) > 1]
pairs = {("AEB", "MGH"), ("JRD", "LEV")}
print("texts under more than one label:", len(multi))
print(multi.value_counts().head(10).to_string())
print("share in AEB-MGH and JRD-LEV: %.2f%%" % (100 * multi.map(lambda x: x in pairs).mean()))