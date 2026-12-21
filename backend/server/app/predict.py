import os
from functools import cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps


def read_image(stream):
    try:
        with Image.open(stream, formats=["PNG", "JPEG", "PPM"]) as image:
            if image.width * image.height > 20_000_000:
                raise ValueError
            ImageOps.exif_transpose(image, in_place=True)
            gray = image.convert("L").resize((92, 112))
            return np.asarray(gray, dtype=np.float32)[None, ..., None]
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as exc:
        raise ValueError(
            "Choose a valid JPEG, PNG or PGM up to 20 megapixels."
        ) from exc


@cache
def load_model():
    from network import create_model

    model = create_model()
    weights = os.getenv(
        "MODEL_WEIGHTS", Path(__file__).resolve().parents[1] / "model.h5"
    )
    model.load_weights(weights)
    return model


def compare(images):
    from network import THRESHOLD

    distance = float(load_model()(images, training=False).numpy().item())
    return distance, THRESHOLD
