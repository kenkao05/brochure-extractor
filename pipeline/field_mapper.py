# pipeline/field_mapper.py
# Flattens LLM output into a flat dict for Excel.
# Every key the LLM returns becomes its own column.
# No fixed schema — fully dynamic based on brochure content.

import logging

logger = logging.getLogger(__name__)


def map_product(llm_dict: dict) -> dict:
    result = {}

    for key, value in llm_dict.items():

        # variants list → readable string
        if key == "variants" and isinstance(value, list):
            parts = []
            for variant in value:
                if isinstance(variant, dict):
                    parts.append(", ".join(f"{k}: {v}" for k, v in variant.items()))
                else:
                    parts.append(str(variant))
            result["variants"] = " | ".join(parts)
            continue

        # list → comma separated
        if isinstance(value, list):
            result[key] = ", ".join(str(v).strip() for v in value if v)
            continue

        # nested dict → flatten each key separately
        if isinstance(value, dict):
            for sub_key, sub_val in value.items():
                result[sub_key] = str(sub_val).strip() if sub_val is not None else ""
            continue

        # everything else → string
        result[key] = str(value).strip() if value is not None else ""

    return result