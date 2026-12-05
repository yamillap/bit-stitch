from PIL import Image
import colorsys
import sys
from pathlib import Path

STITCH_NAMES = {
    "sc": "single crochet",
    "hdc": "half double crochet",
    "dc": "double crochet",
}

#for now we just do sc


def load_and_shrink(path, grid_width):
    """Open the image and shrink it to a grid that is grid_width pixels wide."""
    image = Image.open(path).convert("RGB")
    ratio = grid_width / image.width
    grid_height = max(1, round(image.height * ratio))
    return image.resize((grid_width, grid_height), Image.Resampling.BOX)


def reduce_colors(image, num_colors):
    """Recolor the image using only num_colors colors."""
    reduced = image.quantize(
        colors=num_colors,
        method=Image.Quantize.MAXCOVERAGE,
        dither=Image.Dither.NONE,
    )
    return reduced.convert("RGB")


def save_preview(image, path, scale=10):
    """Save an enlarged copy so the individual pixels are easy to see."""
    big = image.resize(
        (image.width * scale, image.height * scale), Image.Resampling.NEAREST
    )
    big.save(path)


def rgb_to_name(rgb):
    """Work out a yarn-style color name from an RGB value."""
    r, g, b = (v / 255 for v in rgb)
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    hue = h * 360

    # Very dark, very light, or colorless: no hue needed
    if l < 0.12:
        return "Black"
    if l > 0.92:
        return "White"
    if s < 0.12:
        if l < 0.35:
            return "Dark Gray"
        if l < 0.7:
            return "Gray"
        return "Light Gray"

    # Pick the base color from the hue
    if hue < 15 or hue >= 345:
        base = "Red"
    elif hue < 40:
        base = "Orange"
    elif hue < 70:
        base = "Yellow"
    elif hue < 160:
        base = "Green"
    elif hue < 200:
        base = "Teal"
    elif hue < 255:
        base = "Blue"
    elif hue < 290:
        base = "Purple"
    else:
        base = "Pink"

    # Some colors have their own names when dark or light
    if base == "Orange" and l < 0.4:
        return "Brown"
    if base == "Yellow" and s < 0.45 and l < 0.6:
        return "Olive"
    if base == "Red" and l > 0.7:
        return "Pink"

    if l < 0.3:
        return f"Dark {base}"
    if l > 0.7:
        return f"Light {base}"
    return base


def build_grid(image):
    """Turn the image into color names, a hex color for each name, and a grid
    of color numbers. Shades that get the same name are merged into one color."""
    name_counts = {}
    name_of = {}
    best = {}  # name -> (count, color) of the most-used shade with that name
    for count, color in image.getcolors():
        name = rgb_to_name(color)
        name_of[color] = name
        name_counts[name] = name_counts.get(name, 0) + count
        if name not in best or count > best[name][0]:
            best[name] = (count, color)

    # Most-used color first
    names = sorted(name_counts, key=name_counts.get, reverse=True)
    index_of = {name: i for i, name in enumerate(names)}
    hexes = ["#%02x%02x%02x" % best[name][1] for name in names]

    grid = []
    for y in range(image.height):
        grid.append(
            [index_of[name_of[image.getpixel((x, y))]] for x in range(image.width)]
        )
    return names, hexes, grid


def make_instructions(grid, names, stitch="sc"):
    """Turn the grid into row-by-row instructions, starting from the bottom.
    Each row is written left to right as it looks in the picture, and
    rows that look identical are combined."""
    total_rows = len(grid)

    # Step 1: write the instruction for every row
    steps_per_row = []
    for row_number in range(1, total_rows + 1):
        row = grid[total_rows - row_number]  # row 1 is the bottom of the image

        # Group repeated colors: [0, 0, 0, 1] becomes [(3, 0), (1, 1)]
        runs = []
        current = row[0]
        count = 1
        for value in row[1:]:
            if value == current:
                count += 1
            else:
                runs.append((count, current))
                current = value
                count = 1
        runs.append((count, current))

        steps_per_row.append(", ".join(f"{n} {stitch} in {names[c]}" for n, c in runs))

    # Step 2: combine rows that look the same
    instructions = []
    start = 1
    for row_number in range(2, total_rows + 2):
        if (
            row_number == total_rows + 1
            or steps_per_row[row_number - 1] != steps_per_row[start - 1]
        ):
            end = row_number - 1
            label = f"Row {start}" if start == end else f"Row {start} - {end}"
            instructions.append(f"{label}: {steps_per_row[start - 1]}")
            start = row_number

    return instructions


def format_pattern(names, grid, instructions, stitch="sc"):
    """Build the full pattern text: summary at the top, then the rows."""
    width = len(grid[0])

    # Row 1 is worked right to left, so its first stitch is the bottom-right pixel
    chain_color = names[grid[-1][-1]]

    lines = [
        f"Colors used: {', '.join(names)}",
        f"Stitch Type: {STITCH_NAMES[stitch]} ({stitch})",
        f"Size: {width} stitches wide, {len(grid)} rows",
        "",
        "Work back and forth. Instructions are listed left to right as in the picture: "
        "on odd rows (1, 3, 5...) you work right to left, so start from the end of the list.",
        "",
        f"Row 0: chain {width + 1} in {chain_color}"
        
    ]
    lines.extend(instructions)
    return "\n".join(lines)


def generate_pattern(path, grid_width, num_colors=6, stitch="sc"):
    """Everything in one call: image in, pattern text, colors, grid and preview out."""
    small = load_and_shrink(path, grid_width)
    reduced = reduce_colors(small, num_colors)
    names, hexes, grid = build_grid(reduced)
    instructions = make_instructions(grid, names, stitch)
    return {
        "pattern": format_pattern(names, grid, instructions, stitch),
        "colors": [{"name": n, "hex": h} for n, h in zip(names, hexes)],
        "grid": grid,
        "width": len(grid[0]),
        "rows": len(grid),
        "preview": reduced,
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python makePixel.py <image path> [width]")
        sys.exit(1)

    path = sys.argv[1]
    width = int(sys.argv[2]) if len(sys.argv) > 2 else 40

    result = generate_pattern(path, grid_width=width)

    base = Path(path).with_suffix("")  # test_image/hb.png -> test_image/hb
    with open(f"{base}_pattern.txt", "w") as f:
        f.write(result["pattern"])
    save_preview(result["preview"], f"{base}_preview.png")

    print(result["pattern"])