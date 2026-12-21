from pathlib import Path

from flask import Blueprint, jsonify, request

from .predict import compare, read_image

routes = Blueprint("api", __name__)


def reply(message, status=200, **details):
    return jsonify(
        response=message, status=status, mimetype="application/text", **details
    ), status


@routes.post("/predict")
def predict():
    files = [file for _, file in request.files.items(multi=True)]
    if len(files) != 2:
        return reply("Choose exactly two files.", 400)
    if any(
        Path(file.filename or "").suffix.lower()
        not in {".png", ".jpg", ".jpeg", ".pgm"}
        for file in files
    ):
        return reply("Choose JPEG, PNG or PGM files.", 400)
    try:
        images = [read_image(file.stream) for file in files]
    except ValueError as exc:
        return reply(str(exc), 400)
    distance, threshold = compare(images)
    match = distance < threshold
    return reply(
        "Images match" if match else "Images don't match",
        match=match,
        distance=distance,
        threshold=threshold,
    )


@routes.get("/healthcheck")
def heartbeat():
    return reply("Server is up")
