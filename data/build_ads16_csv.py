import os
import pandas as pd

# CHANGE this path if needed (copy from Explorer address bar)
ADS16_CORPUS_PATH = r"C:\Users\Sriom\Downloads\archive (2)\ADS16_Benchmark_part1\ADS16_Benchmark_part1\Corpus\Corpus"

OUTPUT_CSV = "raw/ads16_ads.csv"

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
os.makedirs("raw", exist_ok=True)
df_out = pd.DataFrame(rows, columns=["ad_id", "source_file", "ad_text"])
df_out.to_csv(OUTPUT_CSV, index=False, encoding="utf-8")

print("✅ ADS-16 Excel corpus extracted successfully")
print("Total text entries:", len(df_out))
