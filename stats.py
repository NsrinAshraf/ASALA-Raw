import argparse
from collections import Counter
from math import log2

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--input", required=True)
ap.add_argument("--text-col", default="Text")
ap.add_argument("--label-col", default="Dialect")
a = ap.parse_args()

d = pd.read_csv(a.input, dtype=str, keep_default_na=False, encoding="utf-8-sig")
n = len(d)


def lexical(texts):
    c, total = Counter(), 0
    for t in texts:
        tok = str(t).split()
        c.update(tok)
        total += len(tok)
    ent = -sum(v / total * log2(v / total) for v in c.values()) if total else 0.0
    return total, len(c), (len(c) / total if total else 0.0), ent


rows = []
for lab, g in d.groupby(a.label_col):
    tot, uni, ttr, ent = lexical(g[a.text_col])
    rows.append(dict(label=lab, records=len(g), percent=round(100 * len(g) / n, 2), tokens=tot, unique=uni, ttr=round(ttr, 6), entropy=round(ent, 5)))
print(pd.DataFrame(rows).to_string(index=False))
tot, uni, ttr, ent = lexical(d[a.text_col])
print(f"records {n:,} | tokens {tot:,} | unique {uni:,} | TTR {ttr:.6f} | entropy {ent:.5f}")