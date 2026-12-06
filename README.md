# AdShield – AI Brand Safety

Upload an advertisement poster; AdShield reads its text with OCR, scores it for
harmful or biased language with an AI model, compares it against the Jigsaw
toxicity dataset, and suggests a brand-safe rewrite when the ad is unsafe.

See `docs/AdShield_Project_Explained.pdf` for a full explanation.

## Setup

1. **Python 3.10+**

2. **Tesseract OCR** (the engine that reads text from images)
   - Windows: install from https://github.com/UB-Mannheim/tesseract/wiki (default folder is fine)
   - macOS: `brew install tesseract`
   - Ubuntu/Debian: `sudo apt-get install tesseract-ocr`

   The app finds Tesseract automatically. If it is installed somewhere unusual,
   set `TESSERACT_CMD` to the full path of the executable.

3. **Python packages**

   ```bash
   python -m venv venv
   # Windows: venv\Scripts\activate    macOS/Linux: source venv/bin/activate
   pip install -r requirements.txt
   ```

## Run

From the project folder:

```bash
streamlit run app/app.py
```

The browser opens at http://localhost:8501. The first start downloads the
`unitary/unbiased-toxic-roberta` model (about 500 MB), so it needs internet and
takes a minute; later starts use the local cache.

## Project layout

| Path | Role |
|------|------|
| `app/app.py` | Streamlit web app |
| `preprocessing/ocr_extractor.py` | Image clean-up + Tesseract OCR |
| `ethics_engine/inference.py` | Toxicity verdict (RoBERTa) |
| `ethics_engine/dataset_reference.py` | TF-IDF similarity to the Jigsaw sample |
| `rewrite_engine/rewrite_logic.py` | Rule-based brand-safe rewrite |
| `data/samples/jigsaw_sample.csv` | Jigsaw sample used at runtime |
| `data/create_jigsaw_sample.py`, `data/build_ads16_csv.py` | Dataset preparation scripts |
