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
