from flask import Flask, jsonify, request
from PIL import UnidentifiedImageError

from makePixel import generate_pattern

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # reject uploads over 5 MB

MIN_WIDTH = 10
MAX_WIDTH = 150


@app.route("/api/health")
def health():
    return jsonify(status="ok")


@app.route("/api/pattern", methods=["POST"])
def pattern():
    if "image" not in request.files:
        return jsonify(error="No image uploaded"), 400

    try:
        width = int(request.form.get("width", 40))
    except ValueError:
        return jsonify(error="Width must be a whole number"), 400

    if not MIN_WIDTH <= width <= MAX_WIDTH:
        return jsonify(error=f"Width must be between {MIN_WIDTH} and {MAX_WIDTH}"), 400

    try:
        result = generate_pattern(request.files["image"], grid_width=width)
    except UnidentifiedImageError:
        return jsonify(error="That file isn't a valid image"), 400

    return jsonify(
        pattern=result["pattern"],
        colors=result["colors"],
        grid=result["grid"],
        width=result["width"],
        rows=result["rows"],
    )


if __name__ == "__main__":
    app.run(debug=True)