# config.py — All configuration values for the brochure-extractor project.
# Edit this file to change API keys, paths, or thresholds.
# Never hardcode these values in any other file.

import os

# ─── Groq API ─────────────────────────────────────────────────────────────────
GROQ_API_KEY   = "YOUR_KEY_HERE"   # Paste your key from console.groq.com
GROQ_MODEL     = "llama-3.3-70b-versatile"  # Best free model for structured extraction
GROQ_MAX_RETRIES   = 5
GROQ_RETRY_DELAY   = 65    # Seconds to wait when rate-limited before retrying

# ─── Tesseract OCR ────────────────────────────────────────────────────────────
# Linux/Mac: "tesseract" (must be on system PATH — confirmed installed: Tesseract 5.3.4)
# Windows:   r"C:\Program Files\Tesseract-OCR\tesseract.exe"
import platform
TESSERACT_PATH = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    if platform.system() == "Windows"
    else "tesseract"
)

# ─── CNN Page Classifier ──────────────────────────────────────────────────────
CNN_MODEL_PATH           = "models/page_classifier.h5"
CNN_IMAGE_SIZE           = (224, 224)
CNN_CONFIDENCE_THRESHOLD = 0.5   # Pages with sigmoid output >= 0.5 are treated as product pages
                                  # Lower to 0.3 to catch more pages (more false positives but
                                  # fewer missed products). Current model recall at 0.5 is 94%.

# ─── Text Extraction ──────────────────────────────────────────────────────────
MIN_TEXT_LENGTH = 50   # Characters from pdfplumber below this triggers OCR fallback

# ─── File Handling ────────────────────────────────────────────────────────────
UPLOAD_FOLDER    = "uploads"
OUTPUT_FOLDER    = "outputs"
MAX_PAGES_PER_PDF = 100   # Hard cap — stops processing after this many pages per PDF

# ─── Windows Note ─────────────────────────────────────────────────────────────
# When deploying on Windows:
# 1. Change TESSERACT_PATH to r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# 2. Download Tesseract installer from https://github.com/UB-Mannheim/tesseract/wiki
# 3. Everything else stays the same
