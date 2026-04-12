import pytesseract
from PIL import Image
import cv2
import numpy as np
import os

# Explicit path for Windows (VERY IMPORTANT)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def extract_text_from_image(image_file):
    """
    Extract text from uploaded advertisement image using OCR
    """
    # Convert uploaded file to OpenCV image
    image = Image.open(image_file)
    image = np.array(image)

    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Apply thresholding for better OCR
    gray = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)[1]

    # Extract text
    text = pytesseract.image_to_string(gray)

    return text.strip()
