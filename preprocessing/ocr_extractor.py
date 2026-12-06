import os
import shutil

import cv2
import numpy as np
import pytesseract
from PIL import Image

# Default install locations, checked when tesseract is not on PATH.
_KNOWN_TESSERACT_PATHS = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Programs\Tesseract-OCR\tesseract.exe"),
    "/opt/homebrew/bin/tesseract",
    "/usr/local/bin/tesseract",
    "/usr/bin/tesseract",
]


def _find_tesseract():
    """
    Locate the Tesseract executable on any OS.
    Order: TESSERACT_CMD environment variable, system PATH, known install paths.
    """
    env_path = os.environ.get("TESSERACT_CMD")
    if env_path:
        return env_path

    on_path = shutil.which("tesseract")
    if on_path:
        return on_path

    for path in _KNOWN_TESSERACT_PATHS:
        if os.path.isfile(path):
            return path

    return None


_tesseract_cmd = _find_tesseract()
if _tesseract_cmd:
    pytesseract.pytesseract.tesseract_cmd = _tesseract_cmd


def extract_text_from_image(image_file):
    """
    Extract text from uploaded advertisement image using OCR
    """
    if not _tesseract_cmd:
        raise RuntimeError(
            "Tesseract OCR was not found. Install it (see README) or set the "
            "TESSERACT_CMD environment variable to the tesseract executable."
        )

    # Normalise any input (RGBA PNG, greyscale, palette) to 3-channel RGB
    image = Image.open(image_file).convert("RGB")
    image = np.array(image)

    # Convert to grayscale (Pillow arrays are RGB, not BGR)
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)

    # Otsu thresholding picks the black/white cut-off per image,
    # which copes with light and dark poster backgrounds
    gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

    # Extract text
    text = pytesseract.image_to_string(gray)

    return text.strip()
