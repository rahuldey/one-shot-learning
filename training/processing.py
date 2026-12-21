"""Build balanced pairs directly from the bundled AT&T faces."""

from itertools import combinations, product
from pathlib import Path

import numpy as np
from PIL import Image

DATASET = Path(__file__).resolve().parent / "datasets" / "att_faces"


def read_photo(path):
    with Image.open(path) as image:
        return np.asarray(image.convert("L").resize((92, 112)))[..., None]


def pair_paths(test=False, seed=42, root=DATASET):
    gallery = {
        folder.name: sorted(folder.glob("*.pgm"))
        for folder in sorted((root / "Training").iterdir())
        if folder.is_dir()
    }
    if len(gallery) < 2 or any(len(photos) < 2 for photos in gallery.values()):
        raise ValueError("Need at least two people with two training photos each.")
    rng = np.random.default_rng(seed)
    for person, photos in gallery.items():
        others = [name for name in gallery if name != person]
        if test:
            # Only one held-out photo per person. Compare against the gallery.
            probes = sorted((root / "Testing" / person).glob("*.pgm"))
            if not probes:
                raise ValueError(f"No test photo for {person}")
            positives = product(probes, photos)
        else:
            positives = combinations(photos, 2)
        for anchor, partner in positives:
            negative = gallery[rng.choice(others)]
            yield anchor, partner, 1
            yield anchor, negative[rng.integers(len(negative))], 0


def create_pairs(test=False, seed=42):
    pairs = list(pair_paths(test, seed))
    photos = {path: read_photo(path) for a, b, _ in pairs for path in (a, b)}
    left, right, labels = zip(*pairs)
    return (
        [np.stack([photos[p] for p in side]) for side in (left, right)],
        np.array(labels, dtype=np.float32).reshape(-1, 1),
    )
