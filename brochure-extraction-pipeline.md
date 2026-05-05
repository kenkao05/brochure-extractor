# Brochure Extractor — Approach 1 Pipeline
# PDF Product Catalogue → Structured Excel via CNN + Groq LLM

---

## HOW TO USE THIS DOCUMENT

This document is written to be fed directly to an AI assistant (Claude, ChatGPT, Gemini, or any other LLM). Every section contains full context so the AI can implement or debug each part without needing to ask clarifying questions. When you feed a section to an AI, paste the relevant section and say "implement this exactly as described." Do not skip sections. Do not reorder steps. Each step depends on the previous one.

---

## PROJECT OVERVIEW

### What the program does

A user opens a single HTML page in their browser. They drag and drop one product catalogue PDF onto the page. The HTML page communicates with a Python Flask server running locally. The Flask server processes the PDF through a pipeline that:

1. Reads every page as text (via pdfplumber) and as an image (via PyMuPDF)
2. Runs each page image through a trained CNN classifier to decide if it is a product page or not
3. For product pages with insufficient text, runs Tesseract OCR on the image
4. Sends product page text to Groq's LLM API for intelligent field extraction
5. Writes the extracted data to a downloadable Excel file

Each PDF upload produces one Excel file. If multiple PDFs are uploaded at once, each produces its own separate Excel download.

### What makes the Excel output dynamic

There is no fixed column schema. The Groq LLM reads whatever text is on each product page and extracts whatever fields are present. A lighting brochure will produce columns like wattage, IP rating, CCT, beam angle. A PVC pipe brochure will produce diameter, wall thickness, pressure rating. A generator brochure will produce KVA, fuel type, runtime. The output adapts to whatever the brochure contains. The AI is instructed to extract all specification fields it finds and return them in a consistent format.

### The three ML/DL components (important for academic presentation)

1. **Tesseract OCR** — an LSTM-based deep learning model trained by Google. Used when a PDF page is a scanned image with no digital text layer. Already installed on the system.
2. **CNN Page Classifier** — a MobileNetV2-based convolutional neural network trained on Kaggle using transfer learning. Classifies each page as product or non-product. This is the custom trained model. Already trained and saved as `models/page_classifier.h5`.
3. **Groq LLM (Llama 3.3 70B)** — a large language model accessed via the Groq free API. Used for intelligent field extraction from raw page text. Free tier provides fast inference with generous daily limits.

---

## PROJECT STATUS AT TIME OF WRITING

### What is already done

- CNN model trained on Kaggle with 845 labeled images (587 product, 258 non-product)
- Model achieved 94% recall on validation set — catches 110 out of 117 product pages correctly
- Model file saved at: `~/Documents/brochure-extractor/approach-1/models/page_classifier.h5`
- Kaggle training notebook committed as Version 3 with all outputs saved
- Virtual environment exists at: `~/Documents/brochure-extractor/approach-1/.venv/`
- Tesseract 5.3.4 installed system-wide, English language pack available

### What needs to be done

- Get a free Groq API key from console.groq.com
- Wipe and rewrite all project files listed below (they currently use Gemini — switch to Groq)
- Install the `groq` Python package into the venv
- Update `requirements.txt`
- Test the full pipeline end to end

### What is NOT being done

- Approach 2 has been abandoned. This project is Approach 1 only.
- No Windows deployment right now (Linux Mint only). Windows notes are included at the end for future reference.

---

## FOLDER STRUCTURE

This is the exact folder structure of the project on disk.

```
~/Documents/brochure-extractor/approach-1/
│
├── app.py                    # Flask server — entry point, routes, pipeline orchestration
├── config.py                 # All configuration values — API keys, paths, thresholds
├── requirements.txt          # Python dependencies
├── start.sh                  # Linux/Mac startup script — activates venv and runs app.py
│
├── frontend/
│   └── index.html            # Single-file frontend — HTML, CSS, JS all in one file
│
├── pipeline/
│   ├── __init__.py           # Empty — makes pipeline a Python package
│   ├── pdf_reader.py         # Extracts text and page images from PDFs
│   ├── page_classifier.py    # Loads CNN model, classifies each page image
│   ├── ocr_handler.py        # Runs Tesseract OCR on pages with no digital text
│   ├── llm_extractor.py      # Sends text to Groq, receives structured JSON back
│   ├── field_mapper.py       # Maps LLM JSON output to Excel rows
│   └── excel_writer.py       # Writes the final .xlsx file
│
├── models/
│   └── page_classifier.h5    # Trained CNN — DO NOT DELETE OR MODIFY
│
├── uploads/                  # Temp storage for uploaded PDFs and page images (auto-created)
├── outputs/                  # Generated Excel files go here (auto-created)
│
├── dataset/                  # Training images used for CNN — not needed at runtime
├── python-notebook/          # Kaggle training notebook — not needed at runtime
│
└── report-stuff/             # Contains PNG charts and JSON metadata exported from Kaggle
    │                         # (training_curves_phase1.png, model_evaluation.png,
    │                         #  sample_predictions.png, page_classifier_metadata.json)
    │                         # These are for the project report only — not used by the app
```

**Note:** `gemini_extractor.py` has been renamed to `llm_extractor.py`. The old Gemini-based file should be deleted. All references in `app.py` and `pipeline/__init__.py` must use `llm_extractor`.

---

## STEP 1 — GET A GROQ API KEY

1. Go to https://console.groq.com
2. Sign up with any Google account (free, no credit card required)
3. Click "API Keys" in the left sidebar
4. Click "Create API Key"
5. Copy the key — it starts with `gsk_`
6. Paste it into `config.py` as the value of `GROQ_API_KEY`

The free tier uses **Llama 3.3 70B** (`llama-3.3-70b-versatile`) which is more than capable of structured product extraction. Rate limits on the free tier are generous for this use case.

---

## STEP 2 — INSTALL GROQ PACKAGE INTO THE VENV

The virtual environment already exists. Do not create a new one. Run:

```bash
cd ~/Documents/brochure-extractor/approach-1
.venv/bin/pip install groq
```

Verify it installed:

```bash
.venv/bin/pip show groq
```

---

