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
PROMPT_TEMPLATE = """You are a product data extraction assistant. You will receive raw text from a single page of a product catalogue PDF. The catalogue can be about ANY type of product — lighting, furniture, pipes, wires, toys, generators, nuts and bolts, or anything else.

Extract all product information from this page and return it as a valid JSON object or JSON array.

RULES:
- Return ONLY raw valid JSON. No markdown. No code blocks. No explanation. Just the JSON.
- If one product is on the page, return a single JSON object.
- If multiple products are on the page, return a JSON array of objects, one per product.
- Every single field — name, brand, specs, dimensions, features — gets its own key in the JSON.
- For specifications and technical details, use the EXACT spec name as the key. For example:
    "Wattage": "30W"
    "IP Rating": "IP65"
    "Diameter": "20mm"
    "Wall Thickness": "2mm"
    "Material": "Aluminium"
    "Voltage": "220V"
  Do NOT group specs together. Do NOT use spec_title or spec_value. Each spec is its own key.
- For product variants (different sizes/colors/models of the same product), use a "variants" key with an array of objects where each variant is a flat object with its own keys.
- Always include these base fields if present: name, brand, model_number, categories, description
- If a field is not present on the page, do not include it at all — no empty strings.
- Do not invent information not in the text.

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

    time.sleep(3)  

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
