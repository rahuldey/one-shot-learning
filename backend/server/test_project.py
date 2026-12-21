import io
import unittest

from app import app, frontend
from app.predict import read_image
from PIL import Image

from training.processing import DATASET, create_pairs, pair_paths


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_page_and_health(self):
        with self.client.get("/") as response:
            self.assertIn(b"Compare faces", response.data)
        self.assertEqual(self.client.get("/healthcheck").json["status"], 200)

    def test_checkpoint_with_duplicate_filenames_and_fields(self):
        for other, expected in [(4, True), (6, False)]:
            files = [
                (io.BytesIO((frontend / f"samples/{i}.jpg").read_bytes()), "face.jpg")
                for i in (8, other)
            ]
            result = self.client.post("/predict", data={"photo": files})
            self.assertEqual(result.status_code, 200)
            self.assertIs(result.json["match"], expected)
            self.assertEqual(result.json["distance"] < 0.5, expected)

    def test_rgba_png_and_pgm(self):
        stream = io.BytesIO()
        Image.new("RGBA", (15, 30), "red").save(stream, "PNG")
        self.assertEqual(read_image(stream).shape, (1, 112, 92, 1))
        with (DATASET / "Testing/s1/1.pgm").open("rb") as photo:
            result = self.client.post(
                "/predict",
                data={
                    "a": (photo, "test.pgm"),
                    "b": (io.BytesIO(stream.getvalue()), "test.PNG"),
                },
            )
        self.assertEqual(result.status_code, 200)

    def test_bad_uploads(self):
        for names in [
            [],
            ["x.jpg"],
            ["x.png", "x.pgm"],
            ["a.exe", "x.jpg"],
            ["a.jpg"] * 3,
        ]:
            data = {"photo": [(io.BytesIO(b"invalid"), name) for name in names]}
            result = self.client.post("/predict", data=data)
            self.assertEqual(result.status_code, 400)
            self.assertEqual(result.json["status"], 400)

    def test_size_limit(self):
        result = self.client.post(
            "/predict",
            data=b"x" * (app.config["MAX_CONTENT_LENGTH"] + 1),
            content_type="multipart/form-data; boundary=foo",
        )
        self.assertEqual(result.status_code, 413)


class TrainingTests(unittest.TestCase):
    def test_pairs(self):
        for test, count in [(False, 2880), (True, 720)]:
            pairs = list(pair_paths(test))
            self.assertEqual(len(pairs), count)
            self.assertEqual(sum(label for _, _, label in pairs), count // 2)
            for a, b, label in pairs:
                self.assertNotEqual(a, b)
                self.assertEqual(a.parent.name == b.parent.name, label)
                self.assertEqual(a.parents[1].name, "Testing" if test else "Training")
                self.assertEqual(b.parents[1].name, "Training")

    def test_label_shape_matches_distances(self):
        images, labels = create_pairs(test=True)
        self.assertEqual(labels.shape, (len(images[0]), 1))
        self.assertEqual(images[0].shape, images[1].shape)