## STEP 3 — WRITE ALL PROJECT FILES

Delete the following files before writing the new versions:

```bash
cd ~/Documents/brochure-extractor/approach-1
rm pipeline/gemini_extractor.py
rm app.py config.py requirements.txt start.sh frontend/index.html
rm pipeline/pdf_reader.py pipeline/page_classifier.py pipeline/ocr_handler.py
rm pipeline/field_mapper.py pipeline/excel_writer.py
```

Then write each file below exactly as shown.

---

### FILE: requirements.txt

```
Flask==3.0.0
pdfplumber==0.10.3
PyMuPDF==1.23.8
pytesseract==0.3.10
tensorflow==2.15.0
groq==0.9.0
openpyxl==3.1.2
pandas==2.1.4
Pillow==10.2.0
numpy==1.26.3
```

**Note:** `google-generativeai` has been removed. `groq` has been added.

---

### FILE: config.py

```python
# config.py — All configuration values for the brochure-extractor project.
# Edit this file to change API keys, paths, or thresholds.
# Never hardcode these values in any other file.

import os

# ─── Groq API ─────────────────────────────────────────────────────────────────
GROQ_API_KEY   = "YOUR_GROQ_API_KEY_HERE"   # Paste your key from console.groq.com
GROQ_MODEL     = "llama-3.3-70b-versatile"  # Best free model for structured extraction
GROQ_MAX_RETRIES   = 3
GROQ_RETRY_DELAY   = 30    # Seconds to wait when rate-limited before retrying

# ─── Tesseract OCR ────────────────────────────────────────────────────────────
# Linux/Mac: "tesseract" (must be on system PATH — confirmed installed: Tesseract 5.3.4)
# Windows:   r"C:\Program Files\Tesseract-OCR\tesseract.exe"
TESSERACT_PATH = "tesseract"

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
```

---

### FILE: app.py

```python
# app.py — Flask server for the brochure-extractor project.
# Serves the frontend and handles PDF upload and full pipeline orchestration.
# Each uploaded PDF is processed independently and produces one Excel file download.

import os
import uuid
import logging
from flask import Flask, request, send_file, jsonify, Response
import json

import config
from pipeline import pdf_reader, page_classifier, ocr_handler, llm_extractor, field_mapper, excel_writer

# ─── Logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("app.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)

# ─── Flask App ────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.config["UPLOAD_FOLDER"]      = config.UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024   # 50 MB per upload

os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(config.OUTPUT_FOLDER, exist_ok=True)

# Startup checks — warn early rather than fail mid-request
if not ocr_handler.is_tesseract_available():
    logger.warning(
        "Tesseract OCR is not available. Scanned PDFs will not be processed. "
        "Verify TESSERACT_PATH in config.py."
    )

if not page_classifier.classifier.available:
    logger.warning(
        "CNN model not loaded. All pages will pass through to Groq without filtering. "
        "Ensure models/page_classifier.h5 exists."
    )


# ─── Routes ───────────────────────────────────────────────────────────────────

@app.route("/", methods=["GET"])
def index():
    """Serve the frontend HTML page."""
    html_path = os.path.join(os.path.dirname(__file__), "frontend", "index.html")
    with open(html_path, "r", encoding="utf-8") as f:
        return f.read(), 200, {"Content-Type": "text/html; charset=utf-8"}


@app.route("/process", methods=["POST"])
def process():
    """
    Receive one or more PDF files. Process each one independently.
    Streams Server-Sent Events (SSE) back to the frontend so the progress
    log updates in real time. When processing is complete, sends the Excel
    file path(s) for download.

    Expects: multipart/form-data with one or more files under the key 'files'.
    Returns: SSE stream of progress events, then a done event with Excel paths.
    """
    uploaded_files = request.files.getlist("files")

    if not uploaded_files or all(f.filename == "" for f in uploaded_files):
        return jsonify({"error": "No files received."}), 400

    # Save all uploaded PDFs first
    jobs = []
    for upload in uploaded_files:
        if not upload.filename.lower().endswith(".pdf"):
            continue
        safe_name = f"{uuid.uuid4().hex}_{upload.filename}"
        pdf_path  = os.path.join(config.UPLOAD_FOLDER, safe_name)
        upload.save(pdf_path)
        jobs.append({"original_name": upload.filename, "pdf_path": pdf_path})

    if not jobs:
        return jsonify({"error": "No valid PDF files received."}), 400

    def generate():
        """SSE generator — yields progress events then download events."""

        def sse(event, data):
            return f"event: {event}\ndata: {json.dumps(data)}\n\n"

        excel_paths = []

        for job in jobs:
            pdf_path      = job["pdf_path"]
            original_name = job["original_name"]
            temp_imgs     = []
            products      = []

            try:
                yield sse("log", {"msg": f"📄 Processing: {original_name}"})

                # Step 1 — Extract pages
                yield sse("log", {"msg": "  → Reading pages..."})
                pages = pdf_reader.extract_pages(pdf_path)
                yield sse("log", {"msg": f"  → Found {len(pages)} pages"})

                for page in pages:
                    page_num   = page["page_number"]
                    text       = page["text"]
                    image_path = page.get("image_path")

                    if image_path:
                        temp_imgs.append(image_path)

                    # Step 2 — Classify page
                    is_product, confidence = page_classifier.classifier.classify(image_path)
                    status_icon = "✅" if is_product else "⏭️"
                    yield sse("log", {
                        "msg": f"  → Page {page_num}: {status_icon} "
                               f"{'product' if is_product else 'skipped'} ({confidence:.2f})"
                    })

                    if not is_product:
                        continue

                    # Step 3 — OCR fallback
                    if len(text) < config.MIN_TEXT_LENGTH:
                        if image_path and os.path.exists(image_path):
                            yield sse("log", {"msg": f"  → Page {page_num}: running OCR..."})
                            text = ocr_handler.extract_text_ocr(image_path)

                    if not text or len(text.strip()) < 30:
                        yield sse("log", {"msg": f"  → Page {page_num}: no usable text, skipping"})
                        continue

                    # Step 4 — LLM extraction
                    yield sse("log", {"msg": f"  → Page {page_num}: sending to Groq LLM..."})
                    extracted = llm_extractor.extract_products(text)
                    yield sse("log", {"msg": f"  → Page {page_num}: got {len(extracted)} product(s)"})

                    # Step 5 — Map fields
                    for product_dict in extracted:
                        mapped = field_mapper.map_product(product_dict)
                        products.append(mapped)

                if not products:
                    yield sse("log", {"msg": f"  ⚠️ No products extracted from {original_name}"})
                    continue

                # Step 6 — Write Excel
                yield sse("log", {"msg": f"  → Writing Excel ({len(products)} products)..."})
                excel_path = excel_writer.write_excel(
                    products, config.OUTPUT_FOLDER, original_name
                )
                excel_paths.append(excel_path)
                yield sse("log", {"msg": f"  ✅ Done: {os.path.basename(excel_path)}"})

            except Exception as e:
                logger.exception(f"Error processing {original_name}: {e}")
                yield sse("log", {"msg": f"  ❌ Error processing {original_name}: {str(e)}"})

            finally:
                # Clean up temp images and PDF
                for path in temp_imgs + [pdf_path]:
                    try:
                        if path and os.path.exists(path):
                            os.remove(path)
                    except Exception:
                        pass

        # Signal completion with paths for download
        if excel_paths:
            yield sse("done", {"files": [os.path.basename(p) for p in excel_paths]})
        else:
            yield sse("error", {"msg": "No products could be extracted from any uploaded PDF."})

    return Response(generate(), mimetype="text/event-stream",
                    headers={"X-Accel-Buffering": "no", "Cache-Control": "no-cache"})


@app.route("/download/<filename>", methods=["GET"])
def download(filename):
    """Serve a generated Excel file for download."""
    # Security: strip any path components so users cannot traverse directories
    safe_filename = os.path.basename(filename)
    file_path = os.path.join(config.OUTPUT_FOLDER, safe_filename)
    if not os.path.exists(file_path):
        return jsonify({"error": "File not found."}), 404
    return send_file(
        file_path,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name=safe_filename,
    )


# ─── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    logger.info("Starting brochure-extractor Flask server on http://localhost:5000")
    app.run(debug=False, host="0.0.0.0", port=5000)
```

