"""Run from the repository root with python -m training.training."""

import argparse
from pathlib import Path

from tensorflow import keras
from tensorflow.keras import ops

from backend.server.network import THRESHOLD, create_model

from .processing import create_pairs


def contrastive_loss(y_true, distance):
    margin = ops.maximum(1 - distance, 0)
    return y_true * ops.square(distance) + (1 - y_true) * ops.square(margin)


def accuracy(y_true, distance):
    return ops.cast(
        ops.equal(y_true, ops.cast(distance < THRESHOLD, y_true.dtype)), "float32"
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--epochs", type=int, default=20)
    parser.add_argument(
        "--output", type=Path, default=Path(__file__).parent / "model_data"
    )
    parser.add_argument(
        "--upload-bucket", help="Optionally upload the resulting files to S3"
    )
    args = parser.parse_args()
    if args.epochs < 1:
        parser.error("--epochs must be positive")

    keras.utils.set_random_seed(42)
    model = create_model()
    model.compile(optimizer="adam", loss=contrastive_loss, metrics=[accuracy])
    model.fit(
        *create_pairs(),
        batch_size=16,
        epochs=args.epochs,
        validation_data=create_pairs(test=True),
    )

    args.output.mkdir(parents=True, exist_ok=True)
    architecture = args.output / "model.json"
    weights = args.output / "model.weights.h5"
    architecture.write_text(model.to_json())
    model.save_weights(weights)
    if args.upload_bucket:
        from .aws_utils import upload_data

        for path in (architecture, weights):
            upload_data(args.upload_bucket, str(path), path.name)


if __name__ == "__main__":
    main()
