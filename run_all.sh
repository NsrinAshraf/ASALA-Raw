set -e
python integrate.py --data-dir "$1" --output integrated.csv
python dedup.py --input integrated.csv --output deduplicated.csv
python cross_label.py --input deduplicated.csv
python clean.py --input deduplicated.csv --output ASALA_Raw_cleaned.csv
python verify.py
python stats.py --input ASALA_Raw_cleaned.csv