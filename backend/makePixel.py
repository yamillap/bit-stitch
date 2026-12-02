from PIL import Image


def load_and_shrink(path, grid_width):

    """
    Open the image and shrinks it to a grid that is grid_width pixels wide.
    """
    image = Image.open(path).convert("RGB")
    ratio = grid_width / image.width
    grid_height = max(1, round(image.height * ratio))
    return image.resize((grid_width, grid_height), Image.Resampling.BOX)


if __name__ == "__main__":
    small = load_and_shrink("test_image/hb.png", 40)
    print("Grid size:", small.width, "x", small.height)

    # Make a bigger preview so you can actually see the pixels
    preview = small.resize(
        (small.width * 10, small.height * 10), Image.Resampling.NEAREST
    )
    preview.save("test_image/preview.png")