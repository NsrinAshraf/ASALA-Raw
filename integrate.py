import argparse
import glob
import json
import os
import re

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--config", default="label_maps.json")
ap.add_argument("--data-dir", required=True)
ap.add_argument("--output", default="integrated.csv")
ap.add_argument("--audit", default="label_mapping_audit.csv")
a = ap.parse_args()

TARGETS = {"AEB", "ALG", "EGY", "GLF", "IRQ", "JRD", "LEV", "LYB", "MGH", "SUD", "YEM", "MSA", "GENERAL"}


def read(p):
    ext = os.path.splitext(p)[1].lower()
    if ext == ".tsv":
        return pd.read_csv(p, sep="\t", dtype=str, keep_default_na=False, on_bad_lines="skip")
    if ext == ".jsonl":
        return pd.read_json(p, lines=True, dtype=False)
    if ext == ".json":
        return pd.read_json(p, dtype=False)
    if ext == ".xlsx":
        return pd.read_excel(p, dtype=str)
    return pd.read_csv(p, dtype=str, keep_default_na=False, on_bad_lines="skip")


cfg = json.load(open(a.config, encoding="utf-8"))
frames, audit = [], []
for name, c in cfg.items():
    paths = sorted({p for pat in c["files"] for p in glob.glob(os.path.join(a.data_dir, pat), recursive=True)})
    if not paths:
        raise FileNotFoundError(f"{name}: no file matches {c['files']}")
    parts = []
    for p in paths:
        d = read(p)
        if c.get("label_from_filename"):
            m = re.search(c["label_from_filename"], os.path.basename(p))
            if not m:
                raise ValueError(f"{name}: no label in the file name {p}")
            d["_label"] = m.group(1)
        else:
            d["_label"] = d[c["label_col"]]
        parts.append(d[[c["text_col"], "_label"]].rename(columns={c["text_col"]: "Text"}))
    d = pd.concat(parts, ignore_index=True)
    d["_label"] = d["_label"].astype(str).str.strip()
    key = d["_label"].str.lower()
    rule = {k.strip().lower(): v.strip().upper() for k, v in c["map"].items()}
    drop = [x.strip().lower() for x in c.get("drop", [])]
    unknown = key[~key.isin(list(rule)) & ~key.isin(drop)]
    if len(unknown):
        raise ValueError(f"{name}: labels without a rule: {unknown.value_counts().to_dict()}")
    bad = set(rule.values()) - TARGETS
    if bad:
        raise ValueError(f"{name}: not a target label: {bad}")
    for lab, n in d["_label"].value_counts().items():
        audit.append(dict(source=name, original_label=lab, target=rule.get(lab.lower(), "DROPPED"), records=int(n)))
    keep = ~key.isin(drop)
    d = d[keep].copy()
    d["Dialect"] = key[keep].map(rule)
    d["Source"] = name
    d = d.rename(columns={"_label": "OrigLabel"})
    frames.append(d[["Text", "Dialect", "Source", "OrigLabel"]])
    print(f"{name}: {len(d):,} records from {len(paths)} file(s), {int((~keep).sum()):,} dropped")

out = pd.concat(frames, ignore_index=True)
out.to_csv(a.output, index=False, encoding="utf-8-sig")
pd.DataFrame(audit).to_csv(a.audit, index=False, encoding="utf-8-sig")
print("total:", f"{len(out):,}")
print(out["Dialect"].value_counts().to_string())