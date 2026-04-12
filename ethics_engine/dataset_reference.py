import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os

# Absolute path handling
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
JIGSAW_PATH = os.path.join(BASE_DIR, "data", "samples", "jigsaw_sample.csv")

# Load Jigsaw dataset
jigsaw_df = pd.read_csv(JIGSAW_PATH)

texts = jigsaw_df["comment_text"].astype(str).tolist()

# TF-IDF vectorizer
vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=3000
)

jigsaw_vectors = vectorizer.fit_transform(texts)

def jigsaw_similarity(input_text: str) -> float:
    """
    Compute similarity between input text and Jigsaw dataset
    """
    if not input_text.strip():
        return 0.0

    input_vec = vectorizer.transform([input_text])
    similarities = cosine_similarity(input_vec, jigsaw_vectors)

    return round(float(similarities.max()), 2)
