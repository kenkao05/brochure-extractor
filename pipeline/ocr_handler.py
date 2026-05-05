# pipeline/ocr_handler.py
# Runs Tesseract OCR on a page image when pdfplumber finds no usable text.

import logging
import pytesseract
from PIL import Image

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

logger = logging.getLogger(__name__)

pytesseract.pytesseract.tesseract_cmd = config.TESSERACT_PATH


def extract_text_ocr(image_path: str) -> str:
    """Run Tesseract OCR on the image. Returns extracted text or empty string."""
    try:
        img  = Image.open(image_path)
        text = pytesseract.image_to_string(img, lang="eng", config="--oem 3 --psm 6")
        return text.strip()
    except Exception as e:
        logger.error(f"OCR failed on {image_path}: {e}")
        return ""


def is_tesseract_available() -> bool:
    """Check whether Tesseract is installed and reachable."""
    try:
        pytesseract.get_tesseract_version()
        return True
    except Exception:
        return False