---

### FILE: pipeline/\_\_init\_\_.py

```python
# Empty file — makes the pipeline directory a Python package.
```

---

### FILE: pipeline/pdf\_reader.py

No changes needed from the current version. The file is correct as written. Copy it back as-is.

```python
# pipeline/pdf_reader.py
# Reads a PDF file and returns a list of page dicts.
# Each dict contains: page_number, text (from pdfplumber), image_path (300 DPI PNG via PyMuPDF).

import os
import logging
import pdfplumber
import fitz  # PyMuPDF

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

logger = logging.getLogger(__name__)


def extract_pages(pdf_path: str) -> list[dict]:
    """
    Open a PDF and extract text + page images for every page (up to MAX_PAGES_PER_PDF).

    Returns a list of dicts:
        {
            "page_number": int,
            "text":        str,       # from pdfplumber, may be empty for scanned pages
            "image_path":  str|None   # path to saved PNG, or None if conversion failed
        }
    """
    pages = []
    pdf_name = os.path.splitext(os.path.basename(pdf_path))[0]

    plumber_doc = None
    fitz_doc    = None

    try:
        plumber_doc = pdfplumber.open(pdf_path)
        fitz_doc    = fitz.open(pdf_path)

        total_pages = min(len(plumber_doc.pages), config.MAX_PAGES_PER_PDF)
        logger.info(f"Extracting {total_pages} pages from {pdf_name}")

        for i in range(total_pages):
            page_num   = i + 1
            text       = ""
            image_path = None

            # Text via pdfplumber
            try:
                raw  = plumber_doc.pages[i].extract_text()
                text = raw.strip() if raw else ""
            except Exception as e:
                logger.warning(f"pdfplumber failed on page {page_num}: {e}")

            # Image via PyMuPDF at 300 DPI
            try:
                matrix   = fitz.Matrix(300 / 72, 300 / 72)
                pixmap   = fitz_doc[i].get_pixmap(matrix=matrix)
                img_name = f"page_{pdf_name}_{page_num}.png"
                image_path = os.path.join(config.UPLOAD_FOLDER, img_name)
                pixmap.save(image_path)
            except Exception as e:
                logger.warning(f"PyMuPDF image conversion failed on page {page_num}: {e}")

            pages.append({"page_number": page_num, "text": text, "image_path": image_path})

    except Exception as e:
        logger.error(f"Fatal error reading PDF {pdf_path}: {e}")
        raise
    finally:
        for doc in [plumber_doc, fitz_doc]:
            if doc:
                try:
                    doc.close()
                except Exception:
                    pass

    return pages
```

---

### FILE: pipeline/page\_classifier.py

No changes needed from the current version. The file is correct as written. Copy it back as-is.

```python
# pipeline/page_classifier.py
# Loads the trained MobileNetV2 CNN and classifies each page image.
# Returns (True, confidence) for product pages, (False, confidence) for non-product.
# If model file is missing, all pages pass through with a warning.

import os
import logging
import numpy as np
from PIL import Image

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

logger = logging.getLogger(__name__)


class PageClassifier:
    def __init__(self):
        self.model     = None
        self.available = False
        self._load_model()

    def _load_model(self):
        if not os.path.exists(config.CNN_MODEL_PATH):
            logger.warning(
                f"CNN model not found at {config.CNN_MODEL_PATH}. "
                "All pages will pass through to Groq without filtering."
            )
            return
        try:
            import tensorflow as tf
            self.model     = tf.keras.models.load_model(config.CNN_MODEL_PATH)
            self.available = True
            logger.info(f"CNN model loaded from {config.CNN_MODEL_PATH}")
        except Exception as e:
            logger.error(f"Failed to load CNN model: {e}")

    def classify(self, image_path: str) -> tuple[bool, float]:
        """
        Classify a single page image.
        Returns (is_product, confidence).
        If model unavailable, returns (True, 0.0) so no pages are dropped silently.
        """
        if self.model is None:
            return (True, 0.0)
        if not image_path or not os.path.exists(image_path):
            return (True, 0.0)
        try:
            img = Image.open(image_path).convert("RGB")
            img = img.resize(config.CNN_IMAGE_SIZE, Image.LANCZOS)
            arr = np.array(img, dtype=np.float32) / 255.0
            arr = np.expand_dims(arr, axis=0)
            prob       = float(self.model.predict(arr, verbose=0)[0][0])
            is_product = prob >= config.CNN_CONFIDENCE_THRESHOLD
            return (is_product, prob)
        except Exception as e:
            logger.error(f"Classification failed for {image_path}: {e}. Passing through.")
            return (True, 0.0)


# Module-level singleton — loads once at startup
classifier = PageClassifier()
```

