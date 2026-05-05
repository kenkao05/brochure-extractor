# Brochure Extractor

A full-stack AI pipeline that takes product catalogue PDFs and outputs structured Excel files. Upload any product brochure — lighting, furniture, pipes, toys, generators, or any other product type — and get back a spreadsheet with every product and all its specifications as individual columns.

---

## Setup

See **[setup.md](setup.md)** for full step-by-step installation and setup instructions for Windows.

---

## What It Does

Most product catalogues exist only as PDFs — unstructured, inconsistently formatted, and time-consuming to manually digitize. This project automates that process end to end.

You upload a PDF through a browser interface. The pipeline processes every page, filters out non-product pages (covers, table of contents, brand story pages, etc.), extracts all product data using a large language model, and writes a clean Excel file. The output adapts dynamically to whatever the brochure contains — a lighting brochure produces columns like Wattage, IP Rating, and CCT; a pipe brochure produces Diameter, Wall Thickness, and Pressure Rating — without any hardcoded schema.

---

## How It Works

The pipeline has five stages:

**1. PDF Reading**
Each page is processed twice — pdfplumber extracts the digital text layer, and PyMuPDF renders the page as a 300 DPI PNG image. Both outputs are passed to the next stage.

**2. CNN Page Classification**
A trained MobileNetV2 convolutional neural network classifies each page image as either a product page or a non-product page. Non-product pages are dropped before any LLM calls are made, saving API usage and reducing noise in the output.

**3. OCR Fallback**
For product pages where pdfplumber found less than 50 characters of text (scanned or image-based pages), Tesseract OCR is run on the page image to extract text.

**4. LLM Extraction**
The page text is sent to Groq's API (Llama 3.3 70B) with a prompt that instructs the model to extract every field it finds and return each as its own JSON key. The model identifies field names on its own based on context — no fixed list of columns is used.

**5. Excel Writing**
All extracted product dicts are collected across all pages. The union of all keys across all products becomes the column set. Priority columns (name, brand, model number, categories, description) appear first, followed by all spec columns alphabetically. The result is saved as a `.xlsx` file.

---

## Tech Stack

| Component | Technology |
|---|---|
| Web server | Flask (Python) |
| PDF text extraction | pdfplumber |
| PDF image rendering | PyMuPDF |
| Page classification | TensorFlow / Keras — MobileNetV2 |
| OCR | Tesseract 5.x |
| LLM extraction | Groq API — Llama 3.3 70B |
| Excel output | openpyxl |
| Frontend | Vanilla HTML, CSS, JavaScript (SSE for live progress) |

---

## CNN Page Classifier — Training

The page classifier is a custom-trained binary image classifier built on top of MobileNetV2 pretrained on ImageNet.

### Dataset

- **845 total images** collected from 12 real electrical and lighting product catalogues (Havells, Philips, Syska, Crompton, Anchor, Legrand, Polycab, and others)
- **587 product pages** — pages containing actual product listings with specs and images
- **258 non-product pages** — covers, tables of contents, brand story pages, certification pages, contact pages
- **69/31 split** between product and non-product classes
- Pages were exported as PNGs using PyMuPDF and manually labeled

### Architecture

```
MobileNetV2 (pretrained ImageNet, frozen in Phase 1)
    └── GlobalAveragePooling2D
    └── Dense(128, relu)
    └── Dropout(0.5)
    └── Dense(64, relu)
    └── Dropout(0.3)
    └── Dense(1, sigmoid)
```

### Training Strategy

Training used a two-phase transfer learning approach:

**Phase 1 — Head only**
The MobileNetV2 base was fully frozen. Only the new classification head was trained for up to 20 epochs with learning rate 0.001. Early stopping with patience monitored validation accuracy.

**Phase 2 — Fine-tuning**
The last 30 layers of the MobileNetV2 base were unfrozen and trained jointly with the head for up to 30 epochs at a reduced learning rate of 0.0001. ReduceLROnPlateau halved the learning rate when validation accuracy plateaued.

