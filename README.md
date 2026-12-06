# AdShield – AI Brand Safety

Give AdShield an advertisement poster (or its text). It reads the text with OCR
and checks it four ways:

- **Harmful language and bias** - an AI model (`unitary/unbiased-toxic-roberta`)
- **Misleading claims** - 14 rules based on the ASCI advertising code
  (cure claims, weight-loss promises, guaranteed results or returns, fairness
  framing, gender stereotypes, unproven "No. 1" claims, and more)
- **Brand fit** - banned words, shouting, required disclaimers (brand persona file)
- **Dataset evidence** - similarity to the Jigsaw toxicity dataset

The verdict is **Safe**, **Needs Review** or **Unsafe**. When an ad isn't Safe,
AdShield suggests a rewrite and re-checks it against the ASCI rules.

See `docs/AdShield_Project_Explained.pdf` for a full explanation.

## Quick start on Windows

1. Install **Python 3.10+** from https://www.python.org/downloads/ (tick
   "Add python.exe to PATH").
2. Double-click **`setup.bat`**. It creates a virtual environment, installs
   the packages, offers to install Tesseract OCR with `winget`, and downloads
   the AI model. Run it once.
3. Then use any of these:

| File | What it does |
|------|--------------|
| `run_app.bat` | Double-click to open the web app in your browser |
| `check_ad.bat` | Drag ad images onto it; results stay on screen |
| `adshield.bat` | Terminal tool: `adshield.bat poster.jpg`, `adshield.bat ads\*.png`, `adshield.bat --text "..."` |
| `run_tests.bat` | Runs the automated tests |

## Setup (any OS)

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

## Run in the terminal

From the project folder:

```bash
python cli.py poster.jpg                          # one ad image
python cli.py ads/*.png                           # many images
python cli.py ads                                 # every image in a folder
python cli.py --text "Lose 10 kg in 7 days!"      # ad text
python cli.py poster.jpg --json                   # JSON output
python cli.py --text "..." --rules-only           # ASCI rules only, no AI model (instant)
python cli.py poster.jpg --persona my_brand.json  # use your own brand persona
```

Exit code: `0` all Safe, `1` something Needs Review, `2` something Unsafe,
`3` an input could not be read - handy for scripts and CI.

## Run the web app

```bash
streamlit run app/app.py
```

The browser opens at http://localhost:8501. The first start downloads the
`unitary/unbiased-toxic-roberta` model (about 500 MB), so it needs internet and
takes a minute; later starts use the local cache.

## Host it online

**Streamlit Community Cloud (free, no server needed)**

1. Sign in at https://share.streamlit.io with your GitHub account.
2. Click **Create app** -> **Deploy a public app from GitHub**.
3. Repository: `shivendrapratpsingh/AdShield_AI_Brand_Safety`, branch: `main`
   (or the PR branch until it is merged), main file path: `app/app.py`.
4. Click **Deploy**. The first build takes several minutes (PyTorch and the AI
   model are large). You get a public `*.streamlit.app` link.

It installs Tesseract from `packages.txt` and the packages from
`app/requirements.txt` (CPU-only PyTorch, to fit the free limits).

**Anywhere that runs Docker** (Hugging Face Spaces with the Docker SDK, Render,
Railway, Google Cloud Run, a VPS):

```bash
docker build -t adshield .
docker run -p 7860:7860 adshield     # open http://localhost:7860
```

The container listens on `$PORT` (default 7860) and downloads the AI model at
build time, so the first visitor doesn't wait.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests cover the ASCI rules (including ordinary ads that must *not* be
flagged), text cleaning, rewrites and brand-fit checks. They don't need the AI
model and finish in under a second.

## Customising

- **ASCI rules:** `compliance_engine/asci_rules.json` - each rule has regex
  `patterns`, a `severity` (high = Unsafe, medium = Needs Review, low = note),
  the ASCI reference, a suggested fix and optional automatic `rewrites`.
- **Brand persona:** copy `brand_persona/sample_persona.json`, edit the banned
  words, limits and disclaimers, and pass it with `--persona`.

AdShield is an automated screen to help reviewers, not legal advice.

## Project layout

| Path | Role |
|------|------|
| `cli.py` | Terminal tool |
| `Dockerfile`, `packages.txt`, `app/requirements.txt` | Hosting (Docker, Streamlit Community Cloud) |
| `pipeline.py` | Runs every check and combines the verdict (used by CLI and app) |
| `app/app.py` | Streamlit web app |
| `preprocessing/ocr_extractor.py` | Image clean-up + Tesseract OCR |
| `preprocessing/text_cleaning.py` | Fixes OCR artefacts (broken lines, "1OO%") |
| `compliance_engine/asci_rules.json`, `checker.py` | ASCI claim rules and checker |
| `ethics_engine/bias_classifier.py` | Reports which identity groups an ad attacks |
| `brand_persona/sample_persona.json`, `persona_check.py` | Brand-fit rules |
| `ethics_engine/inference.py` | Toxicity verdict (RoBERTa) |
| `ethics_engine/dataset_reference.py` | TF-IDF similarity to the Jigsaw sample |
| `rewrite_engine/rewrite_logic.py` | Brand-safe rewrite (rule fixes, removes abusive sentences, adds disclaimers) |
| `data/samples/jigsaw_sample.csv` | Jigsaw sample used at runtime |
| `data/create_jigsaw_sample.py`, `data/build_ads16_csv.py` | Dataset preparation scripts |