---

### FILE: pipeline/ocr\_handler.py

No changes needed from the current version. The file is correct as written. Copy it back as-is.

```python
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
```

---

### FILE: pipeline/llm\_extractor.py

**This is the key new file — replaces gemini\_extractor.py entirely.**

The prompt instructs the LLM to extract whatever fields it finds. No hardcoded column list. The LLM decides what specs, attributes, and fields are present based on the page content. The output is a JSON object or array.

```python
# pipeline/llm_extractor.py
# Sends raw page text to Groq (Llama 3.3 70B) and returns a list of product dicts.
# The LLM extracts whatever fields exist in the brochure dynamically.
# Handles rate limiting, malformed JSON, and empty responses.

import json
import time
import logging
import re

from groq import Groq

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

logger = logging.getLogger(__name__)

# Initialise Groq client once at module load
client = Groq(api_key=config.GROQ_API_KEY)

# ─── Prompt ───────────────────────────────────────────────────────────────────
PROMPT_TEMPLATE = """You are a product data extraction assistant. You will receive raw text extracted from a single page of a product catalogue PDF. The catalogue could be about any type of product — lighting, electrical components, PVC pipes, generators, furniture, frying grills, toys, or anything else.

Your task is to extract all product information present on this page and return it as a valid JSON object or JSON array.

RULES:
- Return ONLY raw valid JSON. No markdown. No code blocks. No explanation. Just the JSON.
- If one product is on the page, return a single JSON object.
- If multiple products are on the page, return a JSON array of objects, one per product.
- Include EVERY field you find — do not limit yourself to a fixed set of fields.
- Always include these fields if present: name, description, model_number, brand, categories
- For technical specifications, use a field called "specifications" which is a flat object where keys are spec names and values are spec values. For example: {{"specifications": {{"Wattage": "30W", "IP Rating": "IP65", "CCT": "4000K"}}}}
- For product variants (different sizes, colors, etc.) use a field called "variants" which is an array of objects.
- If a field is not present, do not include it — do not set empty strings for missing fields.
- Do not invent information not present in the text.

RAW PAGE TEXT:
{page_text}"""


def extract_products(page_text: str) -> list[dict]:
    """
    Send page text to Groq and return a list of product dicts.

    Args:
        page_text: Raw text string from a single PDF page.

    Returns:
        List of product dicts. Empty list on failure.
    """
    if not page_text or len(page_text.strip()) < 30:
        logger.debug("Page text too short — skipping LLM call.")
        return []

    prompt = PROMPT_TEMPLATE.replace("{page_text}", page_text)

    for attempt in range(1, config.GROQ_MAX_RETRIES + 1):
        try:
            logger.info(f"Sending to Groq (attempt {attempt}/{config.GROQ_MAX_RETRIES})")

            response = client.chat.completions.create(
                model=config.GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,    # Low temperature for consistent structured output
                max_tokens=2048,
            )

            raw = response.choices[0].message.content.strip()

            # Strip markdown fences if the model wraps JSON in ```json ... ```
            raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.IGNORECASE)
            raw = re.sub(r"\s*```$", "", raw)
            raw = raw.strip()

            try:
                parsed = json.loads(raw)
            except json.JSONDecodeError as e:
                logger.error(f"JSON decode error: {e}\nRaw:\n{raw[:500]}")
                return []

            if isinstance(parsed, dict):
                return [parsed]
            elif isinstance(parsed, list):
                return [p for p in parsed if isinstance(p, dict)]
            else:
                logger.warning(f"Unexpected response type: {type(parsed)}")
                return []

        except Exception as e:
            err = str(e).lower()
            if "rate_limit" in err or "429" in err or "too many" in err:
                logger.warning(
                    f"Groq rate limit hit. Waiting {config.GROQ_RETRY_DELAY}s "
                    f"(attempt {attempt}/{config.GROQ_MAX_RETRIES})"
                )
                time.sleep(config.GROQ_RETRY_DELAY)
            else:
                logger.error(f"Groq API error: {e}")
                return []

    logger.error(f"All {config.GROQ_MAX_RETRIES} Groq retries failed.")
    return []
```

---

### FILE: pipeline/field\_mapper.py

**Significantly changed from the old version.** The old version mapped to a fixed column schema. The new version handles dynamic fields from the LLM — it flattens nested objects (like `specifications` dicts) into a format Excel can display, and passes all other fields through as-is.

```python
# pipeline/field_mapper.py
# Maps a product dict from llm_extractor into a flat dict suitable for Excel.
# Handles dynamic fields — no fixed column schema.
# Flattens nested dicts (specifications, variants) into readable strings.

import logging

logger = logging.getLogger(__name__)


