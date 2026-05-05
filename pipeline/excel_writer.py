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
