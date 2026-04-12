import pandas as pd

# Load original Jigsaw dataset
df = pd.read_csv("raw/jigsaw_train.csv")

# Keep only text column
df = df[["comment_text"]].dropna()

# Take small sample for demo
sample = df.sample(1000, random_state=42)

# Save sample
sample.to_csv("samples/jigsaw_sample.csv", index=False)

print("✅ Jigsaw sample dataset created")