def map_product(llm_dict: dict) -> dict:
    """
    Flatten and clean a product dict from the LLM.

    The LLM returns dynamic fields depending on what's in the brochure.
    This function:
    - Flattens 'specifications' dict into pipe-separated spec_title / spec_value fields
    - Flattens 'variants' list into a readable string
    - Converts all list values to comma-separated strings
    - Converts all remaining nested dicts to strings
    - Passes all other fields through as-is

    Args:
        llm_dict: A product dict from llm_extractor.extract_products()

    Returns:
        A flat dict where every value is a string. Keys are dynamic.
    """
    result = {}

    for key, value in llm_dict.items():

        # ── specifications dict → spec_title + spec_value ──────────────────
        if key == "specifications" and isinstance(value, dict):
            result["spec_title"] = "|".join(str(k).strip() for k in value.keys())
            result["spec_value"] = "|".join(str(v).strip() for v in value.values())
            continue

        # ── variants list → readable string ───────────────────────────────
        if key == "variants" and isinstance(value, list):
            parts = []
            for variant in value:
                if isinstance(variant, dict):
                    parts.append(", ".join(f"{k}: {v}" for k, v in variant.items()))
                else:
                    parts.append(str(variant))
            result["variants"] = " | ".join(parts)
            continue

        # ── list → comma-separated string ──────────────────────────────────
        if isinstance(value, list):
            result[key] = ", ".join(str(v).strip() for v in value if v)
            continue

        # ── nested dict → JSON-like string ────────────────────────────────
        if isinstance(value, dict):
            result[key] = "; ".join(f"{k}: {v}" for k, v in value.items())
            continue

        # ── everything else → string ───────────────────────────────────────
        result[key] = str(value).strip() if value is not None else ""

    return result
```

---

### FILE: pipeline/excel\_writer.py

**Changed from the old version.** The old version used a fixed column list from config. The new version collects all keys dynamically from all products, so every field the LLM found becomes a column — even if only some products have that field (empty string fills missing cells).

```python
# pipeline/excel_writer.py
# Writes a list of product dicts to a .xlsx file with dynamic columns.
# Columns are determined by the union of all keys across all products.
# Returns the path to the saved file.

import os
import logging
from datetime import datetime

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

logger = logging.getLogger(__name__)

HEADER_FONT      = Font(bold=True, color="FFFFFF")
HEADER_FILL      = PatternFill(fill_type="solid", fgColor="2F5496")
HEADER_ALIGNMENT = Alignment(horizontal="center", vertical="center", wrap_text=False)
MAX_COL_WIDTH    = 60

# These columns appear first if present, in this order.
# Any other columns the LLM returns appear after these in alphabetical order.
PRIORITY_COLUMNS = [
    "name", "brand", "model_number", "categories", "description",
    "spec_title", "spec_value", "variants", "applications", "features",
]


def write_excel(products_list: list[dict], output_folder: str, source_pdf_name: str = "") -> str:
    """
    Write products_list to a new .xlsx file.

    Args:
        products_list:   List of flat dicts from field_mapper.map_product()
        output_folder:   Directory where the file will be saved
        source_pdf_name: Original PDF filename used to name the output file

    Returns:
        Absolute path to the created Excel file.
    """
    os.makedirs(output_folder, exist_ok=True)

    # ── Determine column order ────────────────────────────────────────────────
    all_keys = set()
    for product in products_list:
        all_keys.update(product.keys())

    # Priority columns first (only those that actually exist in data)
    ordered_cols  = [c for c in PRIORITY_COLUMNS if c in all_keys]
    # Remaining columns alphabetically
    remaining     = sorted(all_keys - set(ordered_cols))
    columns       = ordered_cols + remaining

    # ── Build workbook ────────────────────────────────────────────────────────
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Products"

    # Header row
    for col_idx, col_name in enumerate(columns, start=1):
        cell           = ws.cell(row=1, column=col_idx, value=col_name)
        cell.font      = HEADER_FONT
        cell.fill      = HEADER_FILL
        cell.alignment = HEADER_ALIGNMENT

    ws.freeze_panes = "A2"

    # Data rows
    for row_idx, product in enumerate(products_list, start=2):
        for col_idx, col_name in enumerate(columns, start=1):
            ws.cell(row=row_idx, column=col_idx, value=product.get(col_name, ""))

    # Auto column widths
    for col_idx, col_name in enumerate(columns, start=1):
        max_len = len(col_name)
        for row_idx in range(2, ws.max_row + 1):
            val = ws.cell(row=row_idx, column=col_idx).value
            if val:
                max_len = max(max_len, min(len(str(val)), MAX_COL_WIDTH))
        col_letter = openpyxl.utils.get_column_letter(col_idx)
        ws.column_dimensions[col_letter].width = min(max_len + 4, MAX_COL_WIDTH)

    # ── Save ──────────────────────────────────────────────────────────────────
    timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_name  = os.path.splitext(os.path.basename(source_pdf_name))[0] if source_pdf_name else "products"
    filename   = f"{base_name}_{timestamp}.xlsx"
    filepath   = os.path.join(output_folder, filename)
    wb.save(filepath)

    logger.info(f"Excel saved: {filepath} ({len(products_list)} products, {len(columns)} columns)")
    return filepath
