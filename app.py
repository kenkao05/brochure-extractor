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
                product_pages = 0
                skipped_pages = 0

                for page in pages:
                    page_num   = page["page_number"]
                    text       = page["text"]
                    image_path = page.get("image_path")

                    if image_path:
                        temp_imgs.append(image_path)

                    # Step 2 — Classify page
                    is_product, confidence = page_classifier.classifier.classify(image_path)
                    if is_product:
                        product_pages += 1
                    else:
                        skipped_pages += 1
                    status_icon = "✅" if is_product else "⏭️"
                    yield sse("log", {
                        "msg": f"  → Page {page_num}: {status_icon} "
                               f"{'product' if is_product else 'skipped'} ({confidence:.2f})"
                    })
                    yield sse("progress", {
                        "total":     len(pages),
                        "product":   product_pages,
                        "skipped":   skipped_pages,
                        "remaining": len(pages) - product_pages - skipped_pages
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
