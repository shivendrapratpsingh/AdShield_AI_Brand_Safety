"""
Flatten the ADS-16 benchmark corpus (folders of .xlsx files) into one CSV.

Usage:
    python data/build_ads16_csv.py "path/to/ADS16_Benchmark_part1/Corpus/Corpus" [--output data/raw/ads16_ads.csv]
"""
import argparse
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("corpus_path", help="the ADS-16 Corpus folder (contains one folder per ad)")
parser.add_argument("--output", default=os.path.join(HERE, "raw", "ads16_ads.csv"))
args = parser.parse_args()

ADS16_CORPUS_PATH = args.corpus_path
OUTPUT_CSV = args.output

rows = []

for folder in os.listdir(ADS16_CORPUS_PATH):
    folder_path = os.path.join(ADS16_CORPUS_PATH, folder)
    if os.path.isdir(folder_path):
        for file in os.listdir(folder_path):
            if file.endswith(".xlsx"):
                file_path = os.path.join(folder_path, file)
                try:
                    df = pd.read_excel(file_path, engine="openpyxl")
                    for col in df.columns:
                        # Extract only text-like cells
                        for value in df[col].dropna():
                            if isinstance(value, str) and len(value.strip()) > 5:
                                rows.append([folder, file, value.strip()])
                except Exception as e:
                    print(f"Error reading {file_path}: {e}")

# Save combined CSV
os.makedirs(os.path.dirname(OUTPUT_CSV), exist_ok=True)
df_out = pd.DataFrame(rows, columns=["ad_id", "source_file", "ad_text"])
df_out.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")

print("✅ ADS-16 Excel corpus extracted successfully")
print("Total text entries:", len(df_out))
