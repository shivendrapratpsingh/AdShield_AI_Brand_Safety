# AdShield web app container.
# Works on Hugging Face Spaces (Docker SDK) and on any host that runs Docker
# (Render, Railway, Google Cloud Run, a VPS, ...). Listens on $PORT (default 7860).
#
#   docker build -t adshield .
#   docker run -p 7860:7860 adshield      # then open http://localhost:7860

FROM python:3.12-slim

# Tesseract OCR reads the text in ad images
RUN apt-get update \
    && apt-get install -y --no-install-recommends tesseract-ocr \
    && rm -rf /var/lib/apt/lists/*

# Hugging Face Spaces runs containers as user 1000
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    PYTHONUNBUFFERED=1
WORKDIR /home/user/app

# CPU-only PyTorch keeps the image small (no CUDA libraries)
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --user torch --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir --user -r requirements.txt

COPY --chown=user . .

# Download the AI model at build time so the first visitor doesn't wait for it
RUN python -c "from ethics_engine.inference import get_classifier; get_classifier()"

EXPOSE 7860
CMD ["sh", "-c", "streamlit run app/app.py --server.port ${PORT:-7860} --server.address 0.0.0.0 --server.headless true --server.enableXsrfProtection false"]
