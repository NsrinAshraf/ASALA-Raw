import argparse
import re
import unicodedata

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--input", required=True)
ap.add_argument("--output", required=True)
ap.add_argument("--text-col", default="Text")
ap.add_argument("--label-col", default="Dialect")
a = ap.parse_args()


def normalize(t):
    if pd.isna(t):
        return ""
    t = unicodedata.normalize("NFKC", str(t)).replace("ـ", "")
    t = re.sub(r"[\u0617-\u061A\u064B-\u0652]", "", t)
    return re.sub(r"\s+", " ", t).strip()


df = pd.read_csv(a.input, dtype=str, keep_default_na=False, encoding="utf-8-sig")
df["_n"] = df[a.text_col].apply(normalize)
empty = df["_n"].eq("")
kept = df[~empty].drop_duplicates(subset=["_n", a.label_col], keep="first")
out = pd.concat([kept, df[empty]]).sort_index().reset_index(drop=True)
print(f"input {len(df):,} | empty {int(empty.sum())} | removed {len(df) - len(out):,} | output {len(out):,}")
print(out[a.label_col].value_counts().sort_index().to_string())
out.drop(columns=["_n"]).to_csv(a.output, index=False, encoding="utf-8-sig")