```

---

### FILE: frontend/index.html

**Completely rewritten.** New theme: cream, light brown, minimal dark brown accents. Shows a real-time progress log with SSE. Download button appears after processing. Handles multiple PDFs producing multiple separate downloads.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Brochure Extractor</title>
  <style>
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

    :root {
      --bg:           #f5f0e8;
      --surface:      #fdf8f0;
      --surface2:     #ede8df;
      --border:       #d4c9b8;
      --border-hi:    #8b6f47;
      --text:         #2c1f0e;
      --text-muted:   #7a6652;
      --accent:       #7c4f2a;
      --accent-hi:    #5c3418;
      --success:      #4a7c59;
      --danger:       #9b3a2a;
      --log-bg:       #1a1208;
      --log-text:     #d4c9a8;
      --log-success:  #6fcf8a;
      --log-skip:     #8899aa;
      --log-error:    #ff7070;
      --radius:       12px;
      --font:         'Segoe UI', system-ui, -apple-system, sans-serif;
    }

    html, body {
      min-height: 100%;
      background: var(--bg);
      color: var(--text);
      font-family: var(--font);
      font-size: 15px;
      line-height: 1.6;
    }

    .page {
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 40px 16px;
    }

    .card {
      width: 100%;
      max-width: 660px;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 44px 40px;
      box-shadow: 0 4px 24px rgba(100, 70, 30, 0.10);
    }

    /* ── Header ── */
    .header { text-align: center; margin-bottom: 32px; }
    .header h1 {
      font-size: 1.7rem;
      font-weight: 700;
      color: var(--accent);
      letter-spacing: -0.3px;
    }
    .header p { color: var(--text-muted); margin-top: 6px; font-size: 0.88rem; }

    /* ── Drop Zone ── */
    .drop-zone {
      border: 2px dashed var(--border);
      border-radius: var(--radius);
      padding: 44px 24px;
      text-align: center;
      cursor: pointer;
      background: var(--surface2);
      position: relative;
      transition: border-color 0.2s, background 0.2s;
    }
    .drop-zone:hover, .drop-zone.dragover {
      border-color: var(--border-hi);
      background: #e8dfd0;
    }
    .drop-zone input[type="file"] {
      position: absolute; inset: 0; opacity: 0;
      cursor: pointer; width: 100%; height: 100%;
    }
    .drop-icon { font-size: 2.4rem; margin-bottom: 10px; display: block; }
    .drop-label { font-size: 0.97rem; font-weight: 600; color: var(--text); }
    .drop-hint  { font-size: 0.80rem; color: var(--text-muted); margin-top: 4px; }

    /* ── File List ── */
    #file-list { margin-top: 18px; display: flex; flex-direction: column; gap: 8px; }
    .file-item {
      display: flex; align-items: center; justify-content: space-between;
      background: var(--surface2); border: 1px solid var(--border);
      border-radius: 8px; padding: 9px 14px; font-size: 0.86rem;
    }
    .file-item span {
      white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
      max-width: 85%; color: var(--text);
    }
    .remove-btn {
      background: none; border: none; cursor: pointer;
      color: var(--text-muted); font-size: 0.95rem;
      padding: 2px 6px; border-radius: 4px;
      transition: color 0.15s;
    }
    .remove-btn:hover { color: var(--danger); }

    /* ── Buttons ── */
    .btn {
      display: block; width: 100%; margin-top: 22px;
      padding: 13px; font-size: 0.97rem; font-weight: 600;
      border: none; border-radius: var(--radius);
      cursor: pointer; transition: background 0.2s, opacity 0.2s;
    }
    .btn-primary { background: var(--accent); color: #fff; }
    .btn-primary:hover:not(:disabled) { background: var(--accent-hi); }
    .btn-primary:disabled { opacity: 0.4; cursor: not-allowed; }
    .btn-secondary {
      background: var(--surface2); color: var(--text);
      border: 1px solid var(--border); margin-top: 12px;
    }
    .btn-secondary:hover { background: var(--border); }

    /* ── Progress Bar ── */
    #progress-wrap {
      margin-top: 22px; display: none;
    }
    .progress-label {
      font-size: 0.82rem; color: var(--text-muted);
      margin-bottom: 6px; display: flex;
      justify-content: space-between;
    }
    .progress-track {
      background: var(--surface2); border: 1px solid var(--border);
      border-radius: 99px; height: 8px; overflow: hidden;
    }
    .progress-bar {
      height: 100%; width: 0%;
      background: var(--accent);
      border-radius: 99px;
      transition: width 0.4s ease;
    }

    /* ── Log Terminal ── */
    #log-wrap {
      margin-top: 18px; display: none;
    }
    #log-box {
      background: var(--log-bg);
      border: 1px solid #3a2a10;
      border-radius: 8px;
      padding: 14px 16px;
      font-family: 'Courier New', 'Consolas', monospace;
      font-size: 0.78rem;
      line-height: 1.7;
      max-height: 260px;
      overflow-y: auto;
      color: var(--log-text);
    }
    .log-line { display: block; }
    .log-line.success { color: var(--log-success); }
    .log-line.skip    { color: var(--log-skip); }
    .log-line.error   { color: var(--log-error); }

    /* ── Download Section ── */
    #download-section {
      margin-top: 20px; display: none;
    }
    .download-title {
      font-size: 0.88rem; font-weight: 600;
      color: var(--success); margin-bottom: 10px;
    }
    .download-btn {
      display: flex; align-items: center; gap: 10px;
      width: 100%; padding: 11px 16px;
      background: var(--surface2); border: 1px solid var(--border);
      border-radius: 8px; cursor: pointer; margin-bottom: 8px;
      font-size: 0.88rem; color: var(--text);
      transition: background 0.15s, border-color 0.15s;
      text-decoration: none;
    }
    .download-btn:hover { background: #e0d8cc; border-color: var(--accent); }

    /* ── Footer ── */
    .footer {
      margin-top: 28px; font-size: 0.76rem;
      color: var(--text-muted); text-align: center;
    }
  </style>
</head>
<body>
<div class="page">
  <div class="card">

    <div class="header">
      <h1>📋 Brochure Extractor</h1>
      <p>Upload a product catalogue PDF — get a structured Excel file back</p>
    </div>

    <div class="drop-zone" id="drop-zone">
      <input type="file" id="file-input" accept=".pdf" multiple />
      <span class="drop-icon">📂</span>
      <div class="drop-label">Drag PDF files here or click to browse</div>
      <div class="drop-hint">One Excel output per PDF · Max 50 MB per file</div>
    </div>

    <div id="file-list"></div>

    <button class="btn btn-primary" id="extract-btn" disabled>
      Extract Products
    </button>

    <!-- Progress Bar -->
    <div id="progress-wrap">
      <div class="progress-label">
        <span id="progress-label-text">Processing...</span>
        <span id="progress-pct">0%</span>
      </div>
      <div class="progress-track">
        <div class="progress-bar" id="progress-bar"></div>
      </div>
    </div>

    <!-- Log Terminal -->
    <div id="log-wrap">
      <div id="log-box"></div>
    </div>

    <!-- Download Section -->
    <div id="download-section">
      <div class="download-title">✅ Processing complete — click to download:</div>
      <div id="download-links"></div>
      <button class="btn btn-secondary" id="reset-btn">Process More Files</button>
    </div>

  </div>

  <div class="footer">
    MobileNetV2 CNN · Groq Llama 3.3 70B · Tesseract OCR 5.3.4
  </div>
</div>

<script>
  let selectedFiles = [];

  const dropZone       = document.getElementById("drop-zone");
  const fileInput      = document.getElementById("file-input");
  const fileListEl     = document.getElementById("file-list");
  const extractBtn     = document.getElementById("extract-btn");
  const progressWrap   = document.getElementById("progress-wrap");
  const progressBar    = document.getElementById("progress-bar");
  const progressPct    = document.getElementById("progress-pct");
  const progressLabel  = document.getElementById("progress-label-text");
  const logWrap        = document.getElementById("log-wrap");
  const logBox         = document.getElementById("log-box");
  const downloadSection = document.getElementById("download-section");
  const downloadLinks  = document.getElementById("download-links");
  const resetBtn       = document.getElementById("reset-btn");

  // ── File handling ──────────────────────────────────────────────────────────
  fileInput.addEventListener("change", () => {
    addFiles(Array.from(fileInput.files));
    fileInput.value = "";
  });

  dropZone.addEventListener("dragover",  (e) => { e.preventDefault(); dropZone.classList.add("dragover"); });
  dropZone.addEventListener("dragleave", ()  => { dropZone.classList.remove("dragover"); });
  dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("dragover");
    addFiles(Array.from(e.dataTransfer.files).filter(f => f.name.toLowerCase().endsWith(".pdf")));
  });

  function addFiles(files) {
    files.forEach(f => {
      if (!selectedFiles.find(x => x.name === f.name && x.size === f.size))
        selectedFiles.push(f);
    });
    renderFileList();
  }

  function removeFile(i) {
    selectedFiles.splice(i, 1);
    renderFileList();
  }

  function renderFileList() {
    fileListEl.innerHTML = "";
    selectedFiles.forEach((f, i) => {
      const item = document.createElement("div");
      item.className = "file-item";
      item.innerHTML = `
        <span>📄 ${f.name} <small style="color:var(--text-muted)">(${(f.size/1024/1024).toFixed(2)} MB)</small></span>
        <button class="remove-btn" onclick="removeFile(${i})">✕</button>`;
      fileListEl.appendChild(item);
    });
    extractBtn.disabled = selectedFiles.length === 0;
  }

  // ── Extract ────────────────────────────────────────────────────────────────
  extractBtn.addEventListener("click", async () => {
    if (!selectedFiles.length) return;

    // Reset UI
    extractBtn.disabled = true;
    logBox.innerHTML = "";
    downloadLinks.innerHTML = "";
    downloadSection.style.display = "none";
    progressWrap.style.display = "block";
    logWrap.style.display = "block";
    setProgress(0, "Starting...");

    const formData = new FormData();
    selectedFiles.forEach(f => formData.append("files", f));

    try {
      const response = await fetch("/process", { method: "POST", body: formData });

      if (!response.ok) {
        let msg = `Server error ${response.status}`;
        try { msg = (await response.json()).error || msg; } catch(_) {}
        appendLog("❌ " + msg, "error");
        return;
      }

      const reader  = response.body.getReader();
      const decoder = new TextDecoder();
      let   buffer  = "";
      let   logCount = 0;

      // Rough progress estimate: pulse bar while reading
      let pulsePct = 5;
      const pulse = setInterval(() => {
        pulsePct = Math.min(pulsePct + 2, 90);
        setProgress(pulsePct, "Processing...");
      }, 800);

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        const lines = buffer.split("\n");
        buffer = lines.pop();   // Keep incomplete line in buffer

        for (const line of lines) {
          if (line.startsWith("data:")) {
            try {
              const payload = JSON.parse(line.slice(5).trim());

              if (payload.msg !== undefined) {
                // Log line
                const msg   = payload.msg;
                let   cls   = "";
                if (msg.includes("✅")) cls = "success";
                else if (msg.includes("⏭️") || msg.includes("skipped")) cls = "skip";
                else if (msg.includes("❌")) cls = "error";
                appendLog(msg, cls);
                logCount++;
              }

              if (payload.files) {
                // Done — show downloads
                clearInterval(pulse);
                setProgress(100, "Complete");
                payload.files.forEach(filename => addDownloadLink(filename));
                downloadSection.style.display = "block";
              }

              if (payload.msg && payload.msg.startsWith && payload.msg.includes("❌") && !payload.files) {
                clearInterval(pulse);
                setProgress(100, "Done with errors");
              }

            } catch(_) {}
          }
        }
      }
      clearInterval(pulse);

    } catch (err) {
      appendLog("❌ " + err.message, "error");
    }
  });

  // ── Helpers ────────────────────────────────────────────────────────────────
  function appendLog(msg, cls = "") {
    const line = document.createElement("span");
    line.className = "log-line" + (cls ? " " + cls : "");
    line.textContent = msg;
    logBox.appendChild(line);
    logBox.appendChild(document.createElement("br"));
    logBox.scrollTop = logBox.scrollHeight;
  }

  function setProgress(pct, label) {
    progressBar.style.width = pct + "%";
    progressPct.textContent = pct + "%";
    progressLabel.textContent = label;
  }

  function addDownloadLink(filename) {
    const a = document.createElement("a");
    a.className = "download-btn";
    a.href      = `/download/${encodeURIComponent(filename)}`;
    a.download  = filename;
    a.innerHTML = `<span>📥</span><span>${filename}</span>`;
    downloadLinks.appendChild(a);
  }

  // ── Reset ──────────────────────────────────────────────────────────────────
  resetBtn.addEventListener("click", () => {
    selectedFiles = [];
    renderFileList();
    logBox.innerHTML = "";
    downloadLinks.innerHTML = "";
    downloadSection.style.display = "none";
    progressWrap.style.display = "none";
    logWrap.style.display = "none";
    setProgress(0, "");
    extractBtn.disabled = true;
  });
</script>
</body>
</html>
```

