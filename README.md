# ASALA-Raw: construction scripts

ASALA-Raw is not distributed, because it contains text from third-party datasets whose licenses restrict redistribution.
These scripts document how it was built; each third-party source is available from its provider.

## Pipeline
| Step | Script | Records after |
|---|---|---|
| Integration and label mapping to 13 labels | integrate.py | 3,366,554 |
| Duplicates within each label (normalized text) | dedup.py | 2,824,082 |
| Tags removed, empty records dropped | clean.py | 2,823,975 |
| Duplicates after tag removal | clean.py | 2,821,629 |
| Overlap with ASALA-QA | clean.py | 2,821,230 |
| Mainly Latin script or containing URLs | clean.py | 2,240,413 |

## Run
    pip install pandas pyarrow datasets
    bash run_all.sh /path/to/the/downloaded/sources
Fill in label_maps.json first. The overlap step needs ASALA-QA (--qa-repo or --qa-dir).

## Expected output
- integrate.py: 3,366,554 records; label_mapping_audit.csv lists every original label and its target.
- dedup.py: 542,472 removed, 4 empty, 2,824,082 remain.
- cross_label.py: 17,523 texts under more than one label; 90.74% are AEB-MGH or JRD-LEV.
- clean.py: removed 107, 2,346, 399 and 580,817; final 2,240,413 records, 87.3 million tokens, median length 11 words.

## Sources
| Source | Records | Provider | License found |
|---|---|---|---|
| SMADC | 65,208 | Alshutayri and Atwell, WACL 2019 | not found |
| Shami | 66,245 | github.com/GU-CLASP/shami-corpus | Apache-2.0 |
| IADD | 129,597 | github.com/JihadZa/IADD | CC BY 4.0; combines DART, Shami, TSAC, PADIC, AOC |
| ArSarcasm | 10,547 | github.com/iabufarha/ArSarcasm | MIT; tweets |
| NADI | 30,957 | sites.google.com/view/nadi-shared-task | shared-task license; tweets |
| QADI | 540,590 | github.com/qcri/QADI | Apache-2.0; tweet IDs only |
| ASAD | 100,000 | arxiv.org/abs/2011.00578 | not found; tweets |
| GOOD.MA | 50,000 | Aftiss et al., WACL 2025 | not found |
| MSDA-MAC | 87,788 | msda.um6p.ma/msda_datasets | not found; tweets |
| MADAR | 88,200 | camel.abudhabi.nyu.edu/madar-parallel-corpus | non-commercial, internal research use |
| Dial2MSA | 8,000 | github.com/khered20/Dial2MSA-Verified | not found; tweets |
| arHateDataset | 34,107 | doi.org/10.1007/s43926-023-00030-9 | not found; tweets |
| PADIC | 41,600 | sourceforge.net/projects/padic | GPLv3 |
| North Levantine | 120,600 | hdl.handle.net/11234/1-5033 | CC BY-NC-SA 4.0 |
| Self-collected | 1,450,640 | not distributed | |
