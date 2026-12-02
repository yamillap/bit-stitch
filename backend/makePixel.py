from PIL import Image


def load_and_shrink(path, grid_width):

    """
    Open the image and shrinks it to a grid that is grid_width pixels wide.
    """
    image = Image.open(path).convert("RGB")
    ratio = grid_width / image.width
    grid_height = max(1, round(image.height * ratio))
    return image.resize((grid_width, grid_height), Image.Resampling.BOX)

def reduce_colors(image, num_colors):
    """Recolor the image using only num_colors colors."""
    reduced = image.quantize(
        colors=num_colors,
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE,
    )
    return reduced.convert("RGB")

def save_preview(image, path, scale=10):
    """Save an enlarged copy so the individual pixels are easy to see."""
    big = image.resize(
        (image.width * scale, image.height * scale), Image.Resampling.NEAREST
    )
    big.save(path)


if __name__ == "__main__":
    for name in ["hb", "spiderman"]:
        small = load_and_shrink(f"test_image/{name}.png", 40)
        reduced = reduce_colors(small, 6)

        print(name, "- grid size:", reduced.width, "x", reduced.height)
        for count, color in reduced.getcolors():
            print("  Color", color, "->", count, "stitches")

        save_preview(reduced, f"test_image/{name}_preview.png")
