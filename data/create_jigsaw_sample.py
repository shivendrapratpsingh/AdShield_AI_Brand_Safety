"""
Create the small Jigsaw sample used by the app.

Usage (from anywhere):
    python data/create_jigsaw_sample.py [--input data/raw/jigsaw_train.csv] [--rows 1000] [--toxic-only]

Download train.csv from the Kaggle "Jigsaw Unintended Bias in Toxicity
Classification" competition and save it as data/raw/jigsaw_train.csv.
"""
import argparse
import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("--input", default=os.path.join(HERE, "raw", "jigsaw_train.csv"))
parser.add_argument("--output", default=os.path.join(HERE, "samples", "jigsaw_sample.csv"))
parser.add_argument("--rows", type=int, default=1000)
parser.add_argument("--toxic-only", action="store_true",
                    help="sample only comments rated toxic (target >= 0.5)")
args = parser.parse_args()

# Load original Jigsaw dataset
df = pd.read_csv(args.input)

if args.toxic_only:
    df = df[df["target"] >= 0.5]

# Keep only text column
df = df[["comment_text"]].dropna()

# Take small sample for demo
sample = df.sample(min(args.rows, len(df)), random_state=42)

# Save sample
os.makedirs(os.path.dirname(args.output), exist_ok=True)
sample.to_csv(args.output, index=False)

print(f"✅ Jigsaw sample dataset created: {len(sample)} rows -> {args.output}")