**Platform:** Kaggle with 2× Tesla T4 GPU (16 GB VRAM each)

### Results

| Metric | Value |
|---|---|
| Accuracy | 82.74% |
| Precision | 83.33% |
| Recall | **94.02%** |
| F1 Score | 88.35% |
| ROC AUC | 77.81% |

**Confusion matrix on 168 validation images:**

| | Predicted Product | Predicted Non-Product |
|---|---|---|
| **Actual Product** | 110 ✅ | 7 ❌ |
| **Actual Non-Product** | 22 ⚠️ | 29 ✅ |

The model catches **110 out of 117 product pages** (94% recall) — meaning only 7 product pages are missed per 117. The 22 non-product pages that pass through to the LLM are harmless — the LLM returns nothing useful for them and they produce no rows in the Excel output.

Recall was prioritized over precision because missing a product page means losing data permanently, while a false positive only wastes one API call.

---

## Project Structure

```
brochure-extractor/
│
├── app.py                        — Flask server, routes, pipeline orchestration
├── config.py                     — API keys, paths, thresholds (edit this)
├── requirements.txt              — Python dependencies
├── start.bat                     — Windows startup script
├── start.sh                      — Linux startup script
├── setup.md                      — Full setup guide for Windows
├── brochure-extraction-pipeline.md  — Full technical pipeline documentation
│
├── frontend/
│   └── index.html                — Single-file web interface
│
├── pipeline/
│   ├── pdf_reader.py             — Extracts text and images from PDFs
│   ├── page_classifier.py        — CNN inference wrapper
│   ├── ocr_handler.py            — Tesseract OCR fallback
│   ├── llm_extractor.py          — Groq API calls and JSON parsing
│   ├── field_mapper.py           — Flattens LLM output to Excel rows
│   └── excel_writer.py           — Writes dynamic .xlsx output
│
├── models/
│   └── page_classifier.h5        — Trained MobileNetV2 model (22.8 MB)
│
├── report-stuff/
│   ├── model_evaluation.png      — Confusion matrix and ROC curve
│   ├── training_curves_phase1.png — Validation accuracy/loss curves
│   ├── sample_predictions.png    — Sample page predictions
│   └── page_classifier_metadata.json — Training metrics JSON
│
├── uploads/                      — Temp storage during processing (auto-managed)
└── outputs/                      — Generated Excel files saved here
```

---

## Configuration

All configurable values are in `config.py`. The only value you must set before running is the Groq API key:

```python
GROQ_API_KEY = "YOUR_KEY_HERE"
```

Other values you can adjust:

| Setting | Default | Description |
|---|---|---|
| `CNN_CONFIDENCE_THRESHOLD` | `0.5` | Lower to catch more product pages (more API calls) |
| `MIN_TEXT_LENGTH` | `50` | Characters below which OCR is triggered |
| `MAX_PAGES_PER_PDF` | `100` | Hard cap on pages processed per PDF |
| `GROQ_RETRY_DELAY` | `65` | Seconds to wait when rate limited |
| `GROQ_MAX_RETRIES` | `5` | Number of retry attempts per page |

---

## Limitations

- **Groq free tier rate limits** — the free tier has per-minute and daily token limits. Large catalogues (100+ pages) may hit these limits. The pipeline retries automatically with a delay, but very large PDFs may take a long time or require multiple runs.
- **Scanned PDFs** — Tesseract OCR handles scanned pages but accuracy depends on scan quality. Low-resolution or skewed scans may produce poor text.
- **CNN trained on lighting/electrical catalogues** — the classifier was trained on a specific domain. It generalizes reasonably well to other product types but may misclassify pages from very different catalogue styles.
- **One PDF at a time recommended** — multiple PDFs can be uploaded together but each is processed sequentially, compounding rate limit exposure.