---

### FILE: start.sh

**Updated** to look for `.venv` (the actual venv name on disk) instead of `venv`.

```bash
#!/bin/bash

cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

if [ ! -f ".venv/lib/python3.12/site-packages/flask/__init__.py" ]; then
    echo "Installing requirements..."
    .venv/bin/pip install -r requirements.txt
fi

echo "Starting Brochure Extractor at http://localhost:5000"
.venv/bin/python app.py
```

---

## STEP 4 — FIRST RUN AND TESTING

### Activate the venv and install requirements

```bash
cd ~/Documents/brochure-extractor/approach-1
.venv/bin/pip install -r requirements.txt
```

### Run the server

```bash
./start.sh
```

Or manually:

```bash
.venv/bin/python app.py
```

Expected output:
```
Starting brochure-extractor Flask server on http://localhost:5000
CNN model loaded from models/page_classifier.h5
```

### Open the frontend

Open a browser and go to: `http://localhost:5000`

You should see the cream-coloured UI with the drag and drop zone.

### Test sequence

**Test 1 — Server starts clean**
Run `./start.sh`. If it crashes, read the error — it will name exactly which import or config value failed.

**Test 2 — Frontend loads**
Go to `http://localhost:5000`. The UI should appear. If blank, check that `frontend/index.html` exists.

