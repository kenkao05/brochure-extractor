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
