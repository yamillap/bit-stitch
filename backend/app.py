import io

from flask import Flask, jsonify, request, send_file
from PIL import UnidentifiedImageError

from makePixel import generate_pattern
from pdf_export import build_pdf

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # reject uploads over 5 MB

MIN_WIDTH = 10
MAX_WIDTH = 150
MIN_COLORS = 3
MAX_COLORS = 16


def read_options():
    """Read and check the upload, width and color count.
    Returns (options, None) if all is well, or (None, error_response)."""
    if "image" not in request.files:
        return None, (jsonify(error="No image uploaded"), 400)

    try:
        width = int(request.form.get("width", 40))
        num_colors = int(request.form.get("colors", 10))
    except ValueError:
        return None, (jsonify(error="Width and colors must be whole numbers"), 400)

    if not MIN_WIDTH <= width <= MAX_WIDTH:
        return None, (
            jsonify(error=f"Width must be between {MIN_WIDTH} and {MAX_WIDTH}"),
            400,
        )
    if not MIN_COLORS <= num_colors <= MAX_COLORS:
        return None, (
            jsonify(error=f"Colors must be between {MIN_COLORS} and {MAX_COLORS}"),
            400,
        )

    return {
        "image": request.files["image"],
        "width": width,
        "num_colors": num_colors,
    }, None


@app.route("/api/health")
def health():
    return jsonify(status="ok")


@app.route("/api/pattern", methods=["POST"])
def pattern():
    options, error = read_options()
    if error:
        return error

    try:
        result = generate_pattern(
            options["image"],
            grid_width=options["width"],
            num_colors=options["num_colors"],
        )
    except UnidentifiedImageError:
        return jsonify(error="That file isn't a valid image"), 400

    return jsonify(
        pattern=result["pattern"],
        colors=result["colors"],
        grid=result["grid"],
        width=result["width"],
        rows=result["rows"],
    )


@app.route("/api/pdf", methods=["POST"])
def pdf():
    options, error = read_options()
    if error:
        return error

    try:
        result = generate_pattern(
            options["image"],
            grid_width=options["width"],
            num_colors=options["num_colors"],
        )
    except UnidentifiedImageError:
        return jsonify(error="That file isn't a valid image"), 400

    return send_file(
        io.BytesIO(build_pdf(result)),
        mimetype="application/pdf",
        as_attachment=True,
        download_name="bitstitch-pattern.pdf",
    )


if __name__ == "__main__":
    app.run(debug=True)