**Test 3 — Upload one small PDF**
Use any product catalogue PDF. Watch the log terminal in the browser. Expected sequence:
```
📄 Processing: catalogue.pdf
  → Reading pages...
  → Found 24 pages
  → Page 1: ⏭️ skipped (0.12)
  → Page 2: ✅ product (0.91)
  → Page 2: sending to Groq LLM...
  → Page 2: got 1 product(s)
  ...
  → Writing Excel (18 products)...
  ✅ Done: catalogue_20240503_143022.xlsx
```

A download link appears. Click it. Open in Excel or LibreOffice Calc. Columns should reflect the actual spec fields from the brochure.

**Test 4 — Upload multiple PDFs**
Upload 2 PDFs together. Two download links should appear, one per PDF.

**Test 5 — Check app.log**
```bash
cat ~/Documents/brochure-extractor/approach-1/app.log
```
Any errors during processing are logged here with full tracebacks.

---

## COMMON ERRORS AND FIXES

**`ModuleNotFoundError: No module named 'groq'`**
Run: `.venv/bin/pip install groq`

**`ModuleNotFoundError: No module named 'flask'`**
Run: `.venv/bin/pip install -r requirements.txt`

**`CNN model not found` warning on startup**
The model file is missing. Check that `models/page_classifier.h5` exists. The app still works — all pages pass through to Groq without filtering.

**`TesseractNotFoundError`**
Tesseract is not on PATH or `TESSERACT_PATH` in config.py is wrong. Run `tesseract --version` in terminal to verify it's installed.

**`AuthenticationError` from Groq**
Your `GROQ_API_KEY` in config.py is wrong or missing. Get it from https://console.groq.com.

**`RateLimitError` from Groq**
The free tier has per-minute limits. The code waits `GROQ_RETRY_DELAY` seconds and retries automatically up to `GROQ_MAX_RETRIES` times. If you hit this consistently, increase `GROQ_RETRY_DELAY` in config.py to 60.

**Excel file is empty or has very few rows**
Check `app.log` for Groq errors on specific pages. Most likely causes: page text was too short, Groq returned malformed JSON, or the PDF is fully scanned and OCR failed. Check that Tesseract is working with: `tesseract --version`.

**Progress bar spins forever, no log lines appear**
SSE (Server-Sent Events) is not reaching the browser. Check if a proxy or firewall is buffering the response. The header `X-Accel-Buffering: no` is set in app.py to prevent nginx buffering. If running directly with Flask (not behind nginx) this should not be an issue.

---

## WINDOWS DEPLOYMENT NOTES (future reference)

When deploying on Windows, the following changes are needed:

**config.py:**
```python
TESSERACT_PATH = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
```

**Tesseract installation:**
Download from https://github.com/UB-Mannheim/tesseract/wiki and run the installer.

**start.bat (create this file):**
```bat
@echo off
cd /d "%~dp0"

if not exist ".venv" (
    echo Creating virtual environment...
    python -m venv .venv
)

if not exist ".venv\Lib\site-packages\flask" (
    echo Installing requirements...
    .venv\Scripts\pip install -r requirements.txt
)

echo Starting Brochure Extractor at http://localhost:5000
.venv\Scripts\python app.py
pause
```

**Python installation:**
Download from python.org. During installation check "Add Python to PATH".

Everything else (requirements.txt, all pipeline files, config.py except TESSERACT_PATH, frontend/index.html) stays identical.

---

## REPORT-STUFF FOLDER CONTENTS (for reference only)

The `report-stuff/` folder contains files exported from the Kaggle training notebook. These are not used by the running application. They exist for the project report and academic presentation.

- `training_curves_phase1.png` — validation accuracy and loss curves for Phase 1 training
- `model_evaluation.png` — confusion matrix and ROC curve from the final evaluation
- `sample_predictions.png` — grid of 18 validation images with predicted vs actual labels
- `page_classifier_metadata.json` — JSON file with final metrics: accuracy 0.8393, F1 0.8880, AUC 0.8103, recall 0.9145 (from interactive session) / accuracy 0.8274, F1 0.8835, AUC 0.7781, recall 0.9402 (from committed Version 3)

The committed Kaggle notebook (Version 3) is the canonical training record. The model file from Version 3 (`page_classifier.h5`, 22.8 MB) is the one currently in `models/`.

---

## CNN MODEL SUMMARY (for academic presentation)

- **Architecture:** MobileNetV2 pretrained on ImageNet + GlobalAveragePooling2D + Dense(128, relu) + Dropout(0.5) + Dense(64, relu) + Dropout(0.3) + Dense(1, sigmoid)
- **Training data:** 845 images — 587 product pages, 258 non-product pages from 12 electrical/lighting catalogues (Havells, Philips, Syska, Crompton, Anchor, Legrand, Polycab and others)
- **Training strategy:** Two-phase transfer learning. Phase 1 froze MobileNetV2 base and trained only the new head (LR=0.001, 20 epochs max). Phase 2 unfroze last 30 base layers and fine-tuned (LR=0.0001, 30 epochs max).
- **Platform:** Kaggle with 2× Tesla T4 GPU (16GB VRAM each)
- **Final metrics (committed Version 3):** Accuracy 82.74% · Recall 94.02% · F1 88.35% · ROC AUC 77.81%
- **Key result:** Out of 117 product pages in the validation set, 110 were correctly identified and sent to the LLM. Only 7 were missed. 22 non-product pages were incorrectly sent to the LLM (harmless — the LLM returns nothing useful for them).

---

## END OF DOCUMENT
