import argparse
import glob
import os
import re
import unicodedata

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--input", required=True)
ap.add_argument("--output", required=True)
ap.add_argument("--log", default="cleaning_log.csv")
ap.add_argument("--qa-dir")
ap.add_argument("--qa-repo")
ap.add_argument("--text-col", default="Text")
ap.add_argument("--label-col", default="Dialect")
ap.add_argument("--latin-threshold", type=float, default=0.5)
a = ap.parse_args()
T, L = a.text_col, a.label_col

TAGS = [r"\[[^\]]{1,40}\]", r"<[^>]{1,40}>", "♪+"]
URL = re.compile(r"https?://|www\.", re.I)
LATIN = re.compile(r"[A-Za-z]")
ARABIC = re.compile(r"[\u0600-\u06FF]")


def normalize(t):
    if pd.isna(t):
        return ""
    t = unicodedata.normalize("NFKC", str(t)).replace("ـ", "")
    t = re.sub(r"[\u0617-\u061A\u064B-\u0652]", "", t)
    return re.sub(r"\s+", " ", t).strip()


d = pd.read_csv(a.input, dtype=str, keep_default_na=False, encoding="utf-8-sig")
log = [dict(step="Input", removed=0, remaining=len(d))]


def done(name, before):
    log.append(dict(step=name, removed=before - len(d), remaining=len(d)))
    print(f"{name}: removed {before - len(d):,} | remaining {len(d):,}")


n = len(d)
for pat in TAGS:
    d[T] = d[T].str.replace(pat, " ", regex=True)
d[T] = d[T].str.replace(r"\s+", " ", regex=True).str.strip()
d["_n"] = d[T].map(normalize)
d = d[d["_n"] != ""]
done("Empty after tag removal", n)

n = len(d)
d = d.drop_duplicates(subset=["_n", L], keep="first")
done("Duplicates after tag removal", n)

if a.qa_dir or a.qa_repo:
    n = len(d)
    if a.qa_dir:
        parts = [pd.read_parquet(p) for p in sorted(glob.glob(os.path.join(a.qa_dir, "asala_qa", "*.parquet")))]
    else:
        from datasets import load_dataset
        ds = load_dataset(a.qa_repo, "asala_qa")
        parts = [ds[s].to_pandas() for s in ds]
    qa = {normalize(t) for p in parts for t in p["text"]}
    qa8 = {s for s in qa if len(s.split()) == 8}
    first = {s.split()[0] for s in qa8}

    def overlaps(s):
        if s in qa:
            return True
        w = s.split()
        return len(w) > 8 and any(w[i] in first and " ".join(w[i:i + 8]) in qa8 for i in range(len(w) - 7))

    d = d[~d["_n"].map(overlaps)]
    done("Overlap with ASALA-QA", n)
else:
    print("Overlap with ASALA-QA: skipped (no --qa-dir or --qa-repo)")

n = len(d)


def latin_share(s):
    x, y = len(LATIN.findall(s)), len(ARABIC.findall(s))
    return x / (x + y) if x + y else 0.0


bad = d[T].map(lambda s: bool(URL.search(s))) | d[T].map(latin_share).gt(a.latin_threshold)
d = d[~bad]
done("Mainly Latin script or containing URLs", n)

d.drop(columns=["_n"]).to_csv(a.output, index=False, encoding="utf-8-sig")
pd.DataFrame(log).to_csv(a.log, index=False)
w = d[T].str.split().str.len()
print(f"records {len(d):,} | tokens {int(w.sum()):,} | median length {w.median():.0f}")