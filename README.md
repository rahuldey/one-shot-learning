# One Shot

A face comparison demo from 2018. The app uses the [original trained weights](backend/server/model.h5) by default. You can try it without retraining the model.

## Run locally

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then run this from the repository root.

```sh
uv run --locked --python 3.12 python backend/server/run.py
```

The first run downloads the Python dependencies, including TensorFlow. Flask serves both the page and the API.

If you prefer Docker, run this from the repository root instead.

```sh
docker compose -f backend/docker-compose.yml up --build
```

## Compare faces

Open [localhost:5000](http://127.0.0.1:5000) and click **Compare faces**. The first comparison takes a few seconds while the model loads. Click **Try another pair** or drop a tightly cropped portrait onto each card.

Press **Ctrl+C** in the terminal to stop the app.

<img src="docs/demo.png" alt="Two sample portraits ready to compare in One Shot" width="720">
