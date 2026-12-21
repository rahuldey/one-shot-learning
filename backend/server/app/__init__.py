from pathlib import Path

from flask import Flask, jsonify

from .routes import routes

frontend = Path(__file__).resolve().parents[3] / "frontend"
app = Flask(__name__, static_folder=frontend, static_url_path="/static")
app.config.update(MAX_CONTENT_LENGTH=12 * 1024**2, MAX_FORM_PARTS=8)
app.register_blueprint(routes)


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.errorhandler(413)
def too_large(error):
    return jsonify(response="Keep the entire request under 12 MiB.", status=413), 413
