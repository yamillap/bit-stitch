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

def color_label(index):
    """0 -> A, 1 -> B, 2 -> C ..."""
    return chr(ord("A") + index)


def build_grid(image):
    """Turn the image into a color legend plus a grid of color numbers."""
    counts = image.getcolors()
    counts.sort(reverse=True)  # most-used color first, so A is the main color
    palette = [color for _, color in counts]
    index_of = {color: i for i, color in enumerate(palette)}

    grid = []
    for y in range(image.height):
        grid.append([index_of[image.getpixel((x, y))] for x in range(image.width)])
    return palette, grid


def make_instructions(grid):
    """Turn the grid into row-by-row instructions, starting from the bottom."""
    instructions = []
    total_rows = len(grid)

    for row_number in range(1, total_rows + 1):
        row = grid[total_rows - row_number]  # row 1 is the bottom of the image

        if row_number % 2 == 1:
            direction = "right to left"
            row = row[::-1]
        else:
            direction = "left to right"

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

        steps = ", ".join(f"{n} {color_label(c)}" for n, c in runs)
        instructions.append(f"Row {row_number} ({direction}): {steps}")

    return instructions


if __name__ == "__main__":
    for name in ["hb", "spiderman"]:
        small = load_and_shrink(f"test_image/{name}.png", 40)
        reduced = reduce_colors(small, 6)
        palette, grid = build_grid(reduced)
        instructions = make_instructions(grid)

        print(name)
        for i, color in enumerate(palette):
            print(f"  {color_label(i)} = {color}")
        for line in instructions[:5]:
            print(" ", line)

        with open(f"test_image/{name}_pattern.txt", "w") as f:
            f.write("\n".join(instructions))

        save_preview(reduced, f"test_image/{name}_preview.png